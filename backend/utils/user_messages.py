"""Farmer-facing wording, in one place.

Internal identifiers (enum values, database values, API field names, error codes) never change.
This module only decides what a person reads for each of them, so the same status says the same
thing everywhere. Technical detail belongs in logs and in the optional "details" sections.

Plain-language rules used here: short sentences, everyday words, one idea per sentence, say what
to do next. Estimates are always worded as estimates; nothing here claims a bird is healthy,
certified, or measured unless it was.
"""
from __future__ import annotations

# --------------------------------------------------------------------------- health screening
HEALTH_LABELS = {
    "NO_VISIBLE_ABNORMALITIES": "No visible health issues detected",
    "POSSIBLE_VISIBLE_ABNORMALITIES": "Possible health issues",
    "FURTHER_EXAMINATION_RECOMMENDED": "Further health checks recommended",
    "URGENT_VET_ASSESSMENT": "Urgent: see a veterinarian",
    "INSUFFICIENT_VISUAL_EVIDENCE": "Unable to check health clearly",
    "RESCAN_REQUIRED": "Please retake the photo",
}

# One short sentence per status: the headline explanation under the label.
HEALTH_SUMMARIES = {
    "NO_VISIBLE_ABNORMALITIES": "The visible parts of the chicken appear normal. A photo cannot confirm a chicken is healthy.",
    "POSSIBLE_VISIBLE_ABNORMALITIES": "Something unusual was seen. Watch this chicken and check it again.",
    "FURTHER_EXAMINATION_RECOMMENDED": "The signs seen need a closer look. Ask a veterinarian to check this chicken.",
    "URGENT_VET_ASSESSMENT": "Serious signs were seen. Keep this chicken apart and contact a veterinarian now.",
    "INSUFFICIENT_VISUAL_EVIDENCE": "The photo did not show enough to check this chicken's health. Try a clearer photo.",
    "RESCAN_REQUIRED": "The chicken could not be checked from this photo. Retake it with the whole bird in view.",
}

HEALTH_REASONS = {
    "no_chicken": "No chicken was clearly visible in this photo.",
    "poor_image": "The photo was too unclear to check the chicken.",
    "unclear": "Some things in the photo were unclear, so they were not counted as findings.",
    "all_clear": "The visible parts of the chicken appear normal.",
}

HEALTH_UNAVAILABLE = "We couldn't check this chicken's health. Please try again."
HEALTH_INVALID = "We couldn't read the health result. Please scan again."

HEALTH_RECOMMENDATIONS = {
    "URGENT_VET_ASSESSMENT": "Keep the bird away from the flock and contact a veterinarian or your local animal health office now.",
    "FURTHER_EXAMINATION_RECOMMENDED": "Ask a veterinarian to examine the bird. The conditions listed need a lab or clinical check.",
    "POSSIBLE_VISIBLE_ABNORMALITIES": "Watch this bird and check it again. Ask a veterinarian if the sign stays or others appear.",
}

REGION_TEXT = {
    "NOT_ASSESSED": "Not checked: this part was not in the photo.",
    "NOT_VISIBLE": "Not visible in this photo (hidden or out of frame).",
    "POSSIBLE_ABNORMALITY": "Possible issue: {what}.",
    "UNCERTAIN": "Something may be there, but it was not clear.",
    "PARTLY_VISIBLE": "Only partly visible. Nothing unusual in the part shown.",
    "NO_VISIBLE_ABNORMALITY": "Appears normal.",
}


def health_label(status: str, fallback: str | None = None) -> str:
    return HEALTH_LABELS.get(status) or fallback or "Health check unavailable"


def health_summary(status: str) -> str:
    return HEALTH_SUMMARIES.get(status, "")


# --------------------------------------------------------------------------- weight and oil
SCALE_ACTION = "Weigh the chicken on a scale and enter the weight."

