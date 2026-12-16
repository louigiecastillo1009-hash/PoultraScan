"""Before/after assessment COVERAGE on SYNTHETIC weights (software and arithmetic only; says nothing about accuracy).

Question answered: given a valid weight for every chicken in a scan of 1..6 chickens, how many receive fat and oil under
  BEFORE = the 1.6-2.5 kg research range only (ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION=false)
  AFTER  = the existing experimental allometric pathway enabled (0.8-3.4 kg), the default since 2026-12-15
Weights are a fixed grid (0.7-3.6 kg step 0.1, repeated deterministically into groups). It is NOT a sample of real chickens,
so the headline percentages depend entirely on that grid and must not be read as field coverage. Real-world weight
coverage requires the live benchmark (scripts/benchmark_assessment_coverage.py), which uses provider quota and was not run.
No provider is contacted; the regression is local arithmetic. Writes docs/assessment/completeness_benchmark.json.
"""
from __future__ import annotations

import json
import os
import sys
import time

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BACKEND)

from services import assessment_completeness as AC  # noqa: E402
from services import fat_oil_engine as eng  # noqa: E402

GRID = [round(0.7 + 0.1 * i, 1) for i in range(30)]                       # 0.7 .. 3.6 kg
BANDS = {"research_1.6-2.5": lambda w: 1.6 <= w <= 2.5, "experimental_0.8-1.59_and_2.51-3.4": lambda w: (0.8 <= w < 1.6) or (2.5 < w <= 3.4),
         "unsupported_<0.8_or_>3.4": lambda w: w < 0.8 or w > 3.4}


def chicken(w):
    e = eng.estimate_fat_oil(w, weight_source="legacy_visual")
    return {"effective_weight": w, "estimated_fat_g": e["estimated_fat_g"], "estimated_oil_g": e["estimated_oil_g"],
            "effective_oil_ml": e["estimated_oil_ml"], "screening_status": "HEALTHY", "assessable": True, "weight_method": "legacy_visual",
            "oil_status": {"reasons": [{"code": e["reason"]}] if e["reason"] else []}}


def groups(size):
    return [[GRID[(i * size + k) % len(GRID)] for k in range(size)] for i in range(len(GRID))]


def run(flag: str):
    os.environ["ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION"] = flag
    eng.reset_cache()
    out = {"by_group_size": {}, "by_weight_band": {}}
    t = time.perf_counter()
    for size in range(1, 7):
        n = w = f = o = full = 0
        for g in groups(size):
            s = AC.summarize([chicken(x) for x in g])
            n += s["verified_chickens"]; w += s["weight"]; f += s["fat"]; o += s["oil"]; full += s["complete_measurements"]
        out["by_group_size"][size] = {"chickens": n, "weight_pct": 100 * w / n, "fat_pct": 100 * f / n, "oil_pct": 100 * o / n,
                                      "complete_measurement_pct": 100 * full / n}
    for name, pred in BANDS.items():
        ws = [x for x in GRID if pred(x)]
        cs = [chicken(x) for x in ws]
        out["by_weight_band"][name] = {"weights": len(ws), "fat_pct": 100 * sum(AC.has_fat(c) for c in cs) / len(cs),
                                       "oil_pct": 100 * sum(AC.has_oil(c) for c in cs) / len(cs)}
    out["elapsed_ms_total"] = (time.perf_counter() - t) * 1000
    out["estimate_calls"] = 6 * len(GRID) * 3.5
    return out


def main():
    res = {"kind": "SYNTHETIC grid - software/arithmetic coverage only, not field coverage, not accuracy", "grid_kg": [GRID[0], GRID[-1]],
           "before_extrapolation_off": run("false"), "after_extrapolation_on": run("true"),
           "ai_requests_for_fat_oil": {"before": 0, "after": 0, "note": "fat and oil are local arithmetic in both"}}
    os.makedirs(os.path.join(BACKEND, "docs", "assessment"), exist_ok=True)
    json.dump(res, open(os.path.join(BACKEND, "docs", "assessment", "completeness_benchmark.json"), "w"), indent=1)
    for k in ("before_extrapolation_off", "after_extrapolation_on"):
        print(k)
        for size, r in res[k]["by_group_size"].items():
            print("  size", size, {a: round(b, 1) for a, b in r.items()})
        print("  bands", {a: {x: round(y, 1) for x, y in b.items()} for a, b in res[k]["by_weight_band"].items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
