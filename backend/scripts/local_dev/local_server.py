"""Local development launcher for PoultryScan. Production code and backend/.env are NOT modified.

    python scripts/local_dev/local_server.py --mode mock   # no network beyond loopback, canned provider answers (default)
    python scripts/local_dev/local_server.py --mode live   # your existing AI configuration from backend/.env (spends quota)

What it overrides (process environment only; python-dotenv never overrides an already-set variable):
  * database  -> the ISOLATED local MySQL on 127.0.0.1:3307 (scripts/local_dev/start_local_mysql.ps1), never the remote one in .env
  * CORS      -> http://localhost:5173 and http://127.0.0.1:5173
  * SCAN_WEAK_VERIFICATION=true (explicit, so local testing never depends on a default)
mock mode additionally:
  * blanks every provider / storage / mail credential in the process and refuses any non-loopback DNS lookup, so a live call is
    impossible, not merely unlikely;
  * answers the two batch provider calls with clearly labelled canned values ("[MOCK]"); mock answers carry NO weight and NO
    oil figure, so every weight you see comes from the local regression. Nothing mocked is a measurement.
It also serves GET /local-dev/runtime (this launcher only) so you can confirm what is actually running.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import socket
import subprocess
import sys
import time

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
os.chdir(BACKEND)
sys.path.insert(0, BACKEND)

LOCAL_ENV = {
    "DB_HOST": "127.0.0.1", "DB_PORT": "3307", "DB_USER": "root", "DB_PASSWORD": "", "DB_NAME": "poultryscan_local", "DB_SSL_CA": "",
    "ALLOWED_ORIGINS": "http://localhost:5173,http://127.0.0.1:5173", "APP_ENV": "DEVELOPMENT",
    "SCAN_WEAK_VERIFICATION": "true", "FRONTEND_URL": "http://localhost:5173",
}
BLANK_IN_MOCK = ["GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY", "OPENROUTER_VISION_API_KEY", "ROBOFLOW_API_KEY",
                 "CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID", "CLOUDINARY_API_KEY", "CLOUDINARY_API_SECRET",
                 "CLOUDINARY_CLOUD_NAME", "BREVO_API_KEY", "ABSTRACT_API_KEY"]
LOOPBACK = {"localhost", "127.0.0.1", "::1", "0.0.0.0", ""}


def block_non_loopback() -> None:
    real = socket.getaddrinfo

    def guarded(host, *a, **k):
        if str(host).lower() not in LOOPBACK:
            raise OSError(f"[local mock mode] network blocked: {host}")
        return real(host, *a, **k)
    socket.getaddrinfo = guarded


def install_mock_providers(mock_weights: bool = False) -> None:
    from services import ai_prediction_service as svc
    from utils import chicken_verifier

    def classify(crops, *a, **k):
        return [{"disease_name": "Healthy", "confidence_score": 0.5, "framing": "OK", "model_used": "MOCK",
                 "reasoning": "[MOCK] canned provider answer, not an assessment of this chicken."} for _ in crops]

    def insights(items, *a, **k):
        return [{"tips": "[MOCK] canned provider answer, not an observation of this chicken.", "estimated_weight": 0.0,
                 "weight_confidence": 0.0, "estimated_oil_ml": 0.0, "market_ready": False} for _ in items]

    from schemas.analysis_schema import ChickenObservation
    test_weights = [1.7, 2.0, 2.3, 1.9, 2.1, 2.4]

    def observe(crops, notes=None):
        """A neutral observation per crop: no findings. Weight only with --mock-weights, and then a fixed TEST value that is
        NOT an estimate of the chicken (it exists to exercise the weight -> fat/oil plumbing)."""
        obs = [ChickenObservation(image_id=f"image_{i + 1}", chicken_visible=True,
                                  visual_weight_kg=(test_weights[i % 6] if mock_weights else None)) for i in range(len(crops))]
        return obs, {"requests": 0, "prompt_tokens": 0, "output_tokens": 0, "providers": ["MOCK"], "failed": False}

    svc.observe_chickens = observe
    svc.classify_diseases_batch_with_gemini = classify
    svc.get_disease_insights_batch = insights
    chicken_verifier.verify_chicken = lambda image_bytes: None                      # "unavailable": on-device checks decide
    chicken_verifier.ask_objects = lambda image_bytes, prompt, parse: None


def build_app(mode: str, mock_weights: bool = False):
    for k, v in LOCAL_ENV.items():
        os.environ[k] = v
    if mode == "mock":
        for k in BLANK_IN_MOCK:
            os.environ[k] = ""
        os.environ["GEMINI_API_KEY"] = "MOCK-NOT-A-KEY"    # the Gemini client refuses an empty key at import; the network is blocked anyway
        block_non_loopback()
    import main                                           # load_dotenv() runs here and cannot override the values above
    if mode == "mock":
        install_mock_providers(mock_weights)
    from fastapi import APIRouter
    from scan_cv import detector
    from scan_cv.config import load_params
    from scan_cv import object_validation

    started = time.time()
    router = APIRouter()

    @router.get("/local-dev/runtime")
    def runtime():
        params = load_params()
        info = detector.model_info(with_hash=True)
        head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=BACKEND).stdout.strip()
        dirty = subprocess.run(["git", "status", "--short", "--", "scan_cv"], capture_output=True, text=True,
                               cwd=BACKEND).stdout.strip().splitlines()
        src = os.path.join(BACKEND, "scan_cv", "object_validation.py")
        return {"mode": mode, "pid": os.getpid(), "uptime_s": round(time.time() - started), "git_head": head,
                "scan_cv_modified_files": [x[3:] for x in dirty],
                "weak_verification_enabled": params.weak_verification, "weak_verify_max": params.weak_verify_max,
                "has_verify_weak": hasattr(object_validation, "verify_weak"),
                "object_validation_sha256": hashlib.sha256(open(src, "rb").read()).hexdigest()[:16],
                "min_confidence": params.min_confidence, "weak_floor": params.weak_floor,
                "detector": {k: info.get(k) for k in ("mode", "version", "file", "sha256")},
                "database": {"host": os.environ["DB_HOST"], "port": os.environ["DB_PORT"], "name": os.environ["DB_NAME"],
                             "isolated_local": os.environ["DB_HOST"] in ("127.0.0.1", "localhost") and os.environ["DB_PORT"] == "3307"},
                "providers": "mocked, network blocked" if mode == "mock" else "LIVE (credentials from backend/.env)"}

    main.app.include_router(router)
    return main.app


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("mock", "live"), default="mock")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--mock-weights", action="store_true",
                    help="mock mode only: give each chicken a fixed TEST visual weight (not a measurement) to exercise fat/oil")
    a = ap.parse_args()
    app = build_app(a.mode, a.mock_weights and a.mode == 'mock')
    print(f"[local-dev] mode={a.mode} | database=127.0.0.1:3307/poultryscan_local (isolated) | "
          f"SCAN_WEAK_VERIFICATION={os.environ['SCAN_WEAK_VERIFICATION']} | http://{a.host}:{a.port}", flush=True)
    if a.mock_weights and a.mode == "mock":
        print("[local-dev] --mock-weights: weights shown are FIXED TEST VALUES, not estimates of the photographed chickens.", flush=True)
    if a.mode == "live":
        print("[local-dev] LIVE: scans use your provider quota.", flush=True)
    import uvicorn
    uvicorn.run(app, host=a.host, port=a.port, log_level="info")


if __name__ == "__main__":
    main()
