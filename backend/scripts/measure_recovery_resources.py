"""Whole-process memory and cold-load time for the recovery study (not the older small-host probe measure_resources.py) (criteria C7/C8). Research only; wires nothing.

Each scenario runs in its OWN subprocess so numbers are not contaminated by earlier loads:
  base      application import only (no model)
  original  base + the production detector loaded and run on one image
  both      original resident + candidate resident (keep-loaded policy)
  lazy      original resident; candidate loaded, used on one image, then released (load/run/release policy)
Writes docs/recovery/resources.json. Never calls a provider.
"""
from __future__ import annotations

import gc
import json
import os
import subprocess
import sys
import time

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(BACKEND, "docs", "recovery", "resources.json")
CAND = "models/candidates/poultryscan_gel_yolo_v2.onnx"
ORIG = "models/chicken_counter.onnx"


def child(scenario: str):
    sys.path.insert(0, BACKEND)
    import cv2
    import psutil
    from scan_cv import detector
    from scan_cv.config import ScanParams

    def rss():
        return psutil.Process().memory_info().rss / 1048576
    out = {"scenario": scenario, "rss_start_mb": rss()}
    import main  # noqa: F401 - the real application import (routers, services), as in production
    out["rss_after_app_import_mb"] = rss()
    img = cv2.imread(os.path.join(BACKEND, "datasets", "prepared", "pio_detection", "images", "val", sorted(
        f for f in os.listdir(os.path.join(BACKEND, "datasets", "prepared", "pio_detection", "images", "val")) if "__c" in f)[0]))
    params = ScanParams()

    def use(path):
        detector.EXPLICIT_OVERRIDE = True
        detector.MODEL_PATH = os.path.join(BACKEND, path)
        detector.reset()
        t = time.perf_counter()
        detector._get_model()
        load_ms = (time.perf_counter() - t) * 1000
        t = time.perf_counter()
        detector.detect(img, params)
        first_ms = (time.perf_counter() - t) * 1000
        t = time.perf_counter()
        for _ in range(5):
            detector.detect(img, params)
        return load_ms, first_ms, (time.perf_counter() - t) * 1000 / 5

    if scenario == "base":
        pass
    elif scenario == "original":
        out["load_ms"], out["first_detect_ms"], out["steady_detect_ms"] = use(ORIG)
    elif scenario == "both":
        use(ORIG)
        out["rss_original_resident_mb"] = rss()
        import onnxruntime as ort
        sess_o = detector._session if hasattr(detector, "_session") else None
        use(CAND)       # reset() drops the first session reference; a true keep-both needs a second session, measured below
        out["rss_candidate_replacing_mb"] = rss()
        so = ort.InferenceSession(os.path.join(BACKEND, ORIG), providers=["CPUExecutionProvider"])
        sc = ort.InferenceSession(os.path.join(BACKEND, CAND), providers=["CPUExecutionProvider"])
        out["rss_two_sessions_resident_mb"] = rss()
        del so, sc, sess_o
    elif scenario == "lazy":
        use(ORIG)
        out["rss_original_resident_mb"] = rss()
        import onnxruntime as ort
        t = time.perf_counter()
        sc = ort.InferenceSession(os.path.join(BACKEND, CAND), providers=["CPUExecutionProvider"])
        out["candidate_cold_load_ms"] = (time.perf_counter() - t) * 1000
        out["rss_candidate_loaded_mb"] = rss()
        del sc
        gc.collect()
        out["rss_after_release_mb"] = rss()
    out["rss_end_mb"] = rss()
    out["peak_rss_mb"] = psutil.Process().memory_info().peak_wset / 1048576 if hasattr(psutil.Process().memory_info(), "peak_wset") else None
    print("RESULT " + json.dumps(out))


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--child":
        return child(sys.argv[2])
    res = {}
    for sc in ("base", "original", "both", "lazy"):
        r = subprocess.run([sys.executable, "-I", __file__, "--child", sc], capture_output=True, text=True, cwd=BACKEND, timeout=600)
        line = [ln for ln in r.stdout.splitlines() if ln.startswith("RESULT ")]
        res[sc] = json.loads(line[-1][7:]) if line else {"error": (r.stderr or r.stdout)[-400:]}
        print(sc, json.dumps(res[sc]))
    json.dump(res, open(OUT, "w"), indent=1)


if __name__ == "__main__":
    raise SystemExit(main())
