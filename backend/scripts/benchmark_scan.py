"""Benchmark the scan pipeline: real CV + real orchestration code, simulated provider latency.

What is REAL: YOLO/OpenCV timings on real images, RSS memory, the Python orchestration/persistence
code, the number of provider requests and the number of database statements/commits.
What is SIMULATED: provider response time. The scripted providers sleep for the durations given on
the command line (defaults are assumptions, not measurements) so serial vs parallel structure can
be compared; real network latency is NOT measured here.

Usage (from backend/):
  python scripts/benchmark_scan.py cv    [--images N]            # real YOLO/OpenCV timing + memory
  python scripts/benchmark_scan.py pipe  [--runs N] [--obs 3.0 --groq 1.5 --cf 1.2 --db-rtt-ms 0]
  python scripts/benchmark_scan.py imports                        # cold-start import costs
Add --json PATH to save results. --db-rtt-ms adds a SIMULATED per-statement network delay.
"""
from __future__ import annotations

import argparse
import glob
import io
import json
import os
import statistics
import sys
import tempfile
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.setdefault("JWT_SECRET", "bench")
os.environ["AI_AGENTS_ENABLED"] = "true"

ROOT = os.path.join(os.path.dirname(__file__), "..")


def pct(values, p):
    if not values:
        return None
    values = sorted(values)
    k = min(len(values) - 1, max(0, round(p / 100 * (len(values) - 1))))
    return round(values[k], 3)


def summary(values):
    return {"n": len(values), "mean": round(statistics.mean(values), 3) if values else None,
            "p50": pct(values, 50), "p95": pct(values, 95), "max": round(max(values), 3) if values else None}


def rss_mb():
    import psutil
    return round(psutil.Process().memory_info().rss / 1e6, 1)


# --------------------------------------------------------------------------- CV (real)
def bench_cv(args):
    paths = sorted(glob.glob(os.path.join(ROOT, "static", "debug_uploads", "*.jpg")))[: args.images]
    if not paths:
        return {"error": "no images found in static/debug_uploads"}
    images = [open(p, "rb").read() for p in paths]
    out = {"images": len(images), "rss_mb_before_model": rss_mb()}
    from scan_cv import detector, pipeline
    from scan_cv.calibration import calibrate
    from scan_cv.config import load_params
    from scan_cv.quality import decode_image, measure_quality
    params = load_params()

    t = time.perf_counter()
    pipeline.analyze(images[0], "multiple", params)      # includes model import + load
    out["cold_first_analyze_s"] = round(time.perf_counter() - t, 3)
    out["rss_mb_after_model"] = rss_mb()

    totals, stages = [], {"decode": [], "quality": [], "calibrate": [], "detect": [], "rest": []}
    for data in images:
        t0 = time.perf_counter()
        t = time.perf_counter(); img = decode_image(data); stages["decode"].append(time.perf_counter() - t)
        t = time.perf_counter(); measure_quality(img, params); stages["quality"].append(time.perf_counter() - t)
        t = time.perf_counter(); calibrate(img, params); stages["calibrate"].append(time.perf_counter() - t)
        t = time.perf_counter(); detector.detect(img, params); stages["detect"].append(time.perf_counter() - t)
        t = time.perf_counter(); pipeline.analyze(data, "multiple", params); totals.append(time.perf_counter() - t)
    out["warm_analyze_s"] = summary(totals)
    out["warm_stage_s"] = {k: summary(v) for k, v in stages.items() if v and k != "rest"}
    out["rss_mb_after_runs"] = rss_mb()
    out["inference_size"] = params.inference_size
    return out


# ------------------------------------------------------------------ imports (cold start)
def bench_imports(_args):
    import subprocess
    results = {}
    for mod in ("numpy", "cv2", "ultralytics", "google.genai", "httpx", "sqlalchemy", "fastapi",
                "rapidfuzz", "services.knowledge_loader", "scan_cv.pipeline"):
        code = f"import time;t=time.perf_counter();import {mod};print(round(time.perf_counter()-t,3))"
        run = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT)
        results[mod] = float(run.stdout.strip()) if run.returncode == 0 and run.stdout.strip() else None
    return {"import_seconds_fresh_process": results}


