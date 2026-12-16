import os
import time
import uuid
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from fastapi import HTTPException, status, UploadFile
from PIL import UnidentifiedImageError

from models.detected_chicken import DetectedChicken
from models.chicken_image import ChickenImage
from models.ai_prediction import AIPrediction
from models.scan_summary import ScanSummary
from models.farm import Farm
from models.scan_photo import ScanPhoto
from utils.image_compression import compress_image
from utils.image_converter import ImageDimensionsError, check_decodable
from utils.image_cropper import RECOVERY_PADDING_RATIO, crop_chicken_image, decode_photo
from utils.image_storage import save_compressed_image, UPLOAD_DIR
from utils.gemini_client import get_disease_insights_batch, GeminiInsightsError
from utils.gemini_disease_classifier import (
    classify_diseases_batch_with_gemini,
    DiseaseClassificationError,
    CANNOT_ASSESS_USER_MESSAGE,
)
from utils.openrouter_vision import (
    classify_diseases_batch_openrouter,
    get_disease_insights_batch_openrouter,
    OpenRouterVisionError,
)
from services import assessment_gate
from utils.market_readiness import SCREENING_STATUSES, assess_market_readiness, decide_market_readiness
import json
import logging
from ai.agents import ReviewItem, review_screenings
from services.health_engine import screen_chicken, legacy_disease_label, summarize_screening
from services.measurement_status import oil_status, weight_status
from services.oil_estimator import estimate_oil, measured_yield_or_none, OilMeasurementError
from services.weight_estimator import estimate_weight
from utils.health_observation import observe_chickens

from services.scan_summary_service import ScanSummaryService
from services.notification_service import NotificationService
from schemas.notification_schema import CreateNotificationSchema
from models.scan_session import ScanSession, ScanStatus

logger = logging.getLogger("poultry.scan")

from utils.user_messages import ERRORS, HEALTH_LABELS  # noqa: E402

MAX_FILE_SIZE_MB = 10
UPLOAD_DIR = os.path.join("static", "uploads", "chicken_images")

os.makedirs(UPLOAD_DIR, exist_ok=True)


def ai_weight_enabled() -> bool:
    """EXPERIMENTAL_AI_WEIGHT_ENABLED=false switches the unvalidated visual weight guess OFF (strict measurement
    mode): the scan then reports weight as unavailable instead of an AI number. Default true keeps today's behaviour."""
    import os
    return os.getenv("EXPERIMENTAL_AI_WEIGHT_ENABLED", "true").strip().lower() in ("1", "true", "yes", "on")


