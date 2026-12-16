"""Resource and latency probe for the assessment path (offline: vision call stubbed, no provider, no network).
Each scenario runs in its own process. Writes docs/assessment/final_resources.json. Does NOT replace scripts/measure_resources.py.
  python scripts/measure_assessment_resources.py
"""
import json
import os
import subprocess
import sys
import tempfile
import time

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(BACKEND, "docs", "assessment", "final_resources.json")


def child(depth: str, n: int):
    os.environ["DEPTH_ESTIMATION_ENABLED"] = depth
    sys.path[:0] = [BACKEND, os.path.join(BACKEND, "tests")]
    import cv2
    import psutil
    import main  # noqa: F401
    p = psutil.Process()
    rss = lambda: p.memory_info().rss / 1048576  # noqa: E731
    out = {"depth_enabled": depth, "chickens": n, "rss_after_app_import_mb": rss()}
    from scan_cv import depth as D
    from scan_cv import enrich
    import numpy as np
    d = os.path.join(BACKEND, "datasets", "prepared", "poultryscan_gel_v2_experimental", "images", "heldout_dev")
    img = cv2.imread(os.path.join(d, sorted(os.listdir(d))[0]))
    h, w = img.shape[:2]
    dets = []
    for i in range(n):
        x0 = int(w * (0.05 + 0.15 * i)); contour = [[x0 / w, 0.2], [(x0 + 0.12 * w) / w, 0.2], [(x0 + 0.12 * w) / w, 0.7], [x0 / w, 0.7]]
        dets.append({"segmentation": {"reliable": True, "contour_norm": contour}, "features": {}})
    t = time.perf_counter()
    summary = {"depth": "off"}
    if D.enabled():     # the same calls enrich_detections makes: ONE depth map, one mask per chicken
        dmap = D.depth_map(img)
        for x in dets:
            m = enrich.contour_mask(x["segmentation"], w, h)
            x["features"]["depth"] = D.depth_features(dmap, m)
        D.release()
        summary = {"depth": "ok"}
    out["enrich_ms"] = (time.perf_counter() - t) * 1000
    out["enrich_summary"] = summary
    out["rss_after_depth_mb"] = rss()
    out["depth_features_per_chicken"] = [bool((x["features"].get("depth") or {}).get("available")) for x in dets]
    print("RESULT " + json.dumps(out))


def main_():
    if len(sys.argv) > 3 and sys.argv[1] == "--child":
        return child(sys.argv[2], int(sys.argv[3]))
    res = []
    for depth, n in (("false", 1), ("true", 1), ("true", 6)):
        r = subprocess.run([sys.executable, "-I", __file__, "--child", depth, str(n)], capture_output=True, text=True, cwd=BACKEND, timeout=600)
        line = [x for x in r.stdout.splitlines() if x.startswith("RESULT ")]
        res.append(json.loads(line[-1][7:]) if line else {"error": (r.stderr or r.stdout)[-500:]})
        print(res[-1])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1)


if __name__ == "__main__":
    raise SystemExit(main_())
