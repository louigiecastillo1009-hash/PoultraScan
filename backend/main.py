import os

from dotenv import load_dotenv
load_dotenv()

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from database.migrations_runner import ensure_migrated

from routes.user_route import router as user_router
from routes.auth_route import router as auth_router
from routes.scan_summary_route import router as scan_summary_router
from routes.scan_session_route import router as scan_session_router
from routes.notification_route import router as notification_router
from routes.farm_route import router as farm_router
from routes.activity_log_route import router as activity_log_router
from routes.ai_prediction_route import router as ai_prediction_router
from routes.chicken_image_route import router as chicken_image_router
from routes.scan_photo_route import router as scan_photo_router

from routes.detection_route import router as detection_router
from routes.scan_validation_route import router as scan_validation_router
from routes.research_route import router as research_router
from routes.ai_status_route import router as ai_status_router
from routes.journal_entry_route import router as journal_entry_router
from routes.feedback_route import router as feedback_router
from fastapi.middleware.cors import CORSMiddleware
from middleware.upload_limit import UploadSizeLimit
from services.assessment_gate import AssessmentRejected

def _log_model_status():
    """Make a missing weight/oil model visible in the deploy log immediately."""
    try:
        from services.measurement_status import model_diagnostics
        info = model_diagnostics()
        weight = "ready" if info["weight_model"]["configured"] else "NOT CONFIGURED (WEIGHT_MODEL_NOT_CONFIGURED)"
        oil = "ready" if info["oil_model"]["configured"] else "not configured (research fat/oil regression is used instead; see fat_oil_research_models)"
        if info["weight_model"]["problems"]:
            weight = "REJECTED (WEIGHT_MODEL_INVALID): " + "; ".join(info["weight_model"]["problems"])
        detector = "present" if info["detector_file_present"] else "MISSING"
        print(f"[MODELS] weight_model={weight} oil_model={oil} detector_file={detector}", flush=True)
    except Exception as exc:  # noqa: BLE001 - diagnostics must never stop the API
        print(f"[MODELS] status unavailable: {type(exc).__name__}", flush=True)


def _maybe_warm_detector():
    """Opt-in (SCAN_PRELOAD_MODEL=true): load YOLO in a background thread after startup.

    Off by default: the loaded model costs ~50 MB of RAM with the ONNX detector (measured), which can exceed a small
    instance. When on, startup is not delayed and the first scan skips the ~6 s model load.
    """
    if os.getenv("SCAN_PRELOAD_MODEL", "").lower() not in ("1", "true", "yes"):
        return

    def warm():
        try:
            from scan_cv.detector import _get_model
            _get_model()
        except Exception as exc:  # noqa: BLE001 - never block or crash the API over a warm-up
            print(f"[WARMUP] detector not preloaded: {type(exc).__name__}")

    import threading
    threading.Thread(target=warm, name="detector-warmup", daemon=True).start()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Apply any pending Alembic migrations before the API starts serving,
    # so newly added models always have their tables in the database.
    ensure_migrated()
    _maybe_warm_detector()
    _log_model_status()
    yield


app = FastAPI(lifespan=lifespan)

_origins_env = os.getenv("ALLOWED_ORIGINS")
allow_origins = [o.strip() for o in _origins_env.split(",") if o.strip()] if _origins_env else ["http://localhost:5173"]

# Local development origins must ALWAYS be reachable from the dev server.
# Without them, a locally-running frontend (http://localhost:5173) fails its
# CORS preflight once ALLOWED_ORIGINS is set for the production URL.
LOCAL_DEV_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]
for origin in LOCAL_DEV_ORIGINS:
    if origin not in allow_origins:
        allow_origins.append(origin)

# Added first so CORS (added next) wraps it: even a 413 carries the CORS headers the browser needs to show the message.
app.add_middleware(UploadSizeLimit)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,  # comma-separated in ALLOWED_ORIGINS, defaults to localhost:5173
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



class PublicStaticFiles(StaticFiles):
    """Serves static/ except the folders that hold private photographs. Those are only reachable through the
    authenticated endpoints in routes/scan_photo_route.py, so a copied link never works for someone else."""

    PRIVATE_PREFIXES = ("uploads/chicken_images", "debug_uploads")

    async def get_response(self, path, scope):
        normalised = path.replace("\\", "/").lstrip("/")
        if any(normalised == p or normalised.startswith(p + "/") for p in self.PRIVATE_PREFIXES):
            raise HTTPException(status_code=404, detail="Not found")
        return await super().get_response(path, scope)


app.mount("/static", PublicStaticFiles(directory="static"), name="static")


app.include_router(auth_router)
app.include_router(user_router)
app.include_router(scan_summary_router)
app.include_router(scan_session_router)
app.include_router(notification_router)
app.include_router(farm_router)
app.include_router(activity_log_router)
app.include_router(ai_prediction_router)
app.include_router(chicken_image_router)
app.include_router(scan_photo_router)
app.include_router(detection_router)
app.include_router(scan_validation_router)
app.include_router(research_router)
app.include_router(ai_status_router)
app.include_router(journal_entry_router)
app.include_router(feedback_router)


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}


@app.exception_handler(AssessmentRejected)
async def assessment_rejected_handler(request, exc):
    """A scan that failed the final completeness gate. 422 = an image problem (take another photo), 503 = a system problem
    (retry the same photo). The body is farmer-safe: stable code, short title/message, actions; no technical detail."""
    return JSONResponse(status_code=exc.status_code, content=exc.payload)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request, exc):
    """
    FastAPI strips CORS headers from responses produced by unhandled
    exceptions, so the browser sees a CORS 'error' instead of the real
    500. Turning every unhandled exception into a plain JSON 500 keeps
    the CORS headers (added by CORSMiddleware) in the response so the
    frontend can read the actual status code.
    """
    import logging
    import traceback

    logging.getLogger("uvicorn.error").error(
        f"Unhandled error on {request.method} {request.url.path}:\n"
        f"{traceback.format_exception(type(exc), exc, exc.__traceback__)}"
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Please try again."},
    )