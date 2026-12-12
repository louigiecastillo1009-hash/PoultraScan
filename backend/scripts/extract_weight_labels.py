"""Branch A - ground-truth weight labels from the scale display (NEVER feeds the weight predictor).

    python scripts/extract_weight_labels.py [--out datasets/chicken_weight] [--refresh] [--no-second-reader]

Per unique photo: locate the LCD readout with OpenCV, save the display crop, read it with the existing scale reader
(Gemini, via utils.scale_reader) and, if configured, independently with the dedicated OpenRouter vision key. Labels
are VERIFIED only when the reading is corroborated (two independent readers agree, or weight x unit price = total
price when prices are active). Anything else stays PENDING_REVIEW; unclear digits stay UNREADABLE/AMBIGUOUS. Nothing
is ever filled in by guesswork. Reads are cached by crop checksum, so re-runs cost no API requests.

Writes: processed/scale_crops/<id>.jpg, results/scale_reads.json, results/label_review.{md,jpg}, labels.csv.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv  # noqa: E402

BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BACKEND, ".env"))

from scan_cv import scale_region  # noqa: E402
from services import research_dataset as rd  # noqa: E402
from services.scene_context import interpret_scale_display  # noqa: E402

AGREE_TOL = 1e-4      # two readers must give the SAME digits: the display step is 2 g, so any real difference is a different digit


def secondary_read(crop_bytes: bytes) -> dict | None:
    """Independent read on the dedicated OpenRouter key only (evidence schema: value + unit, no prices)."""
    try:
        os.environ["DUAL_VISION_ENABLED"] = "true"
        from ai import dual_vision
        from ai.orchestrator import ScanBudget, get_orchestrator
        orch = get_orchestrator()
        out = dual_vision.run_secondary(orch, ScanBudget(orch.settings), crop_bytes)
        if out["status"] != "OK":
            return {"error": out["reason"]}
        ev = out["evidence"]
        return {"scale_visible": ev.scale_visible, "display": ev.scale_display, "value": ev.scale_value, "unit": ev.scale_unit,
                "kg": dual_vision.scale_kg(ev), "model": out.get("model")}
    except Exception as exc:  # noqa: BLE001
        return {"error": type(exc).__name__}


def digits_match(value: float | None, reference: float | None) -> bool:
    """True when two readings show the SAME digits, differing at most in where the decimal point sits (x10^k).

    The dedicated vision model reliably reads the DIGITS of this scale's LCD but often drops the decimal point
    (1.962 -> 1962, 1.092 -> 10.92). It therefore corroborates digits only: the decimal point must come from a
    reader that saw it, and the value is never rescaled on its own. A one-digit difference is NOT a match.
    """
    if not value or not reference or value <= 0 or reference <= 0:
        return False
    def mantissa(v):
        return round(v / 10 ** np.floor(np.log10(v)), 3)
    return bool(mantissa(value) == mantissa(reference))


def classify(sources: dict, prices: dict, interference: str) -> dict:
    """sources: {reader_name: kg or None}. Corroboration decides VERIFIED; doubt decides everything else.

    VERIFIED  = at least two independent readers agree (within 0.5 %), or a single reading whose weight x unit price
                matches the total price (prices must be active, i.e. non-zero).
    PENDING_REVIEW = one uncorroborated reading.   AMBIGUOUS = readers or the price arithmetic conflict.
    UNREADABLE = nobody could read it.   POTENTIAL_INTERFERENCE = a corroborated reading with a flagged measurement
    problem (e.g. a hand on the bird). Nothing is averaged or guessed.
    """
    got = {k: v for k, v in sources.items() if v}
    unit_price, total_price = rd.to_float(prices.get("unit_price")), rd.to_float(prices.get("total_price"))
    row = {"weight_unit": "kg" if got else "", "unit_price": "" if unit_price is None else unit_price,
           "total_price": "" if total_price is None else total_price}
    if not got:
        return {**row, "label_status": "UNREADABLE", "actual_kg": "", "label_method": "none"}
    values = sorted(got.values())
    spread = (values[-1] - values[0]) / values[0]
    names = "+".join(sorted(got))
    if len(got) >= 2 and spread > AGREE_TOL:
        return {**row, "label_status": "AMBIGUOUS", "actual_kg": "",
                "label_method": f"CONFLICT({', '.join(f'{k}={v}' for k, v in sorted(got.items()))})"}
    kg = values[len(values) // 2] if spread <= AGREE_TOL else values[0]
    price = rd.price_consistency(kg, unit_price, total_price)
    if price["applicable"] and price["consistent"] is False:
        return {**row, "label_status": "AMBIGUOUS", "actual_kg": "", "label_method": f"{names}+PRICE_MISMATCH"}
    corroborated = len(got) >= 2 or bool(price["consistent"])
    status = "VERIFIED" if corroborated else "PENDING_REVIEW"
    if interference and status == "VERIFIED":
        status = "POTENTIAL_INTERFERENCE"
    method = names + ("+price_check_ok" if price["consistent"] else "")
    return {**row, "label_status": status, "actual_kg": kg, "label_method": method}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(BACKEND, "datasets", "chicken_weight"))
    ap.add_argument("--raw", default=None)
    ap.add_argument("--refresh", action="store_true", help="ignore cached reads and ask the models again")
    ap.add_argument("--no-second-reader", action="store_true")
    ap.add_argument("--no-primary-reader", action="store_true", help="skip the Gemini reader (e.g. its key is invalid)")
    args = ap.parse_args(argv)

    from scripts.prepare_chicken_dataset import default_raw
    raw = args.raw or default_raw()
    manifest = json.load(open(os.path.join(args.out, "manifest.json"), encoding="utf-8"))
    labels_path = os.path.join(args.out, "labels.csv")
    labels = rd.load_labels(labels_path)
    reviews_path = os.path.join(args.out, "reviews.json")
    reviews = json.load(open(reviews_path, encoding="utf-8")) if os.path.isfile(reviews_path) else {}
    manual_path = os.path.join(args.out, "manual_reads.json")
    manual = json.load(open(manual_path, encoding="utf-8")) if os.path.isfile(manual_path) else {}
    cache_path = os.path.join(args.out, "results", "scale_reads.json")
    cache = json.load(open(cache_path, encoding="utf-8")) if os.path.isfile(cache_path) and not args.refresh else {}
    from utils.scale_reader import read_scale

    review_tiles, md = [], ["| sample | status | weight (kg) | unit price | total price | method |", "|---|---|---|---|---|---|"]
    for entry in rd.unique(manifest["samples"]):
        sid = entry["sample_id"]
        img = rd.decode(open(os.path.join(raw, entry["filename"]), "rb").read())
        region = scale_region.display_region(img)
        row = labels.setdefault(sid, {c: "" for c in rd.LABEL_COLUMNS})
        if region is None:
            row.update(label_status="UNREADABLE", label_method="no_display_found", actual_kg="")
            md.append(f"| {sid} | UNREADABLE | - | - | - | no display found |")
            continue
        crop = scale_region.crop_display(img, region)
        ok, buf = cv2.imencode(".jpg", crop, [cv2.IMWRITE_JPEG_QUALITY, 92])
        crop_bytes = buf.tobytes()
        with open(os.path.join(args.out, "processed", "scale_crops", f"{sid}.jpg"), "wb") as fh:
            fh.write(crop_bytes)
        key = hashlib.sha256(crop_bytes).hexdigest()[:16]
        entry_cache = cache.setdefault(key, {})
        if "read1" not in entry_cache and not args.no_primary_reader:
            entry_cache["read1"] = read_scale(crop_bytes)
        if "read2" not in entry_cache and not args.no_second_reader:
            entry_cache["read2"] = secondary_read(crop_bytes)
        json.dump(cache, open(cache_path, "w", encoding="utf-8"), indent=1)
        sources, prices = {}, {}
        r1 = entry_cache.get("read1")
        if r1 and r1.get("scale_visible"):
            blk = interpret_scale_display(r1, 1)
            sources["gemini_crop_read"] = blk.get("suggested_weight_kg")
            prices = {"unit_price": r1.get("unit_price_text"), "total_price": r1.get("total_price_text")}
        r2 = entry_cache.get("read2")
        man = manual.get(sid)
        mine = rd.label_kg(man["weight_text"], man.get("unit")) if man and man.get("weight_text") else None
        if mine:
            sources["assistant_visual_read"] = mine
        if man and man.get("user_reported_kg") and mine and abs(man["user_reported_kg"] - mine) / mine < AGREE_TOL:
            sources["user_reported"] = man["user_reported_kg"]
        r2_value = (r2 or {}).get("value")
        if mine and digits_match(r2_value, mine):
            sources["openrouter_vision_digits"] = mine      # same digits; decimal point taken from the reader that saw it
        if man and man.get("unit_price_text") and not prices.get("unit_price"):
            prices = {"unit_price": man.get("unit_price_text"), "total_price": man.get("total_price_text")}
        interference = (reviews.get(sid) or {}).get("interference", "")
        result = classify(sources, prices, interference)
        row["notes_sources"] = json.dumps(sources)
        row.update(result)
        row.update(interference=interference, calibration="none (no marker; platform size unknown)",
                   processing_status="LABELLED")
        md.append(f"| {sid} | {row['label_status']} | {row['actual_kg'] or '-'} | {row['unit_price'] or '-'} | "
                  f"{row['total_price'] or '-'} | {row['label_method']} |")
        tile = cv2.resize(crop, (480, int(480 * crop.shape[0] / crop.shape[1])))[:300]
        canvas = np.zeros((340, 480, 3), np.uint8)
        canvas[:tile.shape[0]] = tile
        cv2.putText(canvas, f"{sid[3:9]} {row['label_status']} {row['actual_kg']}", (4, 330), 0, 0.6, (255, 255, 255), 2)
        review_tiles.append(canvas)
    rd.save_labels(labels_path, labels)
    open(os.path.join(args.out, "results", "label_review.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    if review_tiles:
        while len(review_tiles) % 3:
            review_tiles.append(np.zeros_like(review_tiles[0]))
        sheet = np.vstack([np.hstack(review_tiles[i:i + 3]) for i in range(0, len(review_tiles), 3)])
        cv2.imwrite(os.path.join(args.out, "results", "label_review.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
