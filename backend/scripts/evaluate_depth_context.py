"""Depth/perspective diagnostic + resource cost on real photos (offline, no provider request).
Reports per-chicken relative depth, whether any pair looks the same size at a different relative depth, and the memory/time cost of
enabling depth. Relative depth is NOT metric: this checks plumbing and cost, never weight accuracy (no scale-weighed chickens exist)."""
import json, os, sys, time, types
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import psutil
from scan_cv import depth, pipeline
from scan_cv.config import load_params
from services import perspective_evidence
from services.scan_validation_service import prepare_image

PHOTOS = ["three_chicken_IMG_20261215_152049.jpg", "five_topdown_edge_958207255.jpg", "six_chicken_957152035.jpg"]
proc = psutil.Process()

def run(photo, depth_on):
    os.environ["DEPTH_ESTIMATION_ENABLED"] = "true" if depth_on else "false"
    jpeg = prepare_image(open("research_local/regression_photos/" + photo, "rb").read())
    rss0 = proc.memory_info().rss / 1e6
    peak = [rss0]
    import threading
    stop = threading.Event()
    def sample():
        while not stop.is_set():
            peak[0] = max(peak[0], proc.memory_info().rss / 1e6); time.sleep(0.02)
    th = threading.Thread(target=sample); th.start()
    t = time.perf_counter()
    r = pipeline.analyze(jpeg, "multiple", params=load_params(), verifier=lambda b: None, object_verifier=lambda *x: None)
    sec = time.perf_counter() - t
    stop.set(); th.join()
    return r, sec, peak[0], rss0

out = []
for p in PHOTOS:
    base, s0, pk0, r0 = run(p, False)
    r, s1, pk1, r1 = run(p, True)
    chickens = []
    for i, d in enumerate(r["detections"]):
        seg = d.get("segmentation") or {}
        feats = d.get("features") or {}
        chickens.append(types.SimpleNamespace(id=i + 1, scale_px_per_cm=None, mask_features=json.dumps({
            "reliable": seg.get("reliable"), "mask_area_fraction": seg.get("mask_area_fraction"),
            "touches_edge": seg.get("touches_edge"), "depth": feats.get("depth")})))
    ev = perspective_evidence.analyse(chickens)
    row = {"photo": p, "detections": r["total_detected"], "enrichment": r.get("enrichment"),
           "seconds_off": round(s0, 2), "seconds_on": round(s1, 2), "peak_rss_mb_off": round(pk0), "peak_rss_mb_on": round(pk1),
           "chickens": [{k: c[k] for k in ("chicken_id", "apparent_area_fraction", "relative_depth", "depth_spread", "outline_reliable")} for c in ev["chickens"]],
           "ambiguous_pairs": ev["ambiguous_pairs"], "adjusts_weight": ev["adjusts_weight"]}
    out.append(row); print(json.dumps(row))
json.dump(out, open("research_local/diagnostics/depth_context.json", "w"), indent=1)
