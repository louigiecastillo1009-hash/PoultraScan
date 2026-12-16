"""
Business logic for chicken detection. Talks to the Gemini counting util
for inference, persists DetectedChicken records, and shapes the final
result. Controllers should never touch Gemini or the DB directly — only
this service does.

Multi-angle support: each detection run is tied to a ScanPhoto (the
saved source photo + its angle: FRONT / BACK / LEFT / RIGHT). Re-running
detection for the SAME angle replaces that angle's photo and detections;
other angles are untouched — so one scan session can hold several angles
analyzed independently.
"""

import json
from sqlalchemy.orm import Session
from sqlalchemy import func

from utils.gemini_image_counter import count_chickens_with_gemini, GeminiCountingError
from utils.image_storage import save_compressed_image
from models.detected_chicken import DetectedChicken
from models.chicken_image import ChickenImage
from models.ai_prediction import AIPrediction
from models.scan_photo import ScanPhoto
from services.scan_validation_service import (prepare_image, normalise_mode, rejection_message, _vision_check,
                                              _object_check, secondary_localizer,
                                              secondary_skip_reason)
from scan_cv.config import load_params
from scan_cv.detector import DetectorUnavailable
from scan_cv.pipeline import analyze
from utils.gemini_image_counter import ImageQualityError
from fastapi import HTTPException, status as http_status
from utils.user_messages import SCAN_MESSAGES


def mask_summary(seg):
    """What the client may see of a mask: quality and size, never the contour or pixels."""
    if not seg:
        return None
    keys = ("reliable", "reason", "sam_score", "mask_area_fraction", "oriented_length_px", "oriented_width_px",
            "length_to_width", "touches_edge")  # no contour, pixels or colour signature
    return {k: seg[k] for k in keys if k in seg}