# code -> (what happened, what to do). Codes are unchanged; only the words are plain.
WEIGHT_OIL_REASONS = {
    "DETECTION_NOT_READY": ("The chicken was not fully visible in this photo.",
                            "Retake the photo with the whole chicken in view."),
    "MODEL_NOT_TRAINED": ("Weight can't be estimated from the photo yet.", SCALE_ACTION),
    "CALIBRATION_REQUIRED": ("Measurement marker not found, so the chicken can't be measured from this photo.",
                             "Place the printed marker beside the chicken and scan again."),
    "OUTSIDE_TRAINED_RANGE": ("This chicken is outside the size range the weight estimate works for.",
                              SCALE_ACTION),
    # Specific, recoverable capture problems (each says what to do; none is a generic "better scan" message).
    "BLURRY": ("The photo is too blurry to estimate the weight.",
               "Hold the camera steady, or wait for the chicken to settle, and scan again."),
    "POOR_LIGHTING": ("The lighting is too poor to estimate the weight.",
                      "Find a brighter area without glare and scan again."),
    "IMAGE_UNUSABLE": ("This photo isn't clear enough to estimate the weight.",
                       "Take a clearer photo with the whole chicken in view."),
    "TOO_CLOSE": ("The camera was too close to estimate the weight.", "Move farther away so the whole chicken fits."),
    "TOO_FAR": ("The camera was too far to estimate the weight.", "Move closer so the chicken fills more of the photo."),
    "PARTLY_VISIBLE": ("Part of the chicken was out of view.", "Keep the whole chicken inside the frame and scan again."),
    "OBSTRUCTED": ("Another chicken or object was blocking the view.", "Separate the chickens and scan again."),
    "WEIGHT_UNAVAILABLE": ("Chicken weight is needed to estimate oil.",
                           "Enter the chicken's weight to get an oil estimate."),
    # Research-regression oil/fat estimate withheld (the rest of the scan is unaffected).
    "OIL_OUT_OF_RANGE": ("Oil estimate unavailable for this weight range.",
                         "The other results for this chicken are still valid."),
    "OIL_MODEL_UNAVAILABLE": ("The oil estimate is turned off right now.",
                              "The other results for this chicken are still valid."),
    "OIL_OUT_OF_EXPERIMENTAL_RANGE": ("Oil estimate unavailable: this weight is outside the range the experimental estimate covers.",
                                      "Use the actual weight for market decisions; oil can't be estimated for it."),
    "OIL_INCONSISTENT": ("The oil estimate could not be checked, so it isn't shown.",
                         "The other results for this chicken are still valid."),
}

# Optional tips shown alongside a result (they never block it).
WEIGHT_HINTS = {
    "SCALE_UNREADABLE": ("The weighing scale display couldn't be read.",
                         "For an exact weight, retake with the scale's display facing the camera and in focus."),
}

# Short capture guidance for the weight estimate (codes from services/scan_quality_tier.py). Never blocks capture.
WEIGHT_HINTS.update({
    "MOVE_CLOSER": ("The chicken is small in the photo.", "Move closer for a clearer scan."),
    "STEP_BACK": ("The chicken fills too much of the photo.", "Step back a little so the whole chicken is visible."),
    "KEEP_WHOLE_CHICKEN_VISIBLE": ("Part of the chicken is hidden.", "Keep the entire chicken visible."),
    "HOLD_STEADY": ("The photo looks blurry.", "Hold the camera steadily."),
    "MORE_LIGHT": ("The photo is too dark or too bright.", "Try again in even light."),
    "ONE_CHICKEN_AT_A_TIME": ("More than one chicken is close to the target.", "Photograph one chicken at a time."),
    "TRY_SIDE_VIEW": ("This looks like an overhead photo.", "Try a side-view photograph."),
    "TRY_OVERHEAD": ("This photo was taken from the side.", "Try an overhead photograph."),
    "AVOID_ZOOM": ("The photo was digitally zoomed.", "Avoid excessive digital zoom; move closer instead."),
})

WEIGHT_METHOD_TEXT = {
    "user_measured": "Weighed on a scale",
    "calibrated_regression": "Estimated from measurements (not yet checked on your farm)",
    "legacy_visual": "Estimated by AI — not measured",
}

# --------------------------------------------------------------------------- market readiness
# market_status code -> short label. Thresholds and rules live in utils/market_readiness.py.
MARKET_LABELS = {
    "MARKET_READY_PRELIMINARY": "Ready for market",
    "NOT_MARKET_READY": "Not yet ready",
    "MARKET_LIKELY_READY": "Likely ready (estimate)",
    "PENDING_HEALTH_REVIEW": "Health check needed",
    "PENDING_ASSESSMENT": "Needs further checking",
    "NEEDS_WEIGHT": "Needs weight measurement",
    "NEEDS_CHECKING": "Needs Checking",
    "RESCAN_REQUIRED": "Retake the photo",
    "URGENT_EXAMINATION_REQUIRED": "Needs a vet check now",
}

PRELIMINARY_NOTE = " This is a quick estimate, not a veterinary or food-safety certificate."

