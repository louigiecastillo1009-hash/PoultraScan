"""Stage-by-stage trace of ONE photo through the scan pipeline, with NO provider request (no quota, no network).

Answers "at which stage did chicken N disappear?" from real components: the loaded YOLO detector, containment/NMS filtering, weak
candidates, tiled recovery, weak-candidate verification, TTA (only if enabled), the secondary-vision stage (reports why it did not
run), the on-device chicken classifier and per-detection assessment eligibility. Providers are stubbed unavailable, so identity
verification here is the local classifier only: a chicken it cannot verify shows as unverified, which is a LOWER BOUND, not what
production with working providers would keep.

Usage (from backend/):  python scripts/trace_scan.py PHOTO [--mode multiple|single] [--annotation FILE.json]
With --annotation (reference boxes, evaluation only) every raw box and every final detection is matched to a reference name.
Never prints a key or any image content.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv  # noqa: E402

load_dotenv()

from scan_cv import detector, pipeline, secondary_vision  # noqa: E402
from scan_cv.config import load_params  # noqa: E402
from scan_cv.counting import overlap  # noqa: E402
from scan_cv.quality import decode_image  # noqa: E402
from services.scan_validation_service import prepare_image, secondary_skip_reason  # noqa: E402


def _name(box, refs):
    best = max(((overlap(box, r)[0], k) for k, r in refs.items()), default=(0.0, None))
    return f"{best[1]} (IoU {best[0]:.2f})" if best[0] >= 0.3 else "no reference"


def _fmt(b):
    return [round(b[k]) for k in ("x1", "y1", "x2", "y2")]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("photo")
    ap.add_argument("--mode", default="multiple")
    ap.add_argument("--annotation")
    a = ap.parse_args()
    params = load_params()
    with open(a.photo, "rb") as fh:
        raw_bytes = fh.read()
    jpeg = prepare_image(raw_bytes)
    jpeg = jpeg if isinstance(jpeg, (bytes, bytearray)) else jpeg[0]
    image = decode_image(jpeg)
    h, w = image.shape[:2]
    refs = {}
    if a.annotation:
        ann = json.load(open(a.annotation))
        refs = {k: {"x1": v[0], "y1": v[1], "x2": v[2], "y2": v[3]} for k, v in ann["chickens"].items()}

    print(f"photo {os.path.basename(a.photo)}  analysed {w}x{h}  reference chickens: {len(refs) or 'n/a'}")
    cfg = secondary_vision.load_config()
    print("secondary vision config (no key):", cfg.public(), "| key present:", bool(cfg.api_key),
          "| skip reason if used now:", None if cfg.configured else secondary_skip_reason())
    print("tta_enabled:", params.tta_enabled, "| secondary_vision_only:", params.secondary_vision_only,
          "| verify_with_chain:", params.secondary_verify_with_chain)

    # Stage 1: raw predictions, then what each filter removed (spy on the containment filter).
    seen: list[list[dict]] = []
    orig = detector.filter_false_positives
    detector.filter_false_positives = lambda boxes, W, H, p: (seen.append(list(boxes)), orig(boxes, W, H, p))[1]
    try:
        floor = min(params.weak_floor, params.min_confidence)
        kept = detector.detect(image, dataclasses.replace(params, min_confidence=floor))
    finally:
        detector.filter_false_positives = orig
    after_nms = seen[0] if seen else []
    print(f"\n[1] YOLO at floor {floor}: {len(after_nms)} box(es) after NMS, {len(kept)} after containment/shape filter")
    for b in after_nms:
        tag = "kept" if any(b is k for k in kept) else "DROPPED by containment/shape filter"
        band = "confident" if b["confidence"] >= params.min_confidence else "weak"
        print(f"    conf {b['confidence']:.2f} {band:9s} {_fmt(b)} -> {tag}" + (f"  ~ {_name(b, refs)}" if refs else ""))

    # Stages 2..n: the real pipeline, providers stubbed.
    r = pipeline.analyze(jpeg, a.mode, params=params, verifier=lambda b: None, object_verifier=lambda *x: None)
    audit = r["count_audit"]
    print(f"\n[2] counts: original {audit['original_detected']}  after recovery {audit['recovered_detected']}  "
          f"verified {audit['verified_detected']}")
    print("    recovery:", {k: audit["recovery"].get(k) for k in ("triggered", "reasons", "tiles", "unresolved")} if audit["recovery"] else None)
    print("    weak_verification:", audit["weak_verification"])
    print("    secondary_vision:", {k: audit["secondary_vision"].get(k) for k in ("activated", "status", "skip_reason", "reasons", "added")})
    print("    tta:", audit["tta"] if audit["tta"] is None else {k: audit["tta"].get(k) for k in ("activated", "added", "status")})
    print("\n[3] final detections")
    for d in r["detections"]:
        bb = d.get("bounding_box") or {}
        box = {"x1": bb.get("x", 0), "y1": bb.get("y", 0), "x2": bb.get("x", 0) + bb.get("width", 0), "y2": bb.get("y", 0) + bb.get("height", 0)}
        print(f"    #{d['detection_id']} conf {d.get('confidence', 0):.2f} valid {d.get('valid')} "
              f"visibility {(d.get('visibility') or {}).get('level')} weight_eligibility {d.get('weight_eligibility')} "
              f"verification {(d.get('verification') or {}).get('state')}/{(d.get('verification') or {}).get('source')}"
              + (f"  ~ {_name(box, refs)}" if refs and bb else ""))
    if refs:
        def _box(d):
            bb = d.get("bounding_box") or {}
            return {"x1": bb.get("x", 0), "y1": bb.get("y", 0), "x2": bb.get("x", 0) + bb.get("width", 0), "y2": bb.get("y", 0) + bb.get("height", 0)}
        matched = {_name(_box(d), refs).split(" ")[0] for d in r["detections"]}
        print("\nreference chickens with NO final detection:", sorted(set(refs) - matched))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