# ------------------------------------------------------------ pipeline (sim latency)
def _fake_world(args, tmp):
    from sqlalchemy import create_engine, event
    from sqlalchemy.orm import Session
    from ai.config import DEFAULT_ROUTES, ProviderConfig, Settings
    from ai.orchestrator import Orchestrator
    from ai.providers import Provider
    from database.base import Base
    from models.scan_session import ScanSession, ScanType
    from models.user import User  # noqa: F401
    import utils.image_storage as storage

    storage.UPLOAD_DIR = tmp
    import services.ai_prediction_service as svc
    svc.UPLOAD_DIR = tmp

    engine = create_engine("sqlite://", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    counts = {"statements": 0, "commits": 0}

    @event.listens_for(engine, "before_cursor_execute")
    def _count(conn, cursor, statement, params, context, many):
        counts["statements"] += 1
        if args.db_rtt_ms:
            time.sleep(args.db_rtt_ms / 1000.0)

    @event.listens_for(engine, "commit")
    def _commit(conn):
        counts["commits"] += 1

    requests = {"gemini": 0, "groq": 0, "cloudflare": 0}

    class Sim(Provider):
        def __init__(self, name, delay, answer):
            super().__init__(ProviderConfig(name, True, "k", models=(f"{name}-sim",)))
            self.delay, self.answer = delay, answer

        def _send(self, model, system, user, max_tokens, images):
            requests[self.name] += 1
            time.sleep(self.delay)
            payload = json.loads(user)
            items = [{"chicken": c["chicken"],
                      "observations": [{"symptom": s["symptom"], "verdict": self.answer, "note": "n"}
                                       for s in c["signs"]]} for c in payload["chickens"]]
            return json.dumps({"items": items}), 100, 50

    providers = {"groq": Sim("groq", args.groq, "POSSIBLY_NORMAL"),
                 "cloudflare": Sim("cloudflare", args.cf, "UNSUPPORTED")}
    settings = Settings(providers={n: p.config for n, p in providers.items()},
                        routes={k: list(v) for k, v in DEFAULT_ROUTES.items()}, max_tokens={})
    orch = Orchestrator(settings, providers)
    import ai.agents as agents
    agents.get_orchestrator = lambda: orch

    import utils.health_observation as ho
    from schemas.analysis_schema import ChickenObservation
    regions = {r: "VISIBLE" for r in ho.REGIONS}

    def make_obs(flagged):
        obs = [{"region": "feathers", "symptom": "FEATHERS_RUFFLED", "status": "OBSERVED", "evidence": "seen"}] if flagged else []
        return ChickenObservation.model_validate({
            "chicken_visible": True, "image_quality": {"usable": True}, "regions": regions, "observations": obs})
    state = {"flagged": False}

    def fake_gemini(chunk):
        requests["gemini"] += 1
        time.sleep(args.obs)
        return [make_obs(state["flagged"]) for _ in chunk], {
            "provider": "gemini", "model": "sim", "requests": 1, "prompt_tokens": 0, "output_tokens": 0}
    ho._observe_gemini = fake_gemini

    def det(i):
        return {"detection_id": i, "confidence": 0.9,
                "bounding_box": {"x": 40.0 * i, "y": 40.0, "width": 90.0, "height": 90.0},
                "validation_status": "READY", "valid": True, "message": "ok",
                "features": {"body_length_cm": 30.0, "body_width_cm": 20.0},
                "weight": {"weight_kg": 2.0, "method": "calibrated_regression", "model_version": "t"},
                "weight_eligibility": "ELIGIBLE"}

    def fake_analyze(_img, _mode, *_):
        return {"mode": "multiple", "accepted": True, "total_detected": state["n"], "valid_count": state["n"],
                "needs_rescan_count": 0, "weight_eligible_count": state["n"],
                "detections": [det(i) for i in range(1, state["n"] + 1)], "calibration": {"available": False},
                "quality": {"ok": True, "issues": []}, "guidance": {"message": ""}}
    import services.detection_service as ds
    ds.analyze = fake_analyze
    return engine, counts, requests, state, Session, ScanSession, ScanType


def bench_pipe(args):
    from PIL import Image
    buf = io.BytesIO()
    Image.new("RGB", (2400, 1200), "gray").save(buf, "JPEG")
    photo = buf.getvalue()
    out = {"assumed_provider_latency_s": {"gemini_observation": args.obs, "groq": args.groq,
                                          "cloudflare": args.cf},
           "simulated_db_rtt_ms": args.db_rtt_ms, "scenarios": {}}
    scenarios = [("1 chicken, clean", 1, False), ("4 chickens, clean", 4, False),
                 ("1 chicken, flagged", 1, True), ("8 chickens, flagged", 8, True)]
    with tempfile.TemporaryDirectory() as tmp:
        engine, counts, requests, state, Session, ScanSession, ScanType = _fake_world(args, tmp)
        from services.ai_prediction_service import AIPredictionService
        from services.detection_service import DetectionService
        for label, n, flagged in scenarios:
            times, stmts, commits, reqs = [], [], [], []
            for run in range(args.runs):
                state.update(n=n, flagged=flagged)
                with Session(engine) as db:
                    sid = run * 10 + n + (100 if flagged else 0)
                    db.add(ScanSession(id=sid, farm_id=1, scan_type=ScanType.UPLOAD)); db.commit()
                    DetectionService.detect_and_count(db, sid, photo, "FRONT", mode="multiple")
                    for k in counts:
                        counts[k] = 0
                    for k in requests:
                        requests[k] = 0
                    t = time.perf_counter()
                    result = AIPredictionService.predict(db, sid, "FRONT")
                    times.append(time.perf_counter() - t)
                    stmts.append(counts["statements"]); commits.append(counts["commits"])
                    reqs.append(dict(requests))
                    assert len(result["chickens"]) == n
            out["scenarios"][label] = {
                "predict_wall_s": summary(times), "db_statements_per_scan": stmts[-1],
                "db_commits_per_scan": commits[-1], "provider_requests_per_scan": reqs[-1],
                "final_statuses": sorted({c["screening_status"] for c in result["chickens"]}),
            }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["cv", "pipe", "imports"])
    ap.add_argument("--images", type=int, default=12)
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--obs", type=float, default=3.0, help="simulated Gemini observation seconds")
    ap.add_argument("--groq", type=float, default=1.5, help="simulated Groq seconds")
    ap.add_argument("--cf", type=float, default=1.2, help="simulated Cloudflare seconds")
    ap.add_argument("--db-rtt-ms", type=float, default=0.0, help="SIMULATED per-statement DB delay")
    ap.add_argument("--json")
    args = ap.parse_args()
    result = {"cv": bench_cv, "pipe": bench_pipe, "imports": bench_imports}[args.mode](args)
    text = json.dumps(result, indent=2)
    print(text)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