# --------------------------------------------------------------------------- camera / scan checks
SCAN_MESSAGES = {
    "READY": "Ready to scan.",
    "LOW_CONFIDENCE": "Keep the whole chicken clearly in view.",
    "PARTIALLY_VISIBLE": "Keep the whole chicken visible.",
    "EDGE_CUT": "This chicken is cut off at the edge of the photo. Keep more of it in view.",
    "OBSTRUCTED": "Chickens are overlapping. Separate them and try again.",
    "INSUFFICIENT_FRAMING": "Keep the whole chicken visible.",
    "TOO_CLOSE": "Move farther away.",
    "TOO_FAR": "Move closer.",
    "COUNT_ONLY": "Move closer for weight and health checks.",
    "NO_CHICKEN": "No chicken found. Try another photo.",
    "UNCONFIRMED": "We couldn't clearly identify the chicken. Take a clearer photo of the chicken.",
    "MULTIPLE": "More than one chicken detected.",
    "MULTIPLE_SINGLE": "Keep only one chicken in the frame.",
    "COUNT_UNCERTAIN": "We couldn't confirm there is only one chicken. Keep the chicken clear of other objects.",
    "SEARCHING": "Position the chicken inside the frame.",
    "TOO_MANY": "Scan up to {max} chickens at a time.",
    "POSSIBLE_MISSED": "Some chickens may have been missed. Try another scan.",
    "UNVERIFIED": "Unable to verify all chickens. Please scan again.",
    "NEEDS_CHECK": "Some detections need verification.",
    "JUST_RIGHT": "Just right — Ready to capture.",
    "READY_TO_CAPTURE": "Ready to capture.",
    "BLURRY": "Hold the camera steady.",
    "LIGHTING": "Find a brighter area.",
    "TOO_BRIGHT": "Too much light. Move out of direct sun or glare.",
}

# Same checks, worded for a photo that is already taken (upload): the person cannot move the camera.
UPLOAD_MESSAGES = {
    "READY": "Photo looks good — Ready to scan.",
    "TOO_FAR": "Upload a photo taken closer to the chicken.",
    "TOO_CLOSE": "Upload a photo taken farther away.",
    "PARTIALLY_VISIBLE": "Upload a photo showing the whole chicken.",
    "EDGE_CUT": "This chicken is cut off at the edge of the photo. Upload a photo with more of it in view.",
    "INSUFFICIENT_FRAMING": "Upload a photo showing the whole chicken.",
    "LOW_CONFIDENCE": "Upload a clearer photo of the whole chicken.",
    "COUNT_ONLY": "Upload a photo taken closer to the chicken.",
    "BLURRY": "Upload a sharper photo.",
    "LIGHTING": "Upload a brighter photo.",
    "TOO_BRIGHT": "Upload a photo without strong glare.",
    "UNCONFIRMED": "We couldn't clearly identify the chicken. Upload a clearer photo of the chicken.",
    "MULTIPLE_SINGLE": "Multiple chickens detected. Use Multiple Chicken Scan.",
    "COUNT_UNCERTAIN": "We couldn't confirm there is only one chicken. Upload a clearer photo with the chicken apart from other objects.",
    "NO_CHICKEN": "No chicken detected. Try a clearer photo.",
    "TOO_MANY": "Scan up to {max} chickens at a time.",
    "POSSIBLE_MISSED": "Some chickens may have been missed. Try another scan.",
    "UNVERIFIED": "Unable to verify all chickens. Upload another photo with every chicken in clear view.",
}

# --------------------------------------------------------------------------- errors
ERRORS = {
    "invalid_image": "Please upload a clear photo of a chicken.",
    "empty_image": "That photo is empty. Please choose another one.",
    "image_too_large": "That photo is too large. Please use one under {mb} MB.",
    "image_dimensions": "That photo is too large. Please use a smaller photo.",
    "scan_busy": "The scanner is busy. Please try again in a moment.",
    "service_unavailable": "The scanning service is temporarily unavailable. Please try again.",
    "analysis_failed": "We couldn't complete the analysis. Please try again.",
    "detection_failed": "We couldn't count the chickens. Please try again.",
    "scan_failed": "We couldn't complete the scan. Please try again.",
    "timeout": "The scan is taking too long. Please try again.",
    "weight_needed": "Enter the chicken's actual weight.",
    "photo_missing": "The saved photo is no longer available. Please scan again.",
    "summary_exists": "A summary already exists for this scan.",
    "summary_nothing": "There are no chickens in this scan to summarize.",
}
