# Adaptive group framing (2026-12-16)

Nothing committed or deployed. No AI provider called, no model changed or trained, detector unchanged, regression coefficients untouched.

## 1. Confirmed root cause
Photograph: `C:\Users\user\Downloads\957152035_1595976138924802_3543918301246364442_n.jpg` (the file on disk is a `.jpg`, 1536 x 2048 portrait, not `.webp`; assumed to be the same image). Run through the production detector (no AI):

| # | What the box really is | Original px (w x h) | Share of frame | Status before |
|---|---|---|---|---|
| strong 1 | **the fan stand** (equipment), conf 0.87 | 370 x 401 | 4.7% | READY (the object validator, which needs the vision model, is what rejects it) |
| strong 2 | a chicken (lower left), conf 0.58 | 293 x 219 | 2.0% | **INSUFFICIENT_FRAMING "small"** |
| weak (0.26) | a merged group box | 478 x 585 | 8.9% | not counted |

With the existing bounded tile recovery (the production second look) the detector also finds two more chickens (258,696 and 905,1275; 244 and 272 px short side, 2.4% and 3.0% of the frame) and a shoe (human leg, conf 0.51, later LOW_CONFIDENCE). The original detector therefore finds **at most 3 of the 6 chickens** even with recovery; three white chickens (the touching group in the centre and the upper bird) are not found. That is a detector limitation, reported separately from framing.

The message "Upload a photo taken closer to the chicken." comes from `_framing_status` in `scan_cv/validation.py`: any bird below **4% of the frame** is `INSUFFICIENT_FRAMING/small`, and when no detection is `valid` the scan-level `guidance()` returns the first bird's message. Once the fan is rejected by object verification, every remaining chicken is below 4%, so none is valid and the whole scan is refused. **Yes, the 4% rule was responsible.** Rejection happens after detection and after (before, in the verified flow) object verification, not before detection. The frontend has no frame-share rule of its own (it renders backend statuses; the live camera uses `liveConfig.js` thresholds on detection confidence), so there was no conflicting duplicate; the opt-in `SCAN_MIN_FRAMING_SIDE_PX` waiver (224) was disabled by default and, at 219 px for the one confirmed bird, would not have passed it.

## 2. Rules
Before: any bird under 4% of the frame is "too far", whatever its pixels or the group size.
Now (`mode=multiple` only; `single` unchanged): a bird is "too far" only if its short side in **original-image pixels** is under `group_min_side_px = 160`. This number is an engineering choice, not a validated one: 2.5x the existing 64 px count-only floor and about a fifth of the 768 px sent to the vision model. Birds with under 4% share but at least 160 px proceed (`READY`) with `framing_advisory: "MOVE_CLOSER"` and the scan guidance gets `advisory: "Move slightly closer for a clearer estimate."`. Unchanged: confidence floor, 64 px count-only, cut-off, overlap/obstruction, too-close, blur/lighting gates, object verification, one-to-six limit. Rollback: `SCAN_GROUP_MIN_SIDE_PX=1e9` restores the old rule for groups (tested).

## 3. Flock region
`flock_region()` returns the padded bounding region of the accepted birds in original-image pixels, with its frame share, marked `context_only`. It is returned as `flock_region` for multiple-bird scans, computed once, never iterated. I did **not** use it for secondary detection: I measured re-detecting on flock crops with the original model on this photograph and it added nothing beyond existing tile recovery (consistent with the earlier recovery study). The original image remains the source for crops, depth, verification, calibration and history; the region's size is not evidence of distance or detail.

## 4. Resolution
Individual crops are cut from the original photograph at stored original coordinates (existing behaviour in `AIPredictionService`); the provider copy is capped at 768 px (existing). Detector letterboxing is to 640 px; boxes are mapped back to original pixels, and `short_side_px` in the response is in original pixels. Upscaling is not used. Browser-side compression was not audited in this task.

## 5. Photograph results
1. Dimensions 1536 x 2048. 2. Detected (detector only, no AI): 2 strong boxes; 5 with tile recovery (3 chickens, the fan stand, a shoe). 3. Verified: **not measured**; verification requires the vision model (quota), which I did not use. 4. Previous rejection: 4% frame-share on every chicken. 5-6. Statuses, recovery set: before 1 READY (fan stand) + 3 chickens `INSUFFICIENT_FRAMING small` + shoe `LOW_CONFIDENCE`; after 4 READY (3 chickens with `MOVE_CLOSER` advisories + fan stand, still to be rejected by verification) + shoe `LOW_CONFIDENCE`. 7. Original-resolution short sides of the 3 chickens: 219, 244, 272 px. 8. Eligible for visual estimation: the 3 detected chickens (verification pending). 9. The framing rule no longer blocks the photograph; whether the full scan proceeds depends on object verification of the fan stand and shoe by the vision model. 10. Limitations: the detector misses about 3 of 6 chickens (white birds in the touching group); equipment (fan stand) is detected with high confidence and relies on the verifier; the scan may still raise count-uncertainty or "possible missed chicken" notices. The count is not forced to six.

