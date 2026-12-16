"""Configurable scan-validation parameters.

Nothing here is a validated physical constant. Every threshold is an
EXPERIMENTAL default that must be tuned on real farm photos. Distance-style
limits default to ``None`` (disabled) so the system never claims a physical
distance it cannot measure; framing limits are image-space only.

Override any value with a JSON file (SCAN_PARAMS_PATH) or env var
SCAN_<NAME_IN_UPPERCASE>, e.g. SCAN_MIN_CONFIDENCE=0.5.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, fields, asdict


@dataclass(frozen=True)
class ScanParams:
    # --- detection ---
    min_confidence: float = 0.50          # minimum YOLO confidence to count a bird
    low_confidence_below: float = 0.55    # detections under this are "low confidence"
    nms_iou: float = 0.5
    max_detections: int = 50
    # Sanity filters that drop boxes which cannot be a whole chicken (shadows, feeders,
    # fence posts, a bird's head/leg picked up separately, ...).
    min_box_side_fraction: float = 0.03   # shorter box side vs. the image's shorter side
    min_aspect: float = 0.25              # width / height outside this range => not a bird
    max_aspect: float = 4.0
    count_weak_below: float = 0.65        # second boxes under this that the classifier also rejects are background
    part_overlap: float = 0.50            # partial overlap (share of the smaller box) that may be one bird seen twice
    containment_suppress: float = 0.85    # box this fraction inside a bigger, stronger box => drop
    inference_size: int = 640
    # --- enhanced (tiled) detection: only for large photos with small or no detections ---
    enhanced_detection: str = "auto"      # "auto" | "off"; a manual request can still force it
    tile_size: int = 640                  # native-pixel tile fed to the model (no downscale at 640)
    tile_overlap: float = 0.25
    tiling_min_side: int = 1600           # auto mode never tiles an image smaller than this
    max_tiles: int = 12                   # tile size grows to fit; beyond it tiling is refused
    tile_time_budget_s: float = 8.0       # stop tiling (and say so) after this long
    tile_max_box_fraction: float = 0.60   # a box covering most of a tile is not a small bird
    small_box_fraction: float = 0.10      # auto-tile when typical box long side < this x image long side
    # --- group scanning (application-level rule, applied AFTER detection; never truncates detector output) ---
    max_group_size: int = 6               # more than this many VERIFIED chickens => ask for a smaller group
    # Live (provisional) frames: raw detections are only candidates, so 7..live_candidate_limit boxes (e.g. six chickens
    # and a bucket) still allow a verification capture; the backend then rules on the VERIFIED count. Beyond this the
    # frame is simply too crowded to be worth verifying.
    live_candidate_limit: int = 12
    # --- missed-detection recovery (multiple-chicken scans only; bounded, runs only when evidence suggests a miss) ---
    recovery_enabled: bool = True
    recovery_min_side: int = 900          # smaller photos are not tiled: a tile would be the whole image anyway
    recovery_weak_iou: float = 0.5        # a weak box counts as corroborated when an independent pass finds it at this IoU
    recovery_crowd_overlap: float = 0.25  # neighbouring boxes overlapping more than this suggest a merged / missed bird
    recovery_small_box_fraction: float = 0.18  # median box long side below this share of the image => look closer
    # --- recognition (is it a chicken?) ---
    weak_floor: float = 0.25              # detector boxes from here to min_confidence count as weak evidence
    gate_accept: float = 0.10             # on-device classifier score that agrees with a detector box
    segmentation: bool = True             # instance masks on submitted photos (backend features only)
    ai_verification: bool = True          # ask the vision model when the local evidence is unclear (never live)
    ai_verify_no_evidence: bool = True    # also ask when there is no local evidence at all (hard scenes)
    # --- object validation (is each box really a chicken? see scan_cv/object_validation.py) ---
    object_validation: bool = True        # final photos only; SCAN_OBJECT_VALIDATION=false restores the old behaviour
    # On-device classifier score that VERIFIES a crop locally. Measured on 178 labelled photos: 2 of 103 non-chicken
    # boxes reach 0.5-0.85, while it scores most real chickens near 0, so it can verify but never reject.
    object_local_accept: float = 0.70
    object_duplicate_iou: float = 0.85    # near-identical boxes only: overlapping chickens are never merged here
    object_batch_max: int = 16            # candidates per batched vision request
    object_recheck_max: int = 3           # wider-context second looks per scan (uncertain + contested rejections)
    object_reject_recheck_conf: float = 0.85  # a vision rejection of a box this confident is re-checked once
    object_context_expand: float = 0.5    # second-look crop = box + this share of its size on every side
    # --- weak-candidate verification (multiple-chicken photos) ---
    # A detector box between weak_floor and min_confidence that recovery could not explain (no accepted box, no independent tile
    # pass) used to be discarded silently: a real chicken at 0.38 was lost with no signal. It is now put through the SAME
    # per-candidate chicken check as every other candidate, LOCAL classifier only (no provider request, so no quota and no
    # outage dependency); only a VERIFIED chicken is added and an unverified one is never added and never blocks the scan.
    # The global confidence threshold is unchanged. SCAN_WEAK_VERIFICATION=false restores the previous behaviour.
    weak_verification: bool = True
    weak_verify_max: int = 2              # at most this many weak candidates are examined per scan (best first)
    # --- secondary-vision recovery (scan_cv/secondary_recovery.py; provider settings are SECONDARY_VISION_* in the environment) ---
    # A vision model proposes WHERE a chicken the detector missed might be; a proposal is never a chicken until it is verified.
    # Pathway A (targeted YOLO): the same loaded detector runs on an original-resolution crop around the proposal.
    # Pathway B (vision-only): no detector box in the region; the proposal box itself must be verified as a chicken. EXPERIMENTAL:
    # off until evaluated. SCAN_SECONDARY_VERIFY_WITH_CHAIN adds ONE batched call through the existing provider chain to verify
    # the recovered candidates (it spends the same Gemini/OpenRouter detection-verification quota every primary box already uses).
    secondary_targeted_yolo: bool = True
    secondary_vision_only: bool = False
    secondary_verify_with_chain: bool = False
    secondary_max_candidates: int = 3     # proposals examined per scan (best first); the request asks for all at once
    secondary_crop_pad: float = 0.25      # context added around a proposal before targeted detection (share of its size)
    secondary_target_iou: float = 0.30    # targeted detector box must agree with the proposal at least this much
    secondary_adaptive_min_verified: int = 2   # adaptive mode also looks at group photos with at least this many verified birds
    # Test-time augmentation (flip / rotation) of the whole photo. Unvalidated: off. See scan_cv/tta.py.
    tta_enabled: bool = False
    # --- display box (visual only; never used for measurements) ---
    display_padding: float = 0.08         # expand each side by this share of the box size
    # Smaller than this (short side, analysed pixels) a bird can be counted but not measured or assessed.
    min_analysis_side_px: float = 64.0
    # --- framing (image-space only; NOT physical distance) ---
    min_box_area_fraction: float = 0.04   # bird smaller than this share of frame => frame too far ...
    # ... UNLESS the bird still has this many pixels on its short side. A frame-share rule is resolution-blind: in a group
    # photo from a high-resolution phone a bird at 2% of the frame is still hundreds of pixels wide, and the crop sent to the
    # vision model is capped at 768 px anyway. DISABLED BY DEFAULT (1e9): on the 201-photo evaluation set (all <=1000 px) it
    # changed 0 statuses, and no physical-weight evidence exists, so it is an unvalidated candidate. Opt in with
    # SCAN_MIN_FRAMING_SIDE_PX=224 only after testing on real high-resolution phone photos.
    min_framing_side_px: float = 1e9
    # GROUP photos (mode=multiple): the frame-share rule above describes ONE bird filling the picture; in a group every bird
    # legitimately holds a small share. Here a bird is "too far" only when its short side, in ORIGINAL-image pixels, is below
    # this. 160 px is an engineering choice, not a validated one: it is 2.5x the 64 px count-only floor and about a fifth of the
    # 768 px the vision model receives; a smaller bird has too little detail for even an approximate estimate. Set
    # SCAN_GROUP_MIN_SIDE_PX=1e9 to restore the old frame-share rule for groups.
    group_min_side_px: float = 160.0
    max_box_area_fraction: float = 0.85   # larger => frame too close
    # Chicken fills the picture => "too close" (checked before "cut off"). EXPERIMENTAL; tune on farm photos.
    too_close_area_fraction: float = 0.60        # box covers more than this share of the frame
    too_close_edge_area_fraction: float = 0.40   # ...or more than this while reaching two borders
    edge_margin_fraction: float = 0.01   # a box this close to a frame edge has EDGE CONTACT (evidence, not an automatic rejection)
    # Adaptive visibility (see validation.visibility_assessment). Edge contact alone no longer rejects a bird: a bird that
    # touches ONE edge keeps usable body evidence when its own box is large enough, is not a thin sliver along the border and
    # (in a group) is not far smaller than its un-clipped neighbours. These numbers are engineering choices for deciding
    # whether a bird is worth ASSESSING approximately; none is validated as a body-visibility percentage and none is used as a
    # physical measurement. SCAN_EDGE_VISIBILITY_ENABLED=false restores the previous "any edge contact = cut off" rule.
    edge_visibility_enabled: bool = True
    edge_min_side_px: float = 160.0       # an edge-touching box must still hold this many ORIGINAL pixels on its short side
    edge_max_aspect: float = 2.5          # long/short side above this along a border looks like a sliver of a bird, not a body
    edge_min_peer_area_ratio: float = 0.40  # group: box area vs the median of neighbours that do NOT touch an edge
    min_body_visibility: float = 0.80     # visible fraction of the box inside the frame
    max_overlap_iou: float = 0.30         # box overlap above this => obstructed
    max_overlap_fraction: float = 0.35    # share of a box covered by another bird
    # --- image quality ---
    min_sharpness: float = 60.0           # variance of Laplacian on 640px-wide image
    min_brightness: float = 50.0          # mean gray level 0-255
    max_brightness: float = 215.0
    # --- calibration (physical) ---
    marker_size_cm: float = 5.0           # printed side length of the ArUco marker
    max_marker_skew: float = 0.25         # perspective skew tolerated for scale (0=frontal)
    # Calibrated image-scale window (marker-plane pixels per cm). None = not
    # established yet: TOO_CLOSE/TOO_FAR then never fire from scale.
    min_px_per_cm: float | None = None
    max_px_per_cm: float | None = None
    preferred_px_per_cm: float | None = None
    # --- orientation / stability ---
    max_tilt_deg: float = 25.0            # device tilt tolerated when sensor is available
    # --- API / eligibility ---
    require_calibration_for_weight: bool = True
    single_mode_max_chickens: int = 1
    # Multiple mode only: if the local detector finds nothing on a good-quality
    # photo, fall back to the legacy (unvalidated) counter instead of rejecting.
    # Set SCAN_ALLOW_LEGACY_DETECTOR_FALLBACK=false for strict rejection.
    allow_legacy_detector_fallback: bool = True

    def to_public_dict(self) -> dict:
        return asdict(self)


def _coerce(value: str, default):
    if default is None:
        return float(value)
    if isinstance(default, bool):
        return value.strip().lower() in {"1", "true", "yes"}
    return type(default)(value)


def load_params() -> ScanParams:
    values: dict = {}
    path = os.getenv("SCAN_PARAMS_PATH")
    if path and os.path.exists(path):
        with open(path, "r", encoding="utf-8") as handle:
            values.update(json.load(handle))
    for field in fields(ScanParams):
        raw = os.getenv(f"SCAN_{field.name.upper()}")
        if raw not in (None, ""):
            values[field.name] = _coerce(raw, field.default)
    known = {f.name for f in fields(ScanParams)}
    return ScanParams(**{k: v for k, v in values.items() if k in known})
