"""Resource probe for small hosts (Render free = 512 MB RAM). Offline: no provider calls.

    python scripts/measure_resources.py [--photo path] [--runs 3] [--out docs/assessment/resources.json]
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv

load_dotenv()


def main():
    import psutil
    ap = argparse.ArgumentParser()
    ap.add_argument("--photo", default="research_local/recognition_eval/flock_multiple/02.jpg")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--out", default="docs/assessment/resources.json")
    args = ap.parse_args()
    proc = psutil.Process()
    mb = lambda: round(proc.memory_info().rss / 2 ** 20, 1)  # noqa: E731
    out = {"python_rss_start_mb": mb()}
    t = time.perf_counter()
    import main as app_main  # noqa: F401 - the real FastAPI app (all routers, models, services)
    out["after_app_import_mb"], out["app_import_s"] = mb(), round(time.perf_counter() - t, 2)
    from scan_cv import pipeline
    data = open(args.photo, "rb").read()
    times = []
    for _ in range(args.runs):
        t = time.perf_counter()
        pipeline.analyze(data, "multiple")
        times.append(round(time.perf_counter() - t, 2))
    out.update(after_first_analyze_mb=mb(), analyze_seconds=times, peak_rss_mb=round(proc.memory_info().peak_wset / 2 ** 20, 1)
               if hasattr(proc.memory_info(), "peak_wset") else mb(), cpu_count=os.cpu_count(),
               segmentation=os.getenv("SCAN_SEGMENTATION", "true"), photo=os.path.basename(args.photo))
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    json.dump(out, open(args.out, "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
