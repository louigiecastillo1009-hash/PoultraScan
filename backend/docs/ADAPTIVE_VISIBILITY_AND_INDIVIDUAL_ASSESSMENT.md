# Adaptive visibility and individual assessment (2026-12-16)

Nothing committed, pushed or deployed. No live AI call was made (no quota authorised for this task; the vision stage is stubbed in every test). No model trained, detector unchanged, regression coefficients and the one-decimal truncation policy untouched. Software correctness only: nothing here measures how accurate any weight, fat or oil value is.

## 0. Evidence limits (read first)
- **The original three-chicken photograph is not available.** It is not in `~/Downloads`, not in `backend/static/uploads/chicken_images` (357 files, all July 2026), and the scan database is a remote hosted MySQL that I did not query without your authorisation. Please give me its local path. Chicken #3's rejection is therefore established by **tracing the code and by real photographs that contain the same condition**, not by replaying that exact image.
- Real photographs used (all in `~/Downloads`, run offline through the real detector, validator, segmentation and depth, no AI): `958207255_…jpg` (top-down, a bird clipped by the top border), `952373810_…jpg` (six birds, fan stand, barrel, slipper at the border) and `957152035_…jpg` (the earlier six-chicken photo). None of them has exactly three chickens; I did not present any as the three-chicken photo.
- The raw weights of the two "1.5 kg" chickens were not stored anywhere I can read, so "were the raw weights identical?" cannot be answered for that scan (see section 9).

## 1. Confirmed root cause of Chicken #3's rejection
`scan_cv/validation.py::validate_detections` contained `touches_edge` (the box is within 1% of any frame border, `edge_margin_fraction = 0.01`) and then `elif visible < min_body_visibility or touches_edge: PARTIALLY_VISIBLE / "cut"`. **Any** contact with a border, for any bird of any size, was classified "Not fully in view" (message "Keep the whole chicken visible."), made `valid = False`, `weight_eligibility = INELIGIBLE`, and `AIPredictionService._skipped_chickens` then listed it: "1 of 3 chickens need another scan. Totals include only the 2 analyzed chickens." Image-boundary contact was the cause; no evidence about the bird's body was consulted. `visible` (clipped box area ÷ detector box area) is about 1.0 for a normal detector box, so it did not distinguish minor from severe clipping either.

## 2. Previous condition vs. updated policy
Before: one border within 1% = rejected, always. Now (`visibility_assessment`, three levels, box-only evidence, every number an engineering choice, none validated as a body-visibility percentage):

| Level | Condition | Result |
|---|---|---|
| FULL | no border contact | normal assessment; calibrated geometry allowed |
| SUFFICIENT | exactly one border, short side >= 160 original px, long/short <= 2.5, and (in a group) box area >= 0.40 x the median of neighbours that do not touch a border | status `READY`, advisory `EDGE_CONTACT`, approximate visual assessment; **calibrated geometry withheld** |
| INSUFFICIENT | detector box itself >20% outside the frame, **or** a corner (two borders), **or** short side < 160 px, **or** a strip (aspect > 2.5), **or** far smaller than its un-clipped neighbours | `PARTIALLY_VISIBLE`, reason code, specific message "This chicken is cut off at the edge of the photo. Keep more of it in view." |

A box touching a border says where the bird is, not how much is missing, so the missing share is never inferred from position. Count-only birds (< 64 px) and low-confidence birds are unchanged and checked before this rule. Peers exclude count-only fragments. Rollback: `SCAN_EDGE_VISIBILITY_ENABLED=false` restores the previous rule exactly (tested). Tunables: `SCAN_EDGE_MIN_SIDE_PX`, `SCAN_EDGE_MAX_ASPECT`, `SCAN_EDGE_MIN_PEER_AREA_RATIO`.

## 3. Geometry eligibility vs. visual-estimation eligibility
`pipeline.analyze`: a READY bird whose `visibility.geometry_eligible` is false gets no calibrated centimetres and no calibrated weight (`weight_eligibility = GEOMETRY_EDGE_CLIPPED`, `weight.reason = EDGE_CLIPPED_GEOMETRY`), because a clipped box under-measures the body. The visual estimate, health screening, fat and oil are independent of that flag. The per-chicken `eligibility` block already carried separate verified-identity / calibrated-geometry / visual-weight / health states; none was changed. The segmentation stage independently records `touches_edge` on the mask and was already "kept, extent may be truncated"; on the real photo it agreed with the box (below).

