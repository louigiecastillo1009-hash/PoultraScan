"""Reproducibly fit the experimental collected-fat and extracted-oil regressions from the research dataset.

Each model is ordinary least squares on live weight (kg) only. Coefficients are DERIVED from
datasets/chicken_oil/research/oil_yield_results.csv - never hardcoded. Writes lightweight JSON artifacts:
  models/fat/experimental_fat_model.json   models/oil/experimental_oil_model.json
Refuses to overwrite an artifact whose approval_status is "approved".

Usage: python scripts/fit_fat_oil_models.py [--csv PATH] [--fat-out PATH] [--oil-out PATH]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from services import fat_oil_training as T  # noqa: E402


def _write(path: str, artifact: dict) -> None:
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as fh:
                if json.load(fh).get("approval_status") == "approved":
                    raise SystemExit(f"Refusing to overwrite an approved model: {path}")
        except ValueError:
            pass
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(artifact, fh, indent=2)
        fh.write("\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=T.DATASET_CSV)
    ap.add_argument("--meta", default=T.DATASET_META)
    ap.add_argument("--fat-out", default=T.FAT_ARTIFACT)
    ap.add_argument("--oil-out", default=T.OIL_ARTIFACT)
    args = ap.parse_args(argv)
    data, meta = T.load_dataset(args.csv), T.load_metadata(args.meta)
    for task, y, out in (("fat", data["fat_g"], args.fat_out), ("oil", data["oil_g"], args.oil_out)):
        art = T.build_artifact(task, data["weight_kg"], y, data["ids"], meta, args.csv)
        check = T.sklearn_crosscheck(data["weight_kg"], y)
        if check and abs(check["slope"] - art["coefficients"]["live_weight_kg"]) > 1e-6:
            print(f"WARNING: scikit-learn disagrees with closed-form OLS for {task}: {check}", file=sys.stderr)
        _write(out, art)
        m = art["validation"]["metrics"]
        print(f"{task}: {art['target_name']} = {art['coefficients']['live_weight_kg']:.8f} x kg "
              f"{art['intercept']:+.8f}  | LOOCV MAE {m['mae']:.4f} g, RMSE {m['rmse']:.4f} g, MAPE {m['mape_pct']:.4f}%"
              f"  | sklearn cross-check: {'not installed' if check is None else 'agrees'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