## 6. Overhead
Group validation plus flock region: about 0.26 ms for six boxes. Full `analyze` on this photo without AI: about 260 ms. No extra inference, no retry loop, no new dependency.

## 7. Files
`scan_cv/config.py` (`group_min_side_px`), `scan_cv/validation.py` (group rule, advisory, `short_side_px`, `flock_region`), `scan_cv/pipeline.py` (passes `group`, returns `flock_region`, advisory in guidance), `tests/test_adaptive_group_framing.py` (28 tests).

## 8. Tests
Backend **1,318 passed**; frontend **122 passed**; build succeeds. Covered: one to six birds in portrait and landscape, tiny/distant bird still rejected, count-only floor, overlap/cut-off/low-confidence/too-close unchanged, single mode unchanged, rollback, flock region bounds and determinism, and the developer photograph (skipped if absent). Not covered: the full verified entry point on this photograph (needs vision quota), and **browser testing**: not performed (Chrome extension not connected, no Playwright). The frontend was not changed; it still shows the backend `message`/`upload_message`; the new `advisory` and `flock_region` keys are not yet displayed.

## 9. Direct answers
- Why rejected? Every verified chicken was under 4% of the frame, so no bird was valid and the scan-level message used the first bird's "closer" text.
- 4% rule responsible? Yes.
- Can it proceed? The framing no longer blocks it; the final outcome needs the vision-based verification step, not run here.
- Detected / verified? 3 chickens detected with recovery (plus fan stand and shoe as candidates); verified count not measured.
- One to six? Tested by statuses at 1-6 birds; real detection of six is limited by the detector.
- Original details preserved? Yes (original-pixel crops and metrics).
- Affects weight estimation? No formula changed; more birds reach the existing visual estimate, still labelled unvalidated.
- Equipment safeguards? Unchanged; the fan stand shows why verification matters.
- Test immediately? Yes: upload the photograph in the app; expect the "move closer" advisory rather than a rejection, and watch the verifier's handling of the fan stand and shoe.

## 10. Follow-up (same day): verified run, compression audit, frontend advisory

**Verified run (one scan through `prepare_image` + the real vision verifier, authorised by the developer).** Gemini daily quota was already exhausted (circuit opened) and an OpenRouter model was rate-limited, but a vision answer was obtained (2 vision calls). Prepared image 1440 x 1920. Detector 2 + tile recovery added 1 = 3 candidates; object validation: **2 `VERIFIED_CHICKEN`** (one by vision, one by the on-device classifier at 0.948) and **1 `NOT_CHICKEN`: "Metal wheel stand base, no chicken parts visible"** (the fan stand, detector confidence 0.883, classifier 7.9e-7). Both verified chickens are `READY` with `MOVE_CLOSER` (short sides 207 and 216 px); `valid_count` 2, recognition `CONFIRMED`. The validator flagged `missed_suspected: true` (the vision model believes more chickens exist). Verified count therefore = **2 of 6 visible**; the other four are detector misses. Detector found 2 boxes (fan stand and one chicken); tile recovery added 1 more (a chicken at x 231, y 670), giving 3 candidates, of which 2 were verified and the fan stand rejected. (The earlier unverified recovery pass in section 5 used the un-resized photo and found one further chicken; recovery is bounded and image-size dependent, so counts differ between runs on different resizes.) The printed `accepted`/guidance lines were lost in the terminal output and the scan was not repeated to save quota; by the code path (`accepted = quality ok and any valid`) it is accepted, but I did not observe the flag.

**Compression audit.** Browser: the final capture uses the full video resolution at JPEG quality 0.92 (`CameraCaptureModal.jsx`); only the live-preview validation frames are downscaled (`FRAME_WIDTH`, quality 0.7) and those are never stored. Uploads are sent as the file. Backend: `prepare_image` applies EXIF rotation, caps the long side at 1920 px and re-encodes at quality 92 (this photo: 1536 x 2048 to 1440 x 1920, a 6% linear reduction); that prepared image is what is detected on and stored with `preserve_pixels=True`, so detections, crops and history share one coordinate space. Per-chicken crops sent to the vision model are capped at 768 px (`CROP_MAX_PIXELS`), and the cap does not bite for 200-300 px birds. Conclusion: no meaningful detail is lost for this photo; the 1920 cap only matters for photos above 1920 px, and the cap was left unchanged.

**Frontend.** `ResultsView` now shows a "Tip for a clearer estimate" notice when the backend sends `guidance.advisory`; it is informational and does not block. `flock_region` is returned by the API but is **not drawn**: it is context only and drawing it adds clutter without helping the farmer. Lint 0 errors, frontend tests 122 passed, build succeeds; still no browser run (extension not connected).