## 4. What the weight request is told
For a SUFFICIENT bird the per-chicken software note gains: "part of this bird may be outside the photo (it touches the right edge): judge only what is visible, do not assume the hidden part, and return null if the body is not clear." Only that bird's note carries it (tested). The vision model can still return `chicken_visible=false`, usable=false, hidden regions or a null weight, so pixel evidence can still withhold a result; **that stage was not run live.**

## 5. Original-image handling
Unchanged from the framing task and re-audited: browser capture is full resolution at JPEG 0.92; backend `prepare_image` caps the long side at 1920 px (these photos: 1536x2048 -> 1440x1920) at quality 92, and boxes, crops, depth and history share that prepared image. `crop_chicken_image` takes the box **centre** (`center_xywh_pixels`), adds 10% context, clamps at the border (a bird at the right border yields a 330x360 crop from a 300x300 box, tested) and caps at 768 px for the provider only.

## 6. Group-aware framing
Done in the previous task (160 px original-pixel rule in group mode, `MOVE_CLOSER` advisory, context-only flock region). Not repeated.

## 7. Lifecycle, and where #3 stopped
decode -> prepare -> detect (+bounded recovery) -> duplicate/count resolution -> object verification -> **`validate_detections` (stopped here)** -> segmentation/depth -> persistence of a `DetectedChicken` (identity kept, `validation_status=PARTIALLY_VISIBLE`) -> `predict` skips it for assessment but lists it in `skipped_chickens` with its tracking id and reason -> frontend `ScanValidationSummary`. The bird was never lost: only its assessment was withheld.

## 8. Real-photograph results (detector + validator, no AI)
`958207255` (1440x1920 prepared; 7 raw candidates, which include a blue barrel and a tyre that object verification must reject; not run, no quota):

| # | box (x,y,w x h) | edge gaps | before | after |
|---|---|---|---|---|
| 6 | 461,0, 333x350 (the clipped chicken) | top 0 px | PARTIALLY_VISIBLE | **READY, SUFFICIENT**, geometry withheld; mask reliable, mask `touches_edge=['top']`, relative depth 0.63 |
| 4 | 846,0, 527x212 (the tyre) | top 0 px | PARTIALLY_VISIBLE | READY, SUFFICIENT (**object verification must reject it; that is the safeguard, not this rule**) |
| 7 | 5,1, 468x368 (the barrel) | left 5, top 1 | PARTIALLY_VISIBLE | PARTIALLY_VISIBLE (corner, `EDGE_CORNER`) |

`952373810`: the 57x100 slipper at the right border stays `COUNT_ONLY`; the 126x384 barrel at the left border stays `PARTIALLY_VISIBLE` (`EDGE_SMALL`). Unchanged statuses elsewhere. `957152035`: no border contact, unchanged. Counts of real chickens per photo were **not** measured this time (verification needs the vision model); the detector still misses birds in the touching groups.

## 9. Repeated 1.5 kg / 123 g / 35 mL: investigation
- No hardcoded default weight exists. The only `1.5` in the source is `MARKET_TARGET_KG` (a readiness threshold), and a chicken without a provider weight gets `None` (tested, three scenarios).
- Per-chicken independence: the provider schema carries explicit `image_N` ids (`ordered_image_results`), a missing answer stays `None` and never borrows a neighbour's (tested); result objects are distinct (tested).
- **Truncation explains the identical fat and oil.** `fat_oil_engine.estimate_fat_oil` truncates the raw weight to one decimal exactly once (authorised policy), and the UI shows that processed weight. Printed from the real engine under the real default configuration:

| raw kg | processed | fat g (policy) | fat g (untruncated) | oil mL (policy) | oil mL (untruncated) |
|---|---|---|---|---|---|
| 1.51 | 1.5 | 123.87 | 124.94 | 35.60 | 36.14 |
| 1.55 | 1.5 | 123.87 | 129.23 | 35.60 | 38.36 |
| 1.59 | 1.5 | 123.87 | 133.56 | 35.60 | 40.64 |
| 1.61 | 1.6 | 133.42 | 134.60 | 39.05 | 39.83 |
| 1.69 | 1.6 | 133.42 | 144.00 | 39.05 | 46.13 |
| 2.09 | 2.0 | 180.45 | 191.03 | 70.51 | 77.59 |

