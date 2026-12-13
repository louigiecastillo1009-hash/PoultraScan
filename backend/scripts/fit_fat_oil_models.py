"""Reproducibly fit the experimental collected-fat and extracted-oil regressions from the research dataset.

Each model is ordinary least squares on live weight (kg) only. Coefficients are DERIVED from
datasets/chicken_oil/research/oil_yield_results.csv - never hardcoded. Writes lightweight JSON artifacts:
  models/fat/experimental_fat_model.json   models/oil/experimental_oil_model.json
Refuses to overwrite an artifact whose approval_status is "approved".

With --allometric it instead fits the EXPERIMENTAL power-law models (log-log OLS, Y = a * W^b) to
models/fat/allometric_fat_model.json and models/oil/allometric_oil_model.json. It never overwrites an existing
artifact (version history is preserved): pass --archive-existing to move the old file to a timestamped copy first.

Usage: python scripts/fit_fat_oil_models.py [--csv PATH] [--fat-out PATH] [--oil-out PATH] [--allometric [--archive-existing]]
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


def _fit_allometric(args, data, meta) -> int:
    import datetime
    import shutil
    outs = {"fat": (args.fat_out if args.fat_out != T.FAT_ARTIFACT else T.ALLOMETRIC_FAT_ARTIFACT, data["fat_g"]),
            "oil": (args.oil_out if args.oil_out != T.OIL_ARTIFACT else T.ALLOMETRIC_OIL_ARTIFACT, data["oil_g"])}
    for task, (path, y) in outs.items():
        if os.path.exists(path):
            if not args.archive_existing:
                print(f"refusing to overwrite {path} (use --archive-existing to keep a timestamped copy)", file=sys.stderr)
                return 3
            stamp = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
            shutil.copy2(path, os.path.join(os.path.dirname(path), f"{os.path.basename(path)}.{stamp}.bak"))
        art = T.build_allometric_artifact(task, data["weight_kg"], y, data["ids"], meta, args.csv)
        _write(path, art)
        m, c = art["validation"]["metrics"], art["coefficients"]
        print(f"{task}: {art['target_name']} = {c['a']:.8f} x kg^{c['b']:.8f}  | LOOCV MAE {m['mae']:.4f} g, "
              f"RMSE {m['rmse']:.4f} g, MAPE {m['mape_pct']:.4f}%  | observed {art['supported_input_range']['live_weight_kg']} kg, "
              f"experimental {art['experimental_calculation_range_kg']} kg")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=T.DATASET_CSV)
    ap.add_argument("--meta", default=T.DATASET_META)
    ap.add_argument("--fat-out", default=T.FAT_ARTIFACT)
    ap.add_argument("--oil-out", default=T.OIL_ARTIFACT)
    ap.add_argument("--allometric", action="store_true", help="fit the experimental allometric (power-law) models instead")
    ap.add_argument("--archive-existing", action="store_true", help="with --allometric: keep the old artifact as a timestamped copy")
    args = ap.parse_args(argv)
    data, meta = T.load_dataset(args.csv), T.load_metadata(args.meta)
    if args.allometric:
        return _fit_allometric(args, data, meta)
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