class AIPredictionService:
    @staticmethod
    def assessment_status(disease, model):
        # Only a retake (bad framing / truly unusable photo) is not
        # assessable. A usable photo with no specific condition (UNKNOWN)
        # is still an assessed observation: "no clear signs detected".
        if disease == "CANNOT_ASSESS":
            return "RETAKE"
        if model == "n/a":
            return "UNAVAILABLE"
        return "ASSESSED"

    @staticmethod
    def _effective_values(chicken, prediction=None, screening=None):
        """The ONE weight every dependent value uses (services.weight_selection). Typed weight > recognised
        scale reading > calibrated regression > experimental AI estimate. The AI estimate stays stored."""
        from services.weight_selection import select_weight, verified_scale
        measured_weight = chicken.measured_weight_kg
        measured_oil = chicken.measured_oil_ml
        estimated_weight = prediction.estimated_weight if prediction is not None else None
        estimated_oil = prediction.estimated_oil_ml if prediction is not None else None
        if screening is None:
            try:
                screening = json.loads(getattr(prediction, "health_screening", None) or "null")
            except (TypeError, ValueError):
                screening = None
        scale = verified_scale(screening)

        calibrated = getattr(chicken, "calibrated_weight_kg", None)
        chosen = select_weight(measured_weight, scale, calibrated, estimated_weight, ai_weight_enabled())
        weight, source, method = chosen["weight"], chosen["source"], chosen["method"]
        # Same decision, now with the evidence behind it (tier, angle, calibration, fallback reason). A weight that
        # only the unvalidated AI guess supports is withheld when the scan evidence is INSUFFICIENT for weight.
        from services.scan_quality_tier import assess as tier_assess, signals_from
        from services.weight_selection import select_with_provenance
        tier = tier_assess(signals_from(chicken, screening, verified_scale=bool(scale)))
        provenance = select_with_provenance(
            measured_weight, scale, calibrated, estimated_weight, ai_weight_enabled(), tier=tier["tier"],
            camera_angle=((screening or {}).get("camera_view") or {}).get("camera_angle"),
            calibration_available=getattr(chicken, "scale_px_per_cm", None) is not None)
        provenance["tier_reasons"], provenance["guidance"] = tier["reasons"], tier["guidance"]
        if method == "legacy_visual" and provenance["weight"] is None:
            weight = source = method = None
        oil = measured_oil if measured_oil is not None else estimated_oil
        oil_g = getattr(prediction, "estimated_oil_g", None) if prediction is not None else None
        oil_method = getattr(prediction, "oil_method", None) if prediction is not None else None
        from services import fat_oil_engine
        fat_g = getattr(prediction, "estimated_fat_g", None) if prediction is not None else None
        fat_record = fat_oil_engine.parse_record(getattr(prediction, "fat_oil_estimate", None))
        if measured_oil is None and weight is not None and (method in ("user_measured", "scale_reading")
                                                           or (oil is None and oil_g is None)):
            # The weight arrived after the AI estimate (scale reading / user weight): derive the oil prediction
            # from THAT weight with the same deterministic function. Never keep oil computed from an earlier guess.
            derived = estimate_oil(float(weight), 0.0 if method in ("user_measured", "scale_reading") else None,
                                   weight_source=method)
            oil, oil_g, oil_method = derived["estimated_oil_ml"], derived["estimated_oil_g"], derived["method"]
            estimated_oil = oil if oil is not None else estimated_oil
            fat_g, fat_record = derived.get("estimated_fat_g"), fat_oil_engine.record_of(derived, internal=True)
        if fat_record is None and oil_method == "assumption":
            # Older scan: its oil came from the retired fixed assumption. Keep that provenance visible; never re-derive.
            fat_record = {"status": "LEGACY", "prediction_method": "assumption", "model_status": "legacy_unvalidated"}
        from services.accuracy import weight_errors
        return {
            # The scanner's own predictions are kept apart from the actual weight, so accuracy can be judged.
            "predicted_weight_kg": float(calibrated) if calibrated is not None else None,
            "ai_visual_weight_kg": float(estimated_weight) if estimated_weight else None,
            "weight_prediction_error": weight_errors(measured_weight, calibrated, estimated_weight),
            "estimated_oil_g": float(oil_g) if oil_g is not None else None,
            "oil_method": "user_measured" if measured_oil is not None else oil_method,
            "effective_weight": float(weight) if weight is not None else None,
            "effective_oil_ml": float(oil) if oil is not None else None,
            "weight_status": weight_status(chicken, float(weight) if weight is not None else None,
                                           **AIPredictionService._status_extras(prediction, provenance["guidance"])),
            "oil_status": oil_status(weight, {"estimated_oil_g": oil_g, "estimated_oil_ml": oil,
                                              "reason": (fat_record or {}).get("reason")}),
            "estimated_fat_g": float(fat_g) if fat_g is not None else None,
            "fat_oil": fat_oil_engine.public_record(fat_record),
            "fat_oil_record": fat_record,   # internal: persisted/inspected by the backend, stripped from API output
            "weight_source": source,
            "weight_method": method,
            "weight_provenance": provenance,
            # Only a scale reading is verified; calibrated/legacy are estimates.
            "weight_verified": method in ("user_measured", "scale_reading"),
            # Scale evidence behind the selected weight (None unless the scale was selected): lets the UI say
            # "Scale reading" and lets research know how strongly it was checked. Never a claim of lab accuracy.
            "scale_evidence": ({k: scale[k] for k in ("display_type", "approximate", "verification", "dual_verified")}
                               if method == "scale_reading" else None),
            # How the experimental AI estimate was supported (None for every other source).
            "weight_basis": __import__("services.weight_evidence", fromlist=["weight_basis"]).weight_basis(chicken)
                            if method == "legacy_visual" else None,
            "weight_experimental": method in ("calibrated_regression", "legacy_visual"),
            "oil_source": "user" if measured_oil is not None else ("ai" if estimated_oil is not None else None),
        }

    @staticmethod
    def _status_extras(prediction, guidance: list[str] | None = None) -> dict:
        """Specific capture-problem note and optional hints saved with a prediction's screening (older rows: none)."""
        try:
            data = json.loads(getattr(prediction, "health_screening", None) or "null") or {}
        except (TypeError, ValueError):
            data = {}
        from services.weight_evidence import hints
        tips = list(dict.fromkeys(hints(data) + list(guidance or [])))      # capture guidance never blocks a result
        if not data and not tips:
            return {}
        return {"note": data.get("visual_weight_note"), "hints": tips}

    @staticmethod
    def _mask_json(chicken) -> dict:
        try:
            return json.loads(chicken.mask_features) if getattr(chicken, "mask_features", None) else {}
        except (TypeError, ValueError):
            return {}

    @staticmethod
    def _describe(seg: dict | None, chicken=None, label: str = "") -> str | None:
        """Facts the software measured from one outline. Pixels and ratios only; centimetres only when a marker
        gave this very photo a scale. Returns None when nothing reliable exists (the AI then sees none)."""
        if not seg or not seg.get("reliable"):
            return None
        parts = [f"{label}silhouette covers {seg['mask_area_fraction'] * 100:.0f}% of the photo",
                 f"body length-to-width ratio {seg['length_to_width']}"]
        if chicken is not None and getattr(chicken, "scale_px_per_cm", None):
            parts.append(f"marker scale found: outline about {seg['oriented_length_px'] / chicken.scale_px_per_cm:.0f} cm "
                         f"by {seg['oriented_width_px'] / chicken.scale_px_per_cm:.0f} cm (approximate)")
        else:
            parts.append("no marker scale, so no physical size is known")
        if seg.get("touches_edge"):
            parts.append("part of the bird touches the photo edge")
        from services.weight_evidence import depth_note
        if depth_note(seg):
            parts.append(depth_note(seg))
        return "; ".join(parts)

    @staticmethod
    def _feature_notes(chickens) -> list[str | None]:
        out = []
        for chicken in chickens:
            data = AIPredictionService._mask_json(chicken)
            note = AIPredictionService._describe(data, chicken, "side view: " if data.get("top_view") else "")
            vis = data.get("visibility") or {}
            if vis.get("edges") and vis.get("level") == "SUFFICIENT":
                edge = ("part of this bird may be outside the photo (it touches the " + "/".join(vis["edges"])
                        + " edge): judge only what is visible, do not assume the hidden part, and return null if the body is not clear")
                note = f"{note}; {edge}" if note else edge
            out.append(note)
        from services import perspective_evidence
        if perspective_evidence.context_enabled():   # experimental, default off
            try:
                extra = perspective_evidence.context_notes(chickens)
                out = [f"{n}; {e}" if n and e else (n or e) for n, e in zip(out, extra)]
            except Exception:  # noqa: BLE001 - optional context must never break a scan
                pass
        return out

    @staticmethod
    def _second_views(chickens, photos, crops) -> list[dict]:
        """Enhanced Scan: the TOP photo of each chicken that has one, cropped like the primary photo."""
        top_photos = {p.scan_session_id: p for p in photos if getattr(p, "angle", None) == "TOP"}
        extras = []
        for index, chicken in enumerate(chickens):
            top = AIPredictionService._mask_json(chicken).get("top_view")
            photo = top_photos.get(chicken.scan_session_id) if top else None
            if not top or photo is None or not top.get("segmentation"):
                continue
            path = os.path.join(UPLOAD_DIR, os.path.basename(photo.image_url))
            if not os.path.exists(path):
                continue
            box = top["box_center"]
            with open(path, "rb") as handle:
                crop = crop_chicken_image(handle.read(), box["x"], box["y"], box["width"], box["height"])
            note = AIPredictionService._describe(top["segmentation"], None, "top view: ")
            if top.get("scale_px_per_cm") and note:
                seg = top["segmentation"]
                note += (f"; marker scale in this photo: outline about {seg['oriented_length_px'] / top['scale_px_per_cm']:.0f} cm "
                         f"by {seg['oriented_width_px'] / top['scale_px_per_cm']:.0f} cm (approximate)")
            extras.append({"index": index, "crop": crop, "note": note})
        return extras

    @staticmethod
    def _merge_views(primary, extra_obs, extras):
        from services.feature_aggregation import merge_observation
        merged = list(primary)
        for info, obs in zip(extras, extra_obs):
            i = info["index"]
            if obs is None:
                continue
            if merged[i] is None:
                merged[i] = obs
                continue
            as_dict = lambda o: o.model_dump(mode="json") if hasattr(o, "model_dump") else dict(o)  # noqa: E731
            data = merge_observation(as_dict(merged[i]), as_dict(obs))
            try:
                merged[i] = type(merged[i]).model_validate(data) if hasattr(merged[i], "model_validate") else data
            except Exception:  # noqa: BLE001 - keep the primary photo's observation if the merge is malformed
                pass
        return merged

    @staticmethod
    def _attach_scan_method(screenings, chickens, notes) -> None:
        """Label how each result was produced, so research can compare methods and the UI can say what was used."""
        from services.feature_aggregation import aggregate, consistency
        for i, (screening, chicken) in enumerate(zip(screenings, chickens)):
            data = AIPredictionService._mask_json(chicken)
            top = data.get("top_view")
            side_seg = data if data.get("reliable") is not None else None
            info = {"scan_method": "enhanced" if top else "quick",
                    "weight_context": "features" if (notes[i] if i < len(notes) else None) else "none",
                    "segmentation": ("reliable" if (side_seg or {}).get("reliable") else
                                     ("unreliable" if side_seg else "unavailable"))}
            if top:
                top_seg = top.get("segmentation")
                info["views"] = ["side", "top"]
                info["aggregate"] = aggregate(side_seg, top_seg,
                                              side_scale_px_per_cm=getattr(chicken, "scale_px_per_cm", None),
                                              top_scale_px_per_cm=top.get("scale_px_per_cm"))
                info["consistency"] = consistency(side_seg, top_seg, top.get("user_confirmed"))
                from scan_cv.geometry import fuse_views
                info["geometry"] = fuse_views((data.get("geometry") or None), (top.get("geometry") or None),
                                              same_session=top.get("user_confirmed") is not False)
            screening["scan_info"] = info
            # Camera angle from the stored outline (no AI call); routes models by supported angle. Unknown stays unknown.
            from scan_cv import view_angle
            view = view_angle.classify({"solidity": data.get("solidity")} if data.get("solidity") is not None else None)
            view["compatible_model_ids"] = [m.get("model_id") for m in
                                            view_angle.compatible_models(view["camera_angle"], view_angle.approved_models())]
            screening["camera_view"] = view

    @staticmethod
    def _attach_scale_readings(screenings, chickens, raw_photos) -> dict:
        """One whole-photo scale read per distinct photo (not per chicken, never on live frames), skipped
        when every chicken in the photo already has a user-confirmed weight, and switched off with
        SCAN_SCALE_READING=false. The result is a SUGGESTION stored with each chicken's screening; it
        becomes the chicken's weight only when the user confirms it. A reading the AI could have copied
        into its own visual weight estimate removes that estimate, so research accuracy stays honest."""
        from services.scene_context import interpret_scale_display
        from utils.scale_reader import read_scale

        usage = {"requests": 0, "photos": 0}
        if os.getenv("SCAN_SCALE_READING", "true").lower() in ("0", "false", "no", "off"):
            return usage
        groups: dict = {}
        for index, chicken in enumerate(chickens):
            groups.setdefault(getattr(chicken, "scan_photo_id", None), []).append(index)
        for photo_id, indexes in groups.items():
            raw = raw_photos.get(photo_id)
            if raw is None or all(chickens[i].measured_weight_kg is not None for i in indexes):
                continue
            usage["photos"] += 1
            reading = read_scale(raw)
            usage["requests"] += 1 if reading is not None else 0
            if reading is None:
                continue                      # keep whatever the crop-based reading found, if anything
            block = interpret_scale_display(reading, chickens_in_photo=len(indexes))
            for i in indexes:
                if block["status"] == "NOT_PRESENT" and (screenings[i].get("scale_reading") or {}).get("status") not in (None, "NOT_PRESENT"):
                    continue                  # the crop saw something the full photo did not: leave it
                screenings[i]["scale_reading"] = dict(block)
                kg = block.get("suggested_weight_kg") or block.get("scale_weight_kg")
                guess = screenings[i].get("visual_weight_kg")
                if kg and guess and abs(guess - kg) / kg <= 0.005:
                    screenings[i]["visual_weight_kg"] = None   # indistinguishable from copying the display
                    screenings[i]["visual_weight_note"] = "dropped_matches_scale"
        return usage

    @staticmethod
    def _clean_reported(reported_symptoms) -> list[str]:
        """Keep only vocabulary ids; free text from the client never reaches the engine."""
        from services.knowledge_loader import load_knowledge
        known = load_knowledge().reportable
        return [r for r in dict.fromkeys(reported_symptoms or []) if r in known]

    @staticmethod
    def _weight_caveat(screening) -> str | None:
        """The size-based estimate was not validated on sitting birds; say so instead of hiding it."""
        scene = (screening or {}).get("scene") or {}
        if scene.get("posture") in ("sitting", "resting", "crouching") or scene.get("on_scale"):
            return ("The bird is sitting or restrained, so the size-based weight estimate may be less "
                    "reliable. A weight from the scale is more accurate.")
        return None

    @staticmethod
    def _screening_fields(prediction):
        data = None
        if prediction.health_screening:
            try:
                data = json.loads(prediction.health_screening)
            except (TypeError, ValueError):
                data = None
        return {
            "screening_status": prediction.screening_status,
            "screening_label": data.get("status_label") if data else None,
            "health_screening": data,
            "weight_caveat": AIPredictionService._weight_caveat(data),
            "knowledge_version": prediction.knowledge_version,
        }

    @staticmethod
    def _record_analyzed(db, photos, detected_chickens, chickens_result) -> None:
        """Fill `analyzed` in each photo's count audit: how many of ITS detected chickens got a usable assessment."""
        try:
            usable = {c["detected_chicken_id"] for c in chickens_result if c.get("assessable") is not False}
            per_photo: dict[int, int] = {}
            for chicken in detected_chickens:
                if chicken.id in usable and chicken.scan_photo_id is not None:
                    per_photo[chicken.scan_photo_id] = per_photo.get(chicken.scan_photo_id, 0) + 1
            for photo in photos:
                if not photo.detection_audit:
                    continue
                audit = json.loads(photo.detection_audit)
                audit["analyzed"] = per_photo.get(photo.id, 0)
                photo.detection_audit = json.dumps(audit, separators=(",", ":"))
            db.commit()
        except Exception:  # noqa: BLE001 - an audit note must never fail a scan
            db.rollback()

    @staticmethod
    def _readiness(weight, healthy, screening_status, weight_method=None):
        """Screened chickens use the deterministic screening-aware rule; legacy records keep the old one.
        `weight_method` lets the rule refuse an affirmative "ready" that rests on an unvalidated AI visual guess."""
        if screening_status in SCREENING_STATUSES:
            return decide_market_readiness(weight, screening_status, weight_method)
        return assess_market_readiness(weight, healthy, weight_method)

    # Validation statuses that still allow visual health screening.
    HEALTH_ELIGIBLE = ("READY", "TOO_CLOSE", "TOO_FAR", "INSUFFICIENT_FRAMING", "AI_CONFIRMED")

    @staticmethod
    def _validation_fields(chicken):
        return {
            "validation_status": chicken.validation_status,
            "validation_message": chicken.validation_message,
            "weight_eligibility": chicken.weight_eligibility,
            "scan_mode": chicken.scan_mode,
            "scale_px_per_cm": chicken.scale_px_per_cm,
            "body_length_cm": chicken.body_length_cm,
            "body_width_cm": chicken.body_width_cm,
            "weight_model_version": chicken.weight_model_version,
        }

    @staticmethod
    def _weight_trace(chicken, raw_provider_weight, effective_weight, fat_oil, weight_info, fallback_note) -> dict:
        """Where each weight number came from, per chicken, so identical figures can be told apart from a mapping or
        truncation artefact. Numbers only: no provider response text, key or configuration."""
        fo = fat_oil or {}
        regression_input = fo.get("processed_weight_kg")
        return {
            "detected_chicken_id": chicken.id, "tracking_id": chicken.tracking_id,
            "raw_provider_weight_kg": float(raw_provider_weight) if raw_provider_weight is not None else None,
            "validated_weight_kg": effective_weight,
            "regression_input_kg": regression_input,
            "displayed_weight_kg": fo.get("display_weight_kg"),
            "truncated_before_regression": (regression_input is not None and effective_weight is not None
                                            and abs(float(effective_weight) - float(regression_input)) > 1e-9),
            "weight_source": weight_info.get("weight_source"), "weight_method": weight_info.get("weight_method"),
            "fallback_reason": fallback_note,
        }

    @staticmethod
    def _aggregate(chickens_result, skipped):
        """Totals cover ONLY the analyzed (eligible) chickens; say so explicitly."""
        weights = [c["effective_weight"] for c in chickens_result if c["effective_weight"]]
        total = round(sum(weights), 2)
        from services import assessment_completeness
        return {
            "assessment_coverage": assessment_completeness.summarize(chickens_result, skipped),
            "total_detected": len(chickens_result) + len(skipped),
            # Every persisted chicken is an object-VERIFIED chicken (rejected candidates are never stored), so this is the
            # verified count; analyzed_count = verified chickens that received an assessment; the rest need another scan.
            "verified_count": len(chickens_result) + len(skipped),
            "analyzed_count": len(chickens_result),
            "needs_rescan_count": len(skipped),
            "weighed_count": len(weights),
            "total_weight": total,
            "average_weight": round(total / len(weights), 2) if weights else None,
            "aggregate_scope": "eligible_only" if skipped else "all",
            "screening_counts": {
                status: sum(1 for c in chickens_result if c.get("screening_status") == status)
                for status in sorted({c.get("screening_status") for c in chickens_result if c.get("screening_status")})
            },
        }

    @staticmethod
    def _skipped_chickens(db, scan_session_id):
        rows = (
            db.query(DetectedChicken)
            .filter(
                DetectedChicken.scan_session_id == scan_session_id,
                DetectedChicken.validation_status.isnot(None),
                DetectedChicken.validation_status.notin_(AIPredictionService.HEALTH_ELIGIBLE),
            )
            .order_by(DetectedChicken.tracking_id)
            .all()
        )
        return [{
            "detected_chicken_id": c.id, "tracking_id": c.tracking_id,
            "validation_status": c.validation_status,
            "reason": c.validation_message or "Needs another scan.",
            "estimated_weight": None, "requires_rescan": True,
        } for c in rows]

    @staticmethod
    def _oil_yield(chicken):
        try:
            return measured_yield_or_none(chicken.measured_oil_weight_g, chicken.measured_fat_weight_g)
        except OilMeasurementError:
            return None

    @staticmethod
    def _measurement_response(db, chicken):
        prediction = (
            db.query(AIPrediction)
            .filter(AIPrediction.detected_chicken_id == chicken.id)
            .order_by(AIPrediction.id.desc())
            .first()
        )
        session = db.query(ScanSession).filter(ScanSession.id == chicken.scan_session_id).first()
        effective = AIPredictionService._effective_values(chicken, prediction)
        healthy = (
            AIPredictionService._is_healthy(prediction.disease, prediction.disease_confidence)
            if prediction is not None else None
        )
        readiness = AIPredictionService._readiness(
            effective["effective_weight"], healthy, getattr(prediction, "screening_status", None),
            effective["weight_method"])
        return {
            "detected_chicken_id": chicken.id,
            "measured_weight_kg": float(chicken.measured_weight_kg) if chicken.measured_weight_kg is not None else None,
            "measured_height_cm": float(chicken.measured_height_cm) if chicken.measured_height_cm is not None else None,
            "measured_oil_ml": float(chicken.measured_oil_ml) if chicken.measured_oil_ml is not None else None,
            "camera_distance_cm": chicken.camera_distance_cm, "bird_tag": chicken.bird_tag, "breed": chicken.breed,
            "age_days": chicken.age_days, "research_notes": chicken.research_notes,
            "measured_fat_weight_g": float(chicken.measured_fat_weight_g) if chicken.measured_fat_weight_g is not None else None,
            "measured_oil_weight_g": float(chicken.measured_oil_weight_g) if chicken.measured_oil_weight_g is not None else None,
            "oil_yield_percent": AIPredictionService._oil_yield(chicken),
            **effective,
            **readiness,
        }

    @staticmethod
    def save_measurements(db, chicken_id, user_id, measurements):
        chicken = db.query(DetectedChicken).filter(DetectedChicken.id == chicken_id).first()
        if chicken is None:
            raise HTTPException(404, "Chicken observation not found")
        AIPredictionService.require_owned_session(db, chicken.scan_session_id, user_id)
        for field, value in measurements.model_dump(exclude_unset=True).items():
            setattr(chicken, field, value)
        try:  # fat and oil may arrive in separate requests; re-check the pair together
            measured_yield_or_none(chicken.measured_oil_weight_g, chicken.measured_fat_weight_g)
        except OilMeasurementError as error:
            db.rollback()
            raise HTTPException(422, str(error))
        db.commit()
        db.refresh(chicken)

        response = AIPredictionService._measurement_response(db, chicken)
        prediction = (
            db.query(AIPrediction)
            .filter(AIPrediction.detected_chicken_id == chicken.id)
            .order_by(AIPrediction.id.desc())
            .first()
        )
        if prediction is not None:
            prediction.market_ready = response["market_ready"]
            db.commit()
            # Keep the session summary in step with the user's correction.
            try:
                ScanSummaryService.recalculate_for_session(db, chicken.scan_session_id)
            except Exception as error:
                print(f"[SUMMARY WARNING] Could not recalculate summary: {error}")

        return response

    @staticmethod
    def require_owned_session(db: Session, session_id: int, user_id: int):
        session = db.query(ScanSession).join(Farm, Farm.id == ScanSession.farm_id).filter(
            ScanSession.id == session_id, Farm.user_id == user_id
        ).first()
        if session is None:
            raise HTTPException(404, "Scan session not found")
        return session

    # A chicken is only shown as "Not Healthy" when a SPECIFIC condition was
    # identified AND the model is reasonably confident. Anything uncertain
    # (UNKNOWN, low confidence, failed classification, bad camera framing)
    # is shown neutrally — never as a confirmed illness. Set at 80 so a
    # single ambiguous visual cue cannot make a clean bird look sick.
    MIN_FLAG_CONFIDENCE = 80.0

    # Label stored/returned when the camera framing (too close / too far /
    # unclear) makes an honest size + health assessment impossible.
    CANNOT_ASSESS = "CANNOT_ASSESS"

    QUOTA_EXHAUSTED_MESSAGE = (
        "Some AI analysis is temporarily unavailable. Free limits may have "
        "been reached, or a provider may be unavailable. Available results "
        "are saved. Try again later; the reset time is not known."
    )

    @staticmethod
    def _is_healthy(disease_name: str, confidence_score) -> bool | None:
        """
        Healthy/not-healthy tri-state: True for healthy, False only when
        there is a specific non-healthy finding at sufficient confidence,
        and None when the photo could not be assessed (UNKNOWN /
        CANNOT_ASSESS). None must never be counted or displayed as healthy.
        """
        if disease_name == "HEALTHY":
            return True
        # Rule-based screening labels carry no confidence: they are decided by the
        # verification layer, so they do not go through the confidence threshold.
        if disease_name in ("FURTHER_EXAMINATION", "URGENT_VET_ASSESSMENT"):
            return False
        if disease_name in ("POSSIBLE_ABNORMALITY", "INSUFFICIENT_EVIDENCE", "UNKNOWN", AIPredictionService.CANNOT_ASSESS):
            return None
        if confidence_score is None:
            return None
        if float(confidence_score) < AIPredictionService.MIN_FLAG_CONFIDENCE:
            return None
        return False

    @staticmethod
    def _display_status(disease_name: str, confidence_score) -> str:
        """
        The API response says "Healthy", "Not Healthy", or one of the
        neutral states. "No clear signs detected" is used when no specific,
        sufficiently confident condition was found — it is not an illness
        label and must not be styled as one.
        """
        if disease_name == AIPredictionService.CANNOT_ASSESS:
            return AIPredictionService.CANNOT_ASSESS
        if disease_name == "UNKNOWN":
            return "No clear signs detected"
        # Legacy stored value -> screening status code -> label (wording lives in utils/user_messages.py).
        screening_labels = {
            legacy: HEALTH_LABELS[status] for legacy, status in {
                "HEALTHY": "NO_VISIBLE_ABNORMALITIES",
                "POSSIBLE_ABNORMALITY": "POSSIBLE_VISIBLE_ABNORMALITIES",
                "FURTHER_EXAMINATION": "FURTHER_EXAMINATION_RECOMMENDED",
                "URGENT_VET_ASSESSMENT": "URGENT_VET_ASSESSMENT",
                "INSUFFICIENT_EVIDENCE": "INSUFFICIENT_VISUAL_EVIDENCE",
            }.items()
        }
        if disease_name in screening_labels:
            return screening_labels[disease_name]
        status = AIPredictionService._is_healthy(disease_name, confidence_score)
        if status is None:
            return "No clear signs detected"
        if status:
            return "Healthy"
        return "Not Healthy"

    @staticmethod
    def _validate_file(file: UploadFile, contents: bytes):
        if not file or not file.filename:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "No image file was provided.")

        if not contents:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Uploaded image file is empty.")

        size_mb = len(contents) / (1024 * 1024)
        if size_mb > MAX_FILE_SIZE_MB:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                f"File too large ({size_mb:.2f} MB). Max allowed is {MAX_FILE_SIZE_MB} MB"
            )

        try:
            check_decodable(contents)
        except ImageDimensionsError:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, ERRORS["image_dimensions"])
        except UnidentifiedImageError:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Unsupported or corrupted image file.")
        except Exception:
            logger.exception("image conversion failed")
            raise HTTPException(status.HTTP_400_BAD_REQUEST, ERRORS["invalid_image"])

    @staticmethod
    def _save_image_to_disk(image_bytes: bytes) -> str:
        return save_compressed_image(image_bytes)

    @staticmethod
    def _classify_diseases_with_fallback(crops: list[bytes], chicken_count: int) -> tuple[list[dict], bool]:
        """
        Tries Gemini's batch disease classification first. If every free
        Gemini model fails (quota/rate-limit exhaustion), falls back to
        OpenRouter's batch classification. If that also fails, returns
        UNKNOWN placeholders so the scan can still complete.

        Returns (classifications, quota_exhausted) — quota_exhausted is
        True only when BOTH providers failed, so the frontend can show
        the "try again later" modal.
        """
        if len(crops) > 4:
            results, unavailable = [], False
            for offset in range(0, len(crops), 4):
                chunk = crops[offset:offset + 4]
                items, failed = AIPredictionService._classify_diseases_with_fallback(chunk, len(chunk))
                results.extend(items)
                unavailable |= failed
            return results, unavailable
        try:
            return classify_diseases_batch_with_gemini(crops), False
        except DiseaseClassificationError as e:
            print(f"[PREDICTION WARNING] Gemini batch classification failed: {e}. Falling back to OpenRouter...")

        try:
            return classify_diseases_batch_openrouter(crops), False
        except OpenRouterVisionError as e:
            print(f"[PREDICTION WARNING] OpenRouter batch classification also failed: {e}")

        return [{
            "disease_name": "UNKNOWN",
            "confidence_score": 0.0,
            "reasoning": "AI classification was temporarily unavailable (rate limit), so this chicken could not be assessed.",
            "framing": "OK",
            "model_used": "n/a",
        } for _ in range(chicken_count)], True

    @staticmethod
    def _get_insights_with_fallback(insight_items: list[dict]) -> tuple[list[dict], bool]:
        """
        Tries Gemini's batch weight/oil/tips insights first. If every
        free Gemini model fails, falls back to OpenRouter's batch
        insights. If that also fails, returns zeroed-out defaults so the
        scan can still complete.

        Returns (insights, quota_exhausted) — quota_exhausted is True
        only when BOTH providers failed.
        """
        if len(insight_items) > 4:
            results, unavailable = [], False
            for offset in range(0, len(insight_items), 4):
                items, failed = AIPredictionService._get_insights_with_fallback(insight_items[offset:offset + 4])
                results.extend(items)
                unavailable |= failed
            return results, unavailable
        try:
            return get_disease_insights_batch(insight_items), False
        except GeminiInsightsError as e:
            print(f"[PREDICTION WARNING] Gemini batch insights failed: {e}. Falling back to OpenRouter...")

        try:
            return get_disease_insights_batch_openrouter(insight_items), False
        except OpenRouterVisionError as e:
            print(f"[PREDICTION WARNING] OpenRouter batch insights also failed: {e}")

        return [{
            "tips": "No condition observation was generated for this photo.",
            "estimated_weight": 0.0,
            "weight_confidence": 0.0,
            "estimated_oil_ml": 0.0,
            "market_ready": False
        } for _ in insight_items], True

    @staticmethod
    def _finalize_single_chicken(
        db: Session,
        detected_chicken: DetectedChicken,
        crop_bytes: bytes,
        classification: dict,
        insights: dict,
        angle: str,
        start_time: float,
    ) -> dict:
        disease_name = classification["disease_name"]
        confidence_score = classification["confidence_score"]
        screening = classification.get("screening")
        reasoning = classification.get("reasoning", "")
        model_used = classification.get("model_used", "unknown")
        unavailable = model_used == "n/a"
        cannot_assess = disease_name == AIPredictionService.CANNOT_ASSESS or unavailable

        image_url = AIPredictionService._save_image_to_disk(crop_bytes)
        chicken_image = ChickenImage(
            detected_chicken_id=detected_chicken.id,
            image_type=angle,
            image_url=image_url
        )
        db.add(chicken_image)
        db.flush()          # id needed below; committed once for the whole scan by predict()

        if cannot_assess:
            # Bad framing or unavailable provider — never fabricate weight
            # or a health conclusion. The card asks for a retake or retry.
            insights_final = {
                "tips": reasoning or CANNOT_ASSESS_USER_MESSAGE,
                "estimated_weight": 0.0,
                "weight_confidence": 0.0,
                "estimated_oil_ml": 0.0,
            }
        else:
            insights_final = dict(insights or {
                "tips": "No condition observation was generated for this photo.",
                "estimated_weight": 0.0,
                "weight_confidence": 0.0,
                "estimated_oil_ml": 0.0,
            })
            if screening is not None:
                # Deterministic report text; no extra provider request.
                insights_final["tips"] = summarize_screening(screening)

        healthy = AIPredictionService._is_healthy(disease_name, confidence_score)
        severity = "UNKNOWN" if cannot_assess else ("MEDIUM" if healthy is False else "NONE")

        estimated_weight = insights_final.get("estimated_weight") or None
        estimated_oil = None  # oil is computed by services.oil_estimator, never taken from a model
        measured_weight = detected_chicken.measured_weight_kg
        measured_oil = detected_chicken.measured_oil_ml
        weight_info = AIPredictionService._effective_values(
            detected_chicken, type("P", (), {"estimated_weight": estimated_weight, "estimated_oil_ml": estimated_oil})(),
            screening=screening,
        )
        effective_weight = weight_info["effective_weight"]
        weight_error = None
        if weight_info["weight_method"] == "calibrated_regression":
            from scan_cv.weight_model import load_model as _load_weight_model
            weight_error = (((_load_weight_model() or {}).get("metrics") or {}).get("grouped_cv") or {}).get("mae_kg")
        elif weight_info["weight_method"] in ("user_measured", "scale_reading"):
            weight_error = 0.0
        oil_est = estimate_oil(effective_weight, weight_error, weight_source=weight_info["weight_method"])
        from services import fat_oil_engine
        fat_record = fat_oil_engine.record_of(oil_est, internal=True)
        public_oil = {k: v for k, v in oil_est.items() if k not in ("individual_yield_estimate_pct", "diagnostic")}
        estimated_oil = oil_est["estimated_oil_ml"]
        effective_oil = (
            float(measured_oil) if measured_oil is not None
            else (float(estimated_oil) if estimated_oil is not None else None)
        )
        readiness = AIPredictionService._readiness(
            effective_weight, healthy, screening["status"] if screening else None, weight_info["weight_method"])

        processing_time_ms = int((time.time() - start_time) * 1000)

        # The raw disease label is still stored for the record. No treatment
        # or medicine advice is generated or returned — this app only
        # reports visible condition, count, weight and oil estimates.
        ai_prediction = AIPrediction(
            detected_chicken_id=detected_chicken.id,
            disease=disease_name,
            disease_confidence=confidence_score,
            estimated_weight=estimated_weight,
            estimated_oil_ml=estimated_oil,
            estimated_oil_g=oil_est["estimated_oil_g"],
            oil_method=oil_est["method"] if oil_est["method"] != "unavailable" else None,
            estimated_fat_g=oil_est.get("estimated_fat_g"),
            fat_oil_estimate=json.dumps(fat_record) if fat_record else None,
            screening_status=screening["status"] if screening else None,
            health_screening=json.dumps(screening) if screening else None,
            knowledge_version=screening["knowledge_version"] if screening else None,
            weight_confidence=insights_final.get("weight_confidence") if estimated_weight else None,
            market_ready=readiness["market_ready"],
            care_tips=insights_final.get("tips"),
            breed=None,
            recommendation=None,
            prevention_tips=None,
            severity=severity,
            model_name="phke_health_screening" if screening else "gemini_disease_classifier",
            model_version=model_used,
            processing_time_ms=processing_time_ms
        )

        db.add(ai_prediction)
        db.flush()
        db.refresh(ai_prediction)   # loads server-side defaults (created_at) inside the transaction

        return {
            "detected_chicken_id": detected_chicken.id,
            "measured_weight_kg": float(measured_weight) if measured_weight is not None else None,
            "measured_height_cm": float(detected_chicken.measured_height_cm) if detected_chicken.measured_height_cm is not None else None,
            "measured_oil_ml": float(measured_oil) if measured_oil is not None else None,
            "assessment_status": AIPredictionService.assessment_status(disease_name, model_used),
            "tracking_id": detected_chicken.tracking_id,
            "chicken_image_id": chicken_image.id,
            "image_url": image_url,
            "ai_prediction_id": ai_prediction.id,
            "disease": AIPredictionService._display_status(disease_name, confidence_score),
            "confidence": confidence_score,
            "healthy": healthy,
            "assessable": not cannot_assess,
            "cannot_assess_reason": (reasoning or CANNOT_ASSESS_USER_MESSAGE) if cannot_assess else None,
            "reasoning": reasoning,
            "angle": angle,
            "estimated_weight": float(estimated_weight) if estimated_weight is not None else None,
            "weight_confidence": float(ai_prediction.weight_confidence) if ai_prediction.weight_confidence is not None else None,
            "estimated_oil_ml": float(estimated_oil) if estimated_oil is not None else None,
            "effective_weight": effective_weight,
            "effective_oil_ml": effective_oil,
            "screening_status": screening["status"] if screening else None,
            "screening_label": screening["status_label"] if screening else None,
            "health_screening": screening,
            "oil": public_oil,
            "estimated_fat_g": oil_est.get("estimated_fat_g"),
            "fat_oil": fat_oil_engine.public_record(fat_record),
            "estimated_oil_g": oil_est["estimated_oil_g"],
            "oil_method": oil_est["method"],
            "predicted_weight_kg": weight_info["predicted_weight_kg"],
            "ai_visual_weight_kg": weight_info["ai_visual_weight_kg"],
            "weight_prediction_error": weight_info["weight_prediction_error"],
            "weight_source": weight_info["weight_source"],
            "weight_method": weight_info["weight_method"],
            "weight_provenance": weight_info["weight_provenance"],
            "weight_basis": weight_info["weight_basis"],
            "weight_verified": weight_info["weight_verified"],
            "scale_evidence": weight_info["scale_evidence"],
            "weight_caveat": AIPredictionService._weight_caveat(screening),
            "weight_status": weight_status(
                detected_chicken, effective_weight,
                note=(screening or {}).get("visual_weight_note"),
                hints=__import__("services.weight_evidence", fromlist=["hints"]).hints(screening)),
            "oil_status": oil_status(effective_weight, oil_est),
            "assessment_trace": __import__("services.assessment_trace", fromlist=["build"]).build(
                detected_chicken, effective_weight,
                weight_status(detected_chicken, effective_weight, note=(screening or {}).get("visual_weight_note")),
                oil_status(effective_weight, oil_est), oil_est, screening, classification.get("eligibility")),
            "weight_experimental": weight_info["weight_experimental"],
            "visibility": AIPredictionService._mask_json(detected_chicken).get("visibility"),
            "detection_basis": AIPredictionService._mask_json(detected_chicken).get("detection_basis"),
            "weight_trace": AIPredictionService._weight_trace(
                detected_chicken, estimated_weight, effective_weight, fat_oil_engine.public_record(fat_record), weight_info,
                (screening or {}).get("visual_weight_note")),
            **AIPredictionService._validation_fields(detected_chicken),
            "oil_source": "user" if measured_oil is not None else ("ai" if estimated_oil is not None else None),
            "market_target_kg": readiness["market_target_kg"],
            "market_ready": readiness["market_ready"],
            "market_ready_label": readiness["market_ready_label"],
            "market_ready_note": readiness["market_ready_note"],
                "market_status": readiness.get("market_status"),
            "care_tips": ai_prediction.care_tips,
            "breed": ai_prediction.breed,
            "recommendation": ai_prediction.recommendation,
            "prevention_tips": ai_prediction.prevention_tips,
            "severity": ai_prediction.severity,
            "model_name": ai_prediction.model_name,
            "model_version": ai_prediction.model_version,
            "processing_time_ms": processing_time_ms,
            "created_at": ai_prediction.created_at,
        }

    @staticmethod
    def _reject_incomplete(db, session, scan_session_id, verdict, obs_meta):
        """Close a scan that failed the final gate WITHOUT making it a successful scan: no completion notification, no summary (so
        it is not in history or farm statistics), no research collection. The saved per-chicken rows remain as diagnostics.
        IMAGE failures end the session as FAILED (take another photo); SYSTEM failures leave it open so the SAME photo can be
        analysed again (predict replaces this session's earlier rows on a retry)."""
        logger.warning("scan=%s rejected code=%s category=%s chickens=%s requests=%s providers=%s", scan_session_id,
                       verdict["code"], verdict["category"],
                       [(f["tracking_id"], f["state"], f["missing"]) for f in verdict["failures"]],
                       obs_meta.get("requests"), obs_meta.get("providers"))
        try:
            db.query(ScanSummary).filter(ScanSummary.scan_session_id == scan_session_id).delete(synchronize_session=False)
            if session is not None and verdict["category"] == assessment_gate.IMAGE:
                session.status = ScanStatus.FAILED
                session.finished_at = func.now()
            db.commit()
        except Exception:  # noqa: BLE001 - the rejection itself must still be reported
            db.rollback()
        raise assessment_gate.AssessmentRejected(verdict["code"], verdict["failures"])

    @staticmethod
    def predict(db: Session, scan_session_id: int, image_type: str, file: UploadFile = None,
                reported_symptoms: list[str] | None = None):
        start_time = time.time()
        timings: dict[str, int] = {}

        def lap(name, since):
            timings[name] = int((time.perf_counter() - since) * 1000)
            return time.perf_counter()

        photos = (
            db.query(ScanPhoto)
            .filter(ScanPhoto.scan_session_id == scan_session_id)
            .all()
        )

        detected_chickens = (
            db.query(DetectedChicken)
            .filter(
                DetectedChicken.scan_session_id == scan_session_id,
                DetectedChicken.bounding_box_x.isnot(None),
                DetectedChicken.bounding_box_y.isnot(None),
                DetectedChicken.bounding_box_width.isnot(None),
                DetectedChicken.bounding_box_height.isnot(None),
                # NULL = legacy/unvalidated record; otherwise only READY birds.
                # Health screening only needs the chicken to be visible and framed;
                # weight eligibility is decided separately (READY + calibration).
                or_(DetectedChicken.validation_status.is_(None),
                    DetectedChicken.validation_status.in_(AIPredictionService.HEALTH_ELIGIBLE)),
            )
            .order_by(DetectedChicken.tracking_id)
            .all()
        )
        skipped = AIPredictionService._skipped_chickens(db, scan_session_id)

        if not detected_chickens:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                "No valid detected chickens found for this scan session. Run detection first."
            )

        # A repeated submission with complete, assessable saved results should
        # return them instead of charging the provider or duplicating rows.
        existing = AIPredictionService.get_predictions_for_session(db, scan_session_id)
        if existing and len(existing) == len(detected_chickens) and all(
            chicken["assessable"] for chicken in existing
        ) and assessment_gate.evaluate(existing)["complete"]:
            return {"chickens": existing, "total_chickens": len(existing),
                    "skipped_chickens": skipped,
                    **AIPredictionService._aggregate(existing, skipped),
                    "total_oil_ml": round(sum(c["effective_oil_ml"] or 0 for c in existing), 2),
                    "market_ready_count": sum(bool(c["market_ready"]) for c in existing)}

        if existing:
            # Retry after a partial/quota failure: replace this session's prior
            # predictions, crops and summary so a retry cannot duplicate rows
            # or leave stale counts in history.
            chicken_ids = [chicken.id for chicken in detected_chickens]
            db.query(AIPrediction).filter(
                AIPrediction.detected_chicken_id.in_(chicken_ids)
            ).delete(synchronize_session=False)
            db.query(ChickenImage).filter(
                ChickenImage.detected_chicken_id.in_(chicken_ids)
            ).delete(synchronize_session=False)
            db.query(ScanSummary).filter(
                ScanSummary.scan_session_id == scan_session_id
            ).delete(synchronize_session=False)
            db.commit()

        mark = time.perf_counter()
        if photos:
            # Multi-angle / saved-photo path: every detection is linked to
            # the ScanPhoto it came from, so each chicken is cropped from
            # the correct image. The frontend does NOT need to re-upload.
            photo_by_id = {photo.id: photo for photo in photos}
            decoded = {}   # one file read + one decode per source photo, however many chickens it holds
            raw_photos = {}
            crops = []
            angles = []
            for chicken in detected_chickens:
                photo = photo_by_id.get(chicken.scan_photo_id)
                if photo is None:
                    raise HTTPException(
                        status.HTTP_400_BAD_REQUEST,
                        "Scan photo is missing for a detected chicken. Please run detection again."
                    )
                photo_path = os.path.join(UPLOAD_DIR, os.path.basename(photo.image_url))
                if not os.path.exists(photo_path):
                    # Render free-tier restarts can wipe the uploads disk —
                    # without the source photo we cannot crop honestly.
                    raise HTTPException(
                        status.HTTP_400_BAD_REQUEST,
                        "Saved scan photos are no longer available on the server. Please run the scan again."
                    )
                if photo.id not in decoded:
                    with open(photo_path, "rb") as f:
                        raw_photos[photo.id] = f.read()
                        decoded[photo.id] = decode_photo(raw_photos[photo.id])
                crops.append(
                    crop_chicken_image(
                        decoded[photo.id],
                        chicken.bounding_box_x, chicken.bounding_box_y,
                        chicken.bounding_box_width, chicken.bounding_box_height,
                    )
                )
                angles.append(photo.angle)
        else:
            # Legacy single-photo path: crop from the uploaded file
            # (sessions detected before ScanPhoto existed).
            if not file:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    "No image file was provided and this scan session has no saved photos."
                )

            contents = file.file.read()
            AIPredictionService._validate_file(file, contents)
            raw_photos = {None: contents}

            crops = [
                crop_chicken_image(
                    contents,
                    c.bounding_box_x, c.bounding_box_y,
                    c.bounding_box_width, c.bounding_box_height,
                )
                for c in detected_chickens
            ]
            angles = [image_type] * len(detected_chickens)

        # ONE vision request (per chunk of 4 crops) extracts structured per-region
        # observations. Matching, verification, weight and oil are deterministic local
        # code; the model supplies no diagnosis, probability, weight or oil value.
        mark = lap("crop_ms", mark)
        extras = AIPredictionService._second_views(detected_chickens, photos if photos else [], crops)
        notes = AIPredictionService._feature_notes(detected_chickens) + [e["note"] for e in extras]
        all_crops = crops + [e["crop"] for e in extras]
        # One request, all images: a second view of the same chicken is just another image in it.
        everything, obs_meta = (observe_chickens(all_crops, notes) if any(notes) else observe_chickens(all_crops))
        observations = AIPredictionService._merge_views(everything[:len(crops)], everything[len(crops):], extras)
        mark = lap("observation_ms", mark)
        from services import individual_assessment
        # Wider-framed crop of one chicken (shared by the health and the visual-weight recovery passes).
        def _wide_crop(i):
            chicken = detected_chickens[i]
            source = decoded[chicken.scan_photo_id] if photos else contents
            return crop_chicken_image(source, chicken.bounding_box_x, chicken.bounding_box_y, chicken.bounding_box_width,
                                      chicken.bounding_box_height, padding=RECOVERY_PADDING_RATIO)
        obs_meta = {**obs_meta, "retry": individual_assessment.retry_missing_observations(
            observe_chickens, crops, notes[:len(crops)], observations, detected_chickens,
            want_weight=os.getenv("SCAN_ALLOW_LEGACY_VISUAL_WEIGHT", "true").lower() not in ("0", "false", "no", "off"))}
        reported = AIPredictionService._clean_reported(reported_symptoms)
        screenings = [screen_chicken(observation, reported) for observation in observations]
        # A chicken the first look could not settle gets ONE bounded, batched, wider-framed second look (see
        # individual_assessment.recover_unresolved_health). Switch off with SCAN_HEALTH_RECOVERY=false.
        if os.getenv("SCAN_HEALTH_RECOVERY", "true").lower() not in ("0", "false", "no", "off"):
            obs_meta = {**obs_meta, "health_recovery": individual_assessment.recover_unresolved_health(
                observe_chickens, _wide_crop, observations, screenings,
                lambda o: screen_chicken(o, reported, second_look=True))}
        mark = lap("knowledge_screening_ms", mark)

        # Conditional review: only flagged/uncertain chickens reach Groq, and only disputed or
        # market-relevant ones reach the verifier. Straightforward scans make zero extra requests.
        # Provider failure never changes a screening: it stays as the local rules computed it.
        review_items = [
            ReviewItem(
                index=i, raw=(obs.model_dump(mode="json") if hasattr(obs, "model_dump") else obs),
                screening=screening, crop=crop,
                weight_kg=AIPredictionService._effective_values(
                    chicken, type("P", (), {"estimated_weight": None, "estimated_oil_ml": None})()
                )["effective_weight"],
                reported=reported,
            )
            for i, (obs, screening, crop, chicken) in enumerate(zip(observations, screenings, crops, detected_chickens))
        ]
        try:
            screenings, review_usage = review_screenings(review_items, scan_id=scan_session_id)
        except Exception as exc:  # noqa: BLE001 - the review layer must never break a scan
            print(f"[AI REVIEW WARNING] review skipped: {type(exc).__name__}")
            review_usage = {"requests": 0, "by_task": {}, "error": type(exc).__name__}
        mark = lap("review_ms", mark)
        obs_meta = {**obs_meta, "review": review_usage}
        # A sign that review or the consistency check set aside leaves the chicken unresolved (never Healthy by say-so). Those
        # chickens, and only those, get the SAME single wider-framed second look recovery gives everyone else. A scan without a
        # disputed sign makes no extra request here, and nobody is looked at twice (first-look unresolved chickens were done above).
        if os.getenv("SCAN_HEALTH_RECOVERY", "true").lower() not in ("0", "false", "no", "off"):
            from services.health_consistency import NOT_HEALTHY_STATUSES, UNRESOLVED
            after_review = {i for i, s in enumerate(screenings)
                            if s.get("status") in UNRESOLVED and not s.get("provider_unavailable")
                            and ((s.get("review") or {}).get("initial_status") in NOT_HEALTHY_STATUSES
                                 or (s.get("consistency") or {}).get("consistent") is False)}
            if after_review:
                before = {i: screenings[i] for i in after_review}
                again = individual_assessment.recover_unresolved_health(
                    observe_chickens, _wide_crop, observations, screenings,
                    lambda o: screen_chicken(o, reported, second_look=True), only=after_review)
                for i in again["resolved_indices"]:
                    kept = before[i]
                    screenings[i]["review"] = {**(kept.get("review") or {}), "second_look_after_review": True,
                                               "final_status": screenings[i]["status"]}
                    screenings[i]["provenance"] = {**screenings[i].get("provenance", {}), "recovery": True,
                                                   "review": (kept.get("provenance") or {}).get("review", [])}
                obs_meta = {**obs_meta, "health_recovery_after_review": again}
        AIPredictionService._attach_scan_method(screenings, detected_chickens, notes[:len(crops)])
        scale_usage = AIPredictionService._attach_scale_readings(screenings, detected_chickens, raw_photos)
        obs_meta = {**obs_meta, "scale": scale_usage}
        mark = lap("scale_ms", mark)
        from services.weight_evidence import assess, run_dual_vision
        obs_meta = {**obs_meta, "dual_vision": run_dual_vision(screenings, observations, crops, scan_session_id)}
        mark = lap("dual_vision_ms", mark)
        from services.weight_selection import mark_scale_applied
        for screening in screenings:
            mark_scale_applied(screening)      # after every read/verification step: a reading that passed IS the weight
        # Scale first, then the visual estimate: a chicken with no weight evidence after the scale attempt gets ONE bounded,
        # batched, wider-framed visual-weight look (single scans included). Never asked twice for the same chicken.
        if os.getenv("SCAN_ALLOW_LEGACY_VISUAL_WEIGHT", "true").lower() not in ("0", "false", "no", "off"):
            skip = set((obs_meta.get("retry") or {}).get("requested_indices") or [])
            obs_meta = {**obs_meta, "weight_recovery": individual_assessment.recover_missing_visual_weight(
                observe_chickens, _wide_crop, observations, screenings, detected_chickens, skip=skip)}

        # AI visual weight: an unvalidated estimate used ONLY when there is no calibrated regression value and no weight
        # from the user. It is labelled as such everywhere. SCAN_ALLOW_LEGACY_VISUAL_WEIGHT=false turns it off. It reuses the
        # guess from the SAME observation request (no extra vision call). Each chicken is assessed independently.
        visual_enabled = os.getenv("SCAN_ALLOW_LEGACY_VISUAL_WEIGHT", "true").lower() not in ("0", "false", "no", "off")
        assessments = [
            individual_assessment.assess_verified_chicken(individual_assessment.ChickenContext(
                chicken=ch, crop=crop, angle=angle, observation=obs, screening=screening, visual_weight_enabled=visual_enabled))
            for ch, crop, angle, obs, screening in zip(detected_chickens, crops, angles, observations, screenings)]
        classifications = [a.classification for a in assessments]
        for c, a in zip(classifications, assessments):
            c["eligibility"] = a.eligibility
        insights_list = [a.insights for a in assessments]
        insights_exhausted = False


        quota_exhausted = obs_meta["failed"] or insights_exhausted

        session = db.query(ScanSession).filter(ScanSession.id == scan_session_id).first()

        # Everything past this point is DB writes — no additional vision
        # quota is used no matter how many chickens.
        chickens_result = []
        # One result per detected chicken, in the same order. A provider answer that does not line up must never be
        # zipped (zip truncates silently and would attach Chicken 2's findings to Chicken 3).
        if not (len(detected_chickens) == len(crops) == len(classifications) == len(insights_list) == len(angles)):
            logger.error("scan=%s result/chicken count mismatch chickens=%d crops=%d classifications=%d insights=%d",
                         scan_session_id, len(detected_chickens), len(crops), len(classifications), len(insights_list))
            raise HTTPException(status.HTTP_502_BAD_GATEWAY, ERRORS["analysis_failed"])
        # Each chicken is persisted in its own savepoint: one failure is reported for THAT chicken only and every
        # other finished assessment is kept. If NOTHING could be finished the scan fails as before (nothing half-saved).
        try:
            chickens_result, failures = individual_assessment.finalize_isolated(
                db, lambda *a: AIPredictionService._finalize_single_chicken(db, *a, start_time),
                [(chicken, (chicken, crop_bytes, classification, insights, angle))
                 for chicken, crop_bytes, classification, insights, angle in zip(
                     detected_chickens, crops, classifications, insights_list, angles)])
            if failures and not chickens_result:
                raise RuntimeError("no chicken could be assessed")
            skipped = skipped + failures
            from services import assessment_completeness
            # Validate completeness and automatically recover omitted local fat/oil BEFORE the scan is finalised.
            recovery = assessment_completeness.recover_results(db, chickens_result)
            obs_meta = {**obs_meta, "completeness_recovery": recovery}
            db.commit()      # the per-chicken rows stay as diagnostics either way; "successful" is decided below
        except Exception:
            db.rollback()
            raise
        # Final completeness gate: a scan whose verified chickens are not all fully assessed is NOT a successful scan.
        verdict = assessment_gate.evaluate(chickens_result, skipped, provider_failed=bool(quota_exhausted))
        if not verdict["complete"]:
            AIPredictionService._reject_incomplete(db, session, scan_session_id, verdict, obs_meta)
        mark = lap("persist_ms", mark)
        total_weight = round(sum(c["effective_weight"] or 0 for c in chickens_result), 2)
        aggregate = AIPredictionService._aggregate(chickens_result, skipped)
        try:   # diagnostic context only (never alters a weight); optional, must never break a scan
            from services import perspective_evidence
            aggregate["perspective"] = perspective_evidence.analyse(detected_chickens)
            flagged = {i for p in aggregate["perspective"]["ambiguous_pairs"]
                       for i in (p["nearer_chicken_id"], p["farther_chicken_id"])}
            for c in chickens_result:      # a plain-language note on the chickens involved; their weights are untouched
                if c.get("detected_chicken_id") in flagged:
                    c["perspective_note"] = aggregate["perspective"]["notes"][0]
        except Exception as exc:  # noqa: BLE001
            logger.warning("perspective evidence skipped: %s", type(exc).__name__)
        total_oil_ml = round(sum(c["effective_oil_ml"] or 0 for c in chickens_result), 2)
        market_ready_count = sum(1 for c in chickens_result if c["market_ready"])

        AIPredictionService._record_analyzed(db, photos, detected_chickens, chickens_result)

        if session:
            session.status = ScanStatus.FAILED if quota_exhausted else ScanStatus.COMPLETED
            session.finished_at = func.now()
            db.commit()

            farm = db.query(Farm).filter(Farm.id == session.farm_id).first()
            if farm:
                try:   # automatic research collection: eligible scale-labelled chickens become PENDING samples
                    from services import research_collection
                    research_collection.sync(db, farm.user_id)
                except Exception:  # noqa: BLE001 - dataset growth must never affect a scan
                    db.rollback()
                diseased = [c for c in chickens_result if c["healthy"] is False]

                NotificationService.create(
                    db,
                    CreateNotificationSchema(
                        user_id=farm.user_id,
                        title="Scan completed",
                        message=f"{farm.farm_name}: {len(chickens_result)} chickens analyzed, {len(diseased)} flagged.",
                    ),
                )

                if diseased:
                    NotificationService.create(
                        db,
                        CreateNotificationSchema(
                            user_id=farm.user_id,
                            title="Disease alert",
                            message=f"{farm.farm_name}: {len(diseased)} chicken(s) flagged as not healthy.",
                        ),
                    )

        try:
            ScanSummaryService.generate_for_session(db, scan_session_id)
        except HTTPException as e:
            print(f"[SUMMARY WARNING] Could not generate scan summary: {e.detail}")
        except Exception as e:
            # Predictions are already persisted — a summary/db hiccup must
            # never turn a successful scan into a 500 for the user.
            print(f"[SUMMARY WARNING] Could not generate scan summary: {e}")

        lap("finalize_ms", mark)
        timings["total_ms"] = int((time.time() - start_time) * 1000)
        obs_meta = {**obs_meta, "timings_ms": timings}
        logger.info("scan=%s chickens=%d requests=%s providers=%s review_requests=%s timings_ms=%s",
                    scan_session_id, len(chickens_result), obs_meta.get("requests"),
                    obs_meta.get("providers"), (obs_meta.get("review") or {}).get("requests"), timings)
        return {
            "scan_session_id": scan_session_id,
            "chickens": chickens_result,
            "quota_exhausted": quota_exhausted,
            "quota_message": AIPredictionService.QUOTA_EXHAUSTED_MESSAGE if quota_exhausted else None,
            "token_usage": obs_meta,
            "total_chickens": len(chickens_result),
            "skipped_chickens": skipped,
            **aggregate,
            "total_weight": total_weight,
            "total_oil_ml": total_oil_ml,
            "market_ready_count": market_ready_count,
        }

    @staticmethod
    def get_predictions_for_session(db: Session, scan_session_id: int) -> list[dict]:
        """
        Fetches every chicken detected in this scan session along with its
        latest AI prediction (disease, confidence, breed, recommendation,
        prevention tips, severity, care tips) and its saved crop image —
        joined from DetectedChicken -> AIPrediction -> ChickenImage.
        """
        rows = (
            db.query(DetectedChicken, AIPrediction, ChickenImage)
            .join(AIPrediction, AIPrediction.detected_chicken_id == DetectedChicken.id)
            .outerjoin(ChickenImage, ChickenImage.detected_chicken_id == DetectedChicken.id)
            .filter(DetectedChicken.scan_session_id == scan_session_id)
            .order_by(DetectedChicken.tracking_id)
            .all()
        )

        results = []
        for chicken, prediction, image in rows:
            confidence = float(prediction.disease_confidence) if prediction.disease_confidence is not None else None
            effective = AIPredictionService._effective_values(chicken, prediction)
            healthy = AIPredictionService._is_healthy(prediction.disease, confidence)
            readiness = AIPredictionService._readiness(
                effective["effective_weight"], healthy, prediction.screening_status, effective["weight_method"])
            results.append({
                "detected_chicken_id": chicken.id,
                "measured_weight_kg": float(chicken.measured_weight_kg) if chicken.measured_weight_kg is not None else None,
                "measured_height_cm": float(chicken.measured_height_cm) if chicken.measured_height_cm is not None else None,
                "measured_oil_ml": float(chicken.measured_oil_ml) if chicken.measured_oil_ml is not None else None,
                "assessment_status": AIPredictionService.assessment_status(prediction.disease, prediction.model_version),
                "tracking_id": chicken.tracking_id,
                "chicken_image_id": image.id if image else None,
                "image_url": image.image_url if image else None,
                "ai_prediction_id": prediction.id,
                "disease": AIPredictionService._display_status(prediction.disease, confidence),
                "confidence": confidence,
                "healthy": healthy,
                "reasoning": None,
                "angle": image.image_type if image else None,
                "assessable": AIPredictionService.assessment_status(prediction.disease, prediction.model_version) == "ASSESSED",
                "cannot_assess_reason": prediction.care_tips if prediction.disease in ("UNKNOWN", "CANNOT_ASSESS") else None,
                "weight_confidence": float(prediction.weight_confidence) if prediction.weight_confidence is not None else None,
                "estimated_weight": float(prediction.estimated_weight) if prediction.estimated_weight is not None else None,
                "estimated_oil_ml": float(prediction.estimated_oil_ml) if prediction.estimated_oil_ml is not None else None,
                **effective,
                **AIPredictionService._screening_fields(prediction),
                **AIPredictionService._validation_fields(chicken),
                "market_target_kg": readiness["market_target_kg"],
                "market_ready": readiness["market_ready"],
                "market_ready_label": readiness["market_ready_label"],
                "market_ready_note": readiness["market_ready_note"],
                "market_status": readiness.get("market_status"),
                "care_tips": prediction.care_tips,
                "breed": prediction.breed,
                "recommendation": prediction.recommendation,
                "prevention_tips": prediction.prevention_tips,
                "severity": prediction.severity,
                "model_name": prediction.model_name,
                "model_version": prediction.model_version,
                "processing_time_ms": prediction.processing_time_ms,
                "created_at": prediction.created_at,
            })

        return results