"123 g" and "35 mL" in your scan are exactly this row (123.87 / 35.60 shown without rounding up). So both chickens went into the regression at 1.5 kg; whether their raw estimates were 1.50 and 1.50 or, say, 1.51 and 1.59 cannot be told from the screen. Raw weights **are** preserved (2 decimals in `effective_weight`, never overwritten). Inside one 0.1 kg bin the policy moves fat by up to about 10 g and oil by about 6 mL against the untruncated regression. That is a numerical effect, not an accuracy claim. **I did not change the policy**; if the research method should use unrounded weights, that is a separate decision.
- New per-chicken `weight_trace`: raw provider weight, validated weight, regression input, displayed weight, `truncated_before_regression`, weight source/method, fallback reason. "Show more" now says "Estimate before rounding: 1.59 kg. Fat and oil use 1.5 kg." when they differ.

## 10. Independent AI evidence, depth and morphology
Each chicken gets its own crop and its own software note in one batched request, with explicit ids; the prompt already asks for one estimate per image and does not require different weights (not modified except the edge note above). Depth, verified offline on the real photo with the local `.env` (`DEPTH_ESTIMATION_ENABLED=true`): the model loads, one shared map per photo, one mask per chicken, per-chicken relative depth with `metric=False` (0.11 to 0.83 across six candidates). It reaches the estimator **only** as context words when `SCAN_DEPTH_CONTEXT_NOTES=true` (local `.env` only; off in code defaults), never as a number, multiplier or distance. Silhouette share, length/width ratio and edge contact reach it in the same note. Whether that improves perspective accuracy is unvalidated.

## 11. Counts
Persisted chickens are object-verified only. `total_detected` and the new `verified_count` equal verified chickens; `analyzed_count` = verified chickens assessed; `needs_rescan_count` = verified chickens withheld (identity listed in `skipped_chickens`); `assessment_coverage` gives complete vs partial. Rejected non-chicken candidates are in the detection `count_audit`, not in these. Tested: three verified, two assessed, one listed (never reduced to two).

## 12. Automatic recovery and local regression
Unchanged and still exercised by `test_final_integration.py` (7 tests): recovery runs inside `predict`, fat/oil come from the local regression with sockets blocked. The new end-to-end tests also assert fat and oil for an edge bird.

## 13. Frontend
Live camera: an edge-touching box was a `cut` problem and, when half or more of the boxes had it (always for one or two birds), returned `MOVE_BACK`, which blocked capture. It is now advisory (`KEEP_VISIBLE`, capture allowed); distance (`MOVE_CLOSER`/`MOVE_BACK` for size) still blocks. The backend is authoritative. Results card: new "Visibility" row (SUFFICIENT birds) and the pre-rounding estimate line. Two live-guidance tests that encoded the old blocking rule were rewritten to the new advisory behaviour.

## 14. Tests
Backend **1,346 passed** (was 1,318; +28: `test_adaptive_visibility.py` 20, `test_adaptive_assessment_e2e.py` 8). Five older tests encoded the old "any border contact is cut off" rule and were retargeted to a corner, which must still be rejected, with the new one-border behaviour asserted next to it (`test_scan_cv.py` x2, `test_framing_feedback.py` x2, `test_group_assessment_readiness.py`, `test_adaptive_group_framing.py`); no assertion about corners, tiny birds, overlap, low confidence, too-close or object verification was loosened. Frontend **122 passed**, lint 0 errors, build succeeds. Covered: full/one-border/near-border, tail/wing-style clipping, moderate vs severe overlap, mostly outside the frame, strips, corners, smaller-than-peers, tiny, low confidence, blur gate, rollback, single mode, crop extraction, three-chicken entry-point scenario, honest partial state, raw vs truncated, identical raw weights, no default weight, missing response, shared state. **Not covered:** object verification of the edge birds on real photos (needs the vision model), the blur gate on a real blurred chicken photo, any browser behaviour.

## 15. Browser testing
**Not performed.** The Chrome extension returned "Browser extension is not connected" again and Playwright is not installed. A passing build is not a substitute; the new rows and the live-camera change are untested in a browser.