class DetectionService:

    @staticmethod
    def _validate(image_bytes: bytes, mode: str):
        """Run the deterministic CV pipeline. Returns (prepared_bytes, result).

        Raises ImageQualityError (400) for user-fixable rejections and HTTP 503
        when the detector is down; validation is never silently bypassed.
        """
        mode = normalise_mode(mode)
        prepared = prepare_image(image_bytes)
        try:
            localizer, secondary_mode = secondary_localizer()
            result = analyze(prepared, mode, verifier=_vision_check, object_verifier=_object_check,
                             secondary_localizer=localizer, secondary_mode=secondary_mode,
                             secondary_skip_reason=None if localizer else secondary_skip_reason())
        except DetectorUnavailable:
            raise HTTPException(
                http_status.HTTP_503_SERVICE_UNAVAILABLE,
                "Chicken validation is temporarily unavailable. Please try again shortly.",
            )
        # Multiple mode with no YOLO detections falls back to the legacy
        # counter (unvalidated) rather than regressing existing behaviour.
        if result.get("legacy_fallback"):
            return prepared, result
        reason = rejection_message(result)
        if reason:
            raise ImageQualityError(reason)
        DetectionService._require_verified(result)
        return prepared, result

    @staticmethod
    def _require_verified(result: dict) -> None:
        """Last line of defence before anything is saved: when object validation was active, every detection that
        would become a chicken record must be a VERIFIED_CHICKEN. Rejected or unresolved objects never get this far
        (the pipeline removes or blocks them); this makes that a hard guarantee instead of a convention."""
        if not (result.get("object_validation") or {}).get("active"):
            return
        detections = result.get("detections") or []
        if any((d.get("verification") or {}).get("state") != "VERIFIED_CHICKEN" for d in detections)                 or result.get("total_detected") != len(detections):
            raise ImageQualityError(SCAN_MESSAGES["UNVERIFIED"])

    @staticmethod
    def _audit(validation: dict | None) -> dict | None:
        """Original / recovered / verified counts and how recovery ran, kept for debugging and authorised research."""
        if not validation or not validation.get("count_audit"):
            return None
        audit = dict(validation["count_audit"])
        audit["analyzed"] = None            # filled when the individual analysis finishes
        return audit

    @staticmethod
    def _attach_top_view(db: Session, scan_session_id: int, image_bytes: bytes, same_chicken: bool | None) -> dict:
        """Enhanced Scan photo 2. The top photo belongs to the chicken found in the SIDE photo, so it does
        not create a chicken of its own: its box, outline and quality are stored on that chicken and the
        photo is saved for the later analysis. Retaking replaces only this photo."""
        side_photo = db.query(ScanPhoto).filter(ScanPhoto.scan_session_id == scan_session_id,
                                                ScanPhoto.angle == "SIDE").first()
        chicken = (db.query(DetectedChicken).filter(DetectedChicken.scan_photo_id == side_photo.id).first()
                   if side_photo else None)
        if chicken is None:
            raise HTTPException(http_status.HTTP_409_CONFLICT, "Take the side photo first.")
        prepared, result = DetectionService._validate(image_bytes, "single")
        detection = (result.get("detections") or [None])[0]
        if detection is None or detection.get("box_source") == "photo":
            raise ImageQualityError(SCAN_MESSAGES["UNCONFIRMED"])
        old = db.query(ScanPhoto).filter(ScanPhoto.scan_session_id == scan_session_id,
                                         ScanPhoto.angle == "TOP").first()
        if old:
            db.delete(old)
            db.flush()
        photo = ScanPhoto(scan_session_id=scan_session_id, angle="TOP",
                          image_url=save_compressed_image(prepared, preserve_pixels=True))
        db.add(photo)
        db.flush()
        box = detection["bounding_box"]
        calibration = result.get("calibration") or {}
        features = json.loads(chicken.mask_features) if chicken.mask_features else {}
        features["top_view"] = {
            "scan_photo_id": photo.id, "segmentation": detection.get("segmentation"),
            "box_center": {"x": round(box["x"] + box["width"] / 2, 2), "y": round(box["y"] + box["height"] / 2, 2),
                           "width": box["width"], "height": box["height"]},
            "scale_px_per_cm": calibration.get("px_per_cm") if calibration.get("available") else None,
            "user_confirmed": same_chicken,
            "geometry": (detection.get("features") or {}).get("geometry"),
            "depth": (detection.get("features") or {}).get("depth"),
        }
        chicken.mask_features = json.dumps(features, separators=(",", ":"))
        db.commit()
        return {
            "success": True, "total_chickens": 1, "confidence_note": "Top photo added to the same chicken",
            "angle": "TOP", "scan_photo_id": photo.id,
            "image_width": result.get("image_width"), "image_height": result.get("image_height"),
            "box_format": "center_xywh_pixels",
            "detections": [{
                "tracking_id": chicken.tracking_id, "confidence": detection.get("confidence"), "angle": "TOP",
                "validation_status": detection["validation_status"], "valid": detection["valid"],
                "message": detection["message"], "weight_eligibility": None,
                "bounding_box": features["top_view"]["box_center"], "box_norm": detection.get("box_norm"),
                "mask": mask_summary(detection.get("segmentation")),
            }],
            "raw_response": None,
            "validation": {"validated": True, "mode": "single", "total_detected": 1,
                           "valid_count": result.get("valid_count"), "calibration": calibration,
                           "quality": result.get("quality")},
        }

    @staticmethod
    def detect_and_count(db: Session, scan_session_id: int, image_bytes: bytes, angle: str = "FRONT",
                         mode: str | None = None, same_chicken: bool | None = None) -> dict:
        """
        Runs Gemini vision inference on the given image to detect and count
        chickens, persists one DetectedChicken row per detection (with real
        bounding box + confidence from Gemini), saves the source photo as a
        ScanPhoto (so /api/ai/predict can crop from the correct photo later),
        and returns a summary dict.

        Clears out any previously stored detections for the SAME angle only
        (and their child ChickenImage/AIPrediction rows plus the old
        ScanPhoto row), so retaking one angle never disturbs the others.

        Raises:
            GeminiCountingError: propagated from the util, handled by the controller.
        """
        if angle == "TOP":
            return DetectionService._attach_top_view(db, scan_session_id, image_bytes, same_chicken)
        validation = None
        if mode is not None:
            image_bytes, validation = DetectionService._validate(image_bytes, mode)
            if validation["total_detected"] == 0:
                validation = None  # legacy fallback below

        if validation is not None:
            gemini_result = {
                "total_chickens": validation["total_detected"],
                "confidence_note": f"{validation['valid_count']} of {validation['total_detected']} ready for analysis",
                # The scan_cv validator reports TOP-LEFT x/y. Everything stored and returned
                # (cropper, overlay, history) uses the CENTRE convention, so convert here, once.
                "detections": [
                    {"x": round(d["bounding_box"]["x"] + d["bounding_box"]["width"] / 2, 2),
                     "y": round(d["bounding_box"]["y"] + d["bounding_box"]["height"] / 2, 2),
                     "width": d["bounding_box"]["width"], "height": d["bounding_box"]["height"],
                     "confidence": d["confidence"]}
                    for d in validation["detections"]
                ],
                "raw_response": None,
            }
        else:
            gemini_result = count_chickens_with_gemini(image_bytes)
            limit = load_params().max_group_size
            if gemini_result["total_chickens"] > limit:       # the batch rule applies to every counting path
                raise ImageQualityError(SCAN_MESSAGES["TOO_MANY"].format(max=limit))

        total_chickens = gemini_result["total_chickens"]
        confidence_note = gemini_result["confidence_note"]

        print(f"[DETECTION DEBUG] Gemini counted: {total_chickens} chickens ({confidence_note}) angle={angle}")

        # Clear previous detections (and their child rows) for THIS ANGLE
        # only, so retaking FRONT doesn't wipe BACK/LEFT/RIGHT and old test
        # scans don't pile up and get reprocessed later.
        old_photo = (
            db.query(ScanPhoto)
            .filter(
                ScanPhoto.scan_session_id == scan_session_id,
                ScanPhoto.angle == angle,
            )
            .first()
        )
        if old_photo:
            old_chickens = db.query(DetectedChicken).filter(
                DetectedChicken.scan_photo_id == old_photo.id
            ).all()
        else:
            # Legacy fallback: sessions scanned before ScanPhoto existed
            # kept detections linked only by scan_session_id.
            old_chickens = db.query(DetectedChicken).filter(
                DetectedChicken.scan_session_id == scan_session_id,
                DetectedChicken.scan_photo_id.is_(None),
            ).all()

        for old in old_chickens:
            db.query(ChickenImage).filter(ChickenImage.detected_chicken_id == old.id).delete()
            db.query(AIPrediction).filter(AIPrediction.detected_chicken_id == old.id).delete()
            db.delete(old)
        if old_photo:
            db.delete(old_photo)
        db.commit()

        # Save the compressed source photo so predict() can crop each
        # chicken from THIS image without the frontend re-uploading it.
        # Keep original dimensions: boxes and the frontend preview use these pixels.
        image_url = save_compressed_image(image_bytes, preserve_pixels=True)
        audit = DetectionService._audit(validation)
        scan_photo = ScanPhoto(
            scan_session_id=scan_session_id,
            angle=angle,
            image_url=image_url,
            detection_audit=json.dumps(audit, separators=(",", ":")) if audit else None,
        )
        db.add(scan_photo)
        db.flush()  # get scan_photo.id before inserting detections

        detections = []

        # Continue the tracking-ID sequence across angles so every chicken
        # in the session keeps a unique ID (FRONT birds 1-3, BACK birds 4-6…).
        max_existing_tracking_id = (
            db.query(func.max(DetectedChicken.tracking_id))
            .filter(DetectedChicken.scan_session_id == scan_session_id)
            .scalar()
        ) or 0

        for offset, detection in enumerate(gemini_result["detections"], start=1):
            detected_chicken = DetectedChicken(
                scan_session_id=scan_session_id,
                scan_photo_id=scan_photo.id,
                tracking_id=max_existing_tracking_id + offset,
                confidence=detection["confidence"],
                bounding_box_x=detection["x"],
                bounding_box_y=detection["y"],
                bounding_box_width=detection["width"],
                bounding_box_height=detection["height"]
            )
            check = validation["detections"][offset - 1] if validation else None
            if check:
                feats, weight = check["features"], check["weight"]
                cal = validation["calibration"]
                has_weight = weight["weight_kg"] is not None
                detected_chicken.validation_status = check["validation_status"]
                detected_chicken.validation_message = check["message"][:255]
                detected_chicken.weight_eligibility = check["weight_eligibility"]
                detected_chicken.scan_mode = validation["mode"]
                detected_chicken.scale_px_per_cm = cal.get("px_per_cm") if cal.get("available") else None
                detected_chicken.body_length_cm = feats["body_length_cm"]
                detected_chicken.body_width_cm = feats["body_width_cm"]
                detected_chicken.calibrated_weight_kg = weight["weight_kg"]
                detected_chicken.weight_method = weight["method"] if has_weight else None
                detected_chicken.weight_model_version = weight["model_version"] if has_weight else None
                vis = check.get("visibility")
                recovery = check.get("recovery")
                if check.get("segmentation") or (vis and vis.get("edges")) or check.get("weak_verified") or recovery:
                    stored = dict(check.get("segmentation") or {})
                    if recovery:
                        # Recovered by secondary-vision localization and then verified as a chicken: provenance is kept for audit
                        # (internal; the farmer-facing result is identical to any other chicken).
                        stored["detection_basis"] = recovery["source"]
                        stored["recovery"] = {k: v for k, v in recovery.items() if v is not None}
                    elif check.get("weak_verified"):
                        # Recovered below the detector threshold and confirmed by the on-device chicken check: auditable, not hidden.
                        stored["detection_basis"] = "weak_detector_verified"
                    if vis and vis.get("edges"):
                        # Edge-contact evidence for the assessment notes and the result card. Box-only; no pixels.
                        stored["visibility"] = {k: vis.get(k) for k in ("level", "edges", "reason", "geometry_eligible", "peer_area_ratio")}
                    # Optional evidence (geometry / relative depth / landmarks) rides along with the mask JSON:
                    # no schema change, and readers that only know the mask keys are unaffected.
                    for extra in ("geometry", "depth", "landmarks"):
                        if (feats or {}).get(extra) is not None:
                            stored[extra] = feats[extra]
                    detected_chicken.mask_features = json.dumps(stored, separators=(",", ":"))
            db.add(detected_chicken)

            detections.append({
                "tracking_id": max_existing_tracking_id + offset,
                "confidence": detection["confidence"],
                "angle": angle,
                "validation_status": check["validation_status"] if check else None,
                "valid": check["valid"] if check else None,
                "message": check["message"] if check else None,
                "weight_eligibility": check["weight_eligibility"] if check else None,
                "bounding_box": {
                    "x": detection["x"],
                    "y": detection["y"],
                    "width": detection["width"],
                    "height": detection["height"]
                },
                # Top-left, 0-1 fractions of the image the boxes were measured on: the overlay
                # needs no knowledge of file resizing or EXIF rotation.
                "box_norm": check.get("box_norm") if check else None,
                "mask": mask_summary(check.get("segmentation")) if check else None,
                "visibility": check.get("visibility") if check else None,
                "weak_verified": bool(check.get("weak_verified")) if check else False,
                "detection_source": check.get("detection_source") if check else None,
            })

        db.commit()

        return {
            "success": True,
            "total_chickens": total_chickens,
            "confidence_note": confidence_note,
            "angle": angle,
            "scan_photo_id": scan_photo.id,
            "image_width": validation.get("image_width") if validation else None,
            "image_height": validation.get("image_height") if validation else None,
            "box_format": "center_xywh_pixels",
            "detections": detections,
            "raw_response": gemini_result["raw_response"],
            "count_audit": audit,
            "group_limit": validation.get("group_limit") if validation else None,
            "notice": ((validation.get("guidance") or {}).get("notice")) if validation else None,
            "validation": {
                "validated": validation is not None,
                "mode": validation["mode"] if validation else None,
                "total_detected": total_chickens,
                "valid_count": validation["valid_count"] if validation else None,
                "needs_rescan_count": validation["needs_rescan_count"] if validation else None,
                "weight_eligible_count": validation["weight_eligible_count"] if validation else None,
                "calibration": validation["calibration"] if validation else None,
                "quality": validation["quality"] if validation else None,
            },
        }
