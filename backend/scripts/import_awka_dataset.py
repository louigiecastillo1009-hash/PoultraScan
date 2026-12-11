"""Convert the Zenodo 14994015 spreadsheet into the Research CSV that fit_weight_model.py reads.

Source: Isaac, U.C. and Ernest, C.U. (2025) "Body weight and linear body measurements of matured male
and female normal feathered local chickens from Awka, Nigeria", Zenodo, doi:10.5281/zenodo.14994015,
licence CC BY 4.0. 200 matured local chickens (150 male, 50 female); weight on a kitchen scale
(2 g sensitivity), linear measurements with a measuring tape.

Column mapping (the source defines the abbreviations in its last row):
    BWT (kg)  -> actual_weight_kg      measured on a scale: the ground-truth label, unchanged
    BL  (cm)  -> body_length_cm        tape-measured body length
    BW  (cm)  -> body_width_cm         tape-measured BREAST width  (NOT the silhouette width a photo gives)
    KL, SL, TC, WL are kept for reference but are not features of the current model.
Each row is a different bird (no repeated photos), so chicken_id is the row number.

Every excluded row and the reason is written to the exclusions file; no value is filled in or altered.

Usage (from backend/):
    python scripts/import_awka_dataset.py research_local/zenodo_14994015/awka_local_chickens.xlsx
"""
from __future__ import annotations

import csv
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from read_xlsx_simple import read_first_sheet  # noqa: E402

OUT_DIR = os.path.join("research_local", "zenodo_14994015")
SOURCE = "Zenodo 10.5281/zenodo.14994015 (CC BY 4.0), Isaac & Ernest 2025, Awka Nigeria local chickens"
COLUMNS = ["chicken_id", "actual_weight_kg", "body_length_cm", "body_width_cm", "calibration_method",
           "camera_distance_cm", "breed", "age_days", "sex", "keel_length_cm", "shank_length_cm",
           "thigh_circumference_cm", "wing_length_cm", "source"]


def convert(xlsx_path: str) -> dict:
    rows = read_first_sheet(xlsx_path)
    header = [h.strip().upper() for h in rows[0]]
    idx = {name: header.index(name) for name in ("SEX", "BWT", "BL", "BW", "KL", "SL", "TC", "WL")}
    kept, excluded, seen = [], [], set()
    for n, raw in enumerate(rows[1:], start=2):                 # n = spreadsheet row number
        if len(raw) < len(header) or not any(raw):
            excluded.append((n, "footnote or empty row", " | ".join(raw)[:80]))
            continue
        try:
            sex, bwt, bl, bw, kl, sl, tc, wl = (float(raw[idx[k]]) for k in ("SEX", "BWT", "BL", "BW", "KL", "SL", "TC", "WL"))
        except ValueError:
            excluded.append((n, "non-numeric value", " | ".join(raw)))
            continue
        if not all(math.isfinite(v) and v > 0 for v in (bwt, bl, bw)):
            excluded.append((n, "non-positive weight/length/width", " | ".join(raw)))
            continue
        key = tuple(raw)
        if key in seen:                                           # identical rows may be genuine ties; keep, but report
            pass
        seen.add(key)
        kept.append({
            "chicken_id": f"awka-{n - 1:03d}", "actual_weight_kg": round(bwt, 3), "body_length_cm": round(bl, 2),
            "body_width_cm": round(bw, 2), "calibration_method": "tape_measure", "camera_distance_cm": "",
            "breed": "local normal-feathered (Awka, Nigeria)", "age_days": "",
            "sex": {1.0: "male", 2.0: "female"}.get(sex, str(sex)), "keel_length_cm": kl,
            "shank_length_cm": sl, "thigh_circumference_cm": tc, "wing_length_cm": wl, "source": SOURCE,
        })
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "awka_research.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(kept)
    with open(os.path.join(OUT_DIR, "awka_exclusions.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["spreadsheet_row", "reason", "content"])
        w.writerows(excluded)
    duplicates = len(kept) - len({(r["actual_weight_kg"], r["body_length_cm"], r["body_width_cm"], r["sex"],
                                   r["keel_length_cm"], r["shank_length_cm"], r["thigh_circumference_cm"],
                                   r["wing_length_cm"]) for r in kept})
    return {"rows_read": len(rows) - 1, "kept": len(kept), "excluded": len(excluded),
            "identical_measurement_rows_kept": duplicates, "output": os.path.join(OUT_DIR, "awka_research.csv")}


if __name__ == "__main__":
    print(convert(sys.argv[1]))