## 16. Resources (this laptop, not the 0.5 CPU / 512 MB host)
Validation with the new policy: 0.76 ms for six boxes (measured while the test suite ran). Offline real-photo chain on 1440x1920: detect+validate 0.43 s, segmentation 6.3 s, depth+geometry 1.85 s, process RSS 61 -> 185 MB. Segmentation and depth are existing stages; this change adds no inference and no request. Depth stays off in code defaults; recommend measuring on the target host before enabling.

## 17. Remaining scientific limitations
Nothing about weight, fat or oil accuracy for clipped or unclipped birds is validated; the 160 px / 2.5 / 0.40 numbers are engineering choices; box-only evidence cannot say how much of a bird is outside; the truncation policy and extrapolation (0.8-3.4 kg) remain unvalidated; perspective compensation is unvalidated; the detector still misses birds in touching groups. Validation needs scale-weighed chickens per `SMARTPHONE_VALIDATION_PROTOCOL.md` (same bird at several distances and angles, clipped vs unclipped, group vs single), reporting MAE, MAPE, RMSE, bias, same-bird consistency and coverage, with scale weights, never AI output, as ground truth.

## 18. Files
Modified: `scan_cv/config.py`, `scan_cv/validation.py`, `scan_cv/pipeline.py`, `services/detection_service.py`, `services/ai_prediction_service.py`, `utils/user_messages.py`, `frontend/.../ChickenDetails.jsx`, `frontend/.../live/guidance.js`, `frontend/.../live/live.test.mjs`, and the five retargeted test files above. New: `tests/test_adaptive_visibility.py`, `tests/test_adaptive_assessment_e2e.py`, this document. No schema change (visibility rides in the existing `mask_features` JSON).

## 19. Configuration and rollback
`SCAN_EDGE_VISIBILITY_ENABLED=false` restores the previous backend rule. The live-camera change is a code change in `guidance.js` (restore the `cut / count >= quality.problemShareBlock` line). `SCAN_EDGE_MIN_SIDE_PX`, `SCAN_EDGE_MAX_ASPECT`, `SCAN_EDGE_MIN_PEER_AREA_RATIO` tune the policy.

## 20. Direct answers
1. Why was #3 rejected? Its box touched a border, and the box-only 1% edge rule rejected every such bird.
2. Boundary contact responsible? Yes, entirely (traced; the exact photo was unavailable).
3. Unsuitable for all estimation? Not established; the rule never looked at body evidence, and segmentation already treats edge contact as "extent may be truncated".
4. Slightly clipped birds now proceed? Yes: one border, adequate size, not a strip, not far smaller than neighbours.
5. Three verified entries for the three-chicken photo? Cannot test that photo. In the entry-point scenario with an edge bird, yes: three entries, none skipped.
6. Complete measurements? In that scenario 3 of 3 (stubbed vision); real count depends on the vision stage.
7. Why both 1.5? Both entered the regression at 1.5 kg after one-decimal truncation, which yields exactly 123.87 g and 35.60 mL.
8. Raw identical? Unknown for that scan; raw values are preserved going forward and shown in `weight_trace`.
9. Truncation responsible? For the identical fat and oil, yes (by authorised policy); for the displayed 1.5, yes the UI shows the processed weight.
10. Hardcoded defaults? None found.
11. Independent evidence per chicken? Yes: own crop, own note, explicit id (tested with stubs).
12. Depth/morphology reach the estimator? Yes as context words, behind an experimental flag; not a formula.
13. Every valid supported weight gets fat and oil? Yes within the supported range; outside it they are withheld (unchanged).
14. Recovery still runs? Yes (existing tests plus new ones).
15. Equipment safeguards preserved? Yes, untouched, but note the tyre in `958207255` now passes the visibility rule and relies on object verification, which I did not run.
16. Six-chicken photo proceeds? Framing no longer blocks it (previous task); this task changes nothing for it (no border contact).
17. Browser tests? No (extension not connected).
18. Overhead? 0.76 ms validation; no new inference or requests.
19. Unvalidated? Everything in section 17.
20. Ready for local testing? Yes for coverage and UI behaviour with your three-chicken photo (send me the path, or just upload it); not for accuracy claims.
