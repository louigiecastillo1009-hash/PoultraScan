# Image optimization, compression-aware detection, and depth-aware vision: evaluation

Date: 2026-12-16. Nothing here is committed or deployed. No provider request was made (all runs offline or in the browser). Companions: `DETECTION_AND_ASSESSMENT_RELIABILITY.md`, `SCALE_AWARE_WEIGHT_ESTIMATION.md`.

## 1. Architecture audit and the 10 MB root cause

| Layer | Limit / behaviour (before this work) |
|---|---|
| Frontend | Sent the **raw camera file** (`scanValidation.js`, `detection.js`). No size handling. |
| `/api/scan/validate` → `prepare_image` | 10 MiB byte limit, 60 MP pixel limit, EXIF transpose, downscale to 1920 px, JPEG q92. |
| `/api/detection/count` → `DetectionController` | Its own 10 MB check, then `convert_to_jpeg`. |
| `/api/ai/predict` → `_validate_file` | Its own 10 MB check. |
| Hosting | Frontend on Vercel calls the Render backend directly, so there is no Vercel body limit in the path. |

**Root cause.** Modern phone cameras produce 8-20 MB JPEGs. The backend correctly refused anything above 10 MB, and the frontend never reduced the photo first, so the user saw "Image is too large (10 MB max)". The server downscales to 1920 px anyway, so the bytes were pure transfer waste.

## 2. What was added

**Client (Part A).** `frontend/src/utils/`: `imagePlan.js` (pure decisions), `imageCodec.js` (decode once, encode), `imagePrep.worker.js` (off the main thread, main-thread fallback), `imagePrep.js` (orchestration).

- Format is sniffed from bytes, not extension. Dimensions are read from the header **before decoding**; above 60 MP is refused (decompression-bomb guard).
- A JPEG/PNG/WebP at or below **6 MiB is uploaded untouched** (no needless lossy step). Larger files, and HEIC where the browser can decode it, are re-encoded to JPEG. A browser that cannot decode HEIC gets the plain failure message; HEIC support is never claimed universally.
- Ladder (max 8 attempts, each encoded from the original decoded pixels, never from a previous attempt): quality 0.92 → 0.90 → 0.88 at long side ≤ 2560, then only if still too big, scale ×0.85/0.70/0.55 at quality 0.90, never below a 1280 px long side. First attempt ≤ 6 MiB wins; otherwise the smallest ≤ 8 MiB; otherwise a plain failure. The 8 MiB hard cap leaves 2 MiB for multipart framing under the backend's 10 MiB.
- Orientation applied (`imageOrientation: 'from-image'`), aspect ratio kept, no crop, no sharpening, metadata/GPS dropped by re-encoding.
- Same file prepared once (WeakMap, waiter refcount), cancelled when the last waiter aborts or the page unmounts, failed jobs never cached; canvases zeroed and bitmaps closed.
- Messages: "Preparing photo…" (default), "Optimizing image…" (only while actually re-encoding), "Detecting chickens…", "Analyzing chickens…". There is **no "Uploading photo…" stage and no percentage**: the app has no real upload-progress signal, and fabricating one was ruled out. Failure text: "We couldn't prepare this photo. Please try another image."

**Server hardening.** The 10 MB limit is unchanged.
- `middleware/upload_limit.py`: a declared Content-Length above 11 MiB (10 + 1 headroom) on the two photo routes gets a 413 before the multipart body is parsed; a streamed body with no length is cut off at the same bound. Registered under CORS so the browser can read the message.
- `utils/image_converter.py`: one shared `MAX_PIXELS` (60 MP) checked from the header in `convert_to_jpeg`; Pillow's own bomb error is mapped to the same plain "too large" message. Applied to the detection controller and `/api/ai/predict` (previously only `/scan/validate` had a pixel guard).
- Tests: `tests/test_upload_limits.py` (8) including requests through the real `main.app` with CORS headers.

## 3. Compression benchmarks

**Browser (real Chrome, worker path, headless).** Results of the first design (q0.92 first):

| Input | Size in → out | Result |
|---|---|---|
| 318 KB JPEG | 318 KB → same file | untouched |
| 5.1 MB real phone photo (3072×4096) | same file | untouched (≤ 6 MiB) |
| 11.7 MB noisy JPEG 4000×3000 | → 3.5 MB, 2560×1920 | 1 attempt, ~0.7 s |
| 17 MB 5000×6667 photo | → 1.5 MB, 1920×2560 | 1 attempt |
| 29 MB 6000×4496 | → 3.7 MB, 2560×1918 | 1 attempt, ~1.1 s |
| 15.5 MB PNG | → 3.1 MB JPEG | 1 attempt |
| EXIF-rotated 12 MB (stored 3496×5000, rotation 6) | → 1790×2560 | top/bottom colours correct: orientation preserved |
| Ladder forced (tiny caps) | 5.1 MB → 386 KB at 1056×1408, 7 attempts | ladder walks quality then scale; impossible target → plain failure |
| Fake HEIC (no decoder) | rejected, plain message | |

Aspect ratio was within rounding in every case. Worker used in all runs. Decoding is the memory cost: a 60 MP image decodes to roughly 240 MB of RGBA, which is why 60 MP is the ceiling.

**Detection sensitivity to JPEG quality (Part B).** `scripts/evaluate_compression_detection.py`, Pillow re-encoding with the same IJG quality scale, run through the real server path (`prepare_image` → `pipeline.analyze`, providers stubbed, on-device verification only). Reference boxes were drawn by eye by the assistant and are not independent; this measures sensitivity, not generalisation.

Count identical to the original, nine multi-chicken photos:

| Variant | Same count as original |
|---|---|
| original | 9/9 |
| q92 (max 2560) | 7/9 |
| q88 | 7/9 |
| q85 | 6/9 |
| q80 | 6/9 |
| 1280 px, q85 | 8/9 |

Findings: (1) the three-chicken photo kept all 3 chickens (IoU 0.93-0.94) at q92, q88 and at 1280 px, and **lost one at q85 and q80**; (2) the two hardest photos (six-chicken, five top-down) are unstable under *any* re-encode, including q92: their detections sit at the confidence threshold, so any pixel change flips them, which is the recall problem already documented, not compression damage; (3) 1280 px preserved counts better than low quality, so for these photos resolution reduction is less harmful than quality reduction.

**Decision from this data:** quality floor **0.88** (q0.85/0.80 removed from the ladder); quality is never pushed lower, resolution is reduced instead. Typical oversize photos finish on attempt 1 at q0.92. The benchmark cannot show that q0.92 is lossless for detection: on the two hard photos the count changed at q0.92 as well, in both directions (six-chicken 2 → 3, five-topdown 2 → 1). A larger set with independent references is needed to claim more.

## 4. Coordinate transform audit

Box coordinates are returned in the **analysed image's** pixel space and the frontend scales by the returned `image_width/height` (the benchmark matched by image fractions across 1440×1920, 960×1280 and 2560-wide variants with consistent IoU 0.72-0.94, which confirms boxes track the picture regardless of what the client sent). EXIF rotation is applied once on the client and again harmlessly on the server (the re-encoded file carries no orientation tag), and orientation was verified by pixel colour. I did not build a new central transform class; no inconsistent path was found.

## 5. Secondary vision

Unchanged: dedicated quota, off by default, **no live request was made**. No live evaluation is proposed without authorization (provider, model, request count, budget, photos, objective to be reported first).

## 6. Depth-aware weight (Part C)

**Audit (measured).**
- Depth Anything V2 Small INT8 ONNX (27 MB) exists, off by default (`DEPTH_ESTIMATION_ENABLED=false`).
- Output is relative **inverse** depth, normalised per image: nearer reads higher. Verified on two real photos (nearest object ~0.65-0.80 vs background 0.03-0.13).
- **One inference per scan** is shared by all chickens (`enrich.py`; confirmed: 1 call for a 3-chicken photo). Per-chicken statistics come from each chicken's own segmentation mask (median, p10-p90 spread, std, gradient, axial trend).
- Cost (this laptop, CPU): about +0.3 s per scan, model ~27 MB on disk, ~+130 MB resident while loaded (released after each photo unless `DEPTH_KEEP_LOADED`). The measured peak-RSS difference in `scripts/evaluate_depth_context.py` (+0-9 MB) is understated because the model had already been loaded earlier in the same process; use the +130 MB figure for Render planning.
- Real result (three-chicken photo): relative depths 0.397 / 0.375 / 0.324, silhouette shares 0.023 / 0.020 / 0.020, **no ambiguous pair** (gaps below the 0.15 noise floor). On the two top-down photos the segmentation outlines are not "reliable", so the diagnostic correctly reports no depth context rather than guessing.

**Does depth influence weight?** No. It is diagnostic only: an `ambiguous_pairs` diagnostic (similar silhouette ratio ≥ 0.80 with relative-depth gap ≥ 0.15; both thresholds are engineering choices, not fitted) with `adjusts_weight: false`, plus an off-by-default one-sentence note to the visual model (`SCAN_DEPTH_CONTEXT_NOTES`). No regression coefficient, constant or multiplier uses depth.

**The panel's question** (two chickens, same apparent size, different distances, different weights): one photo cannot separate them. Apparent size ∝ physical size / distance, and relative depth has an unknown scale and offset per photo, so it gives ordering, not metres. Converting it to a distance, or multiplying a weight by it, would be an invented formula, and was not done. A farther bird is not assumed heavier.

**Scale-dependent vs scale-independent features.** Scale-independent: length-to-width ratio, solidity, posture. Scale-dependent: pixel area, mask fraction, length in pixels. Centimetres exist only with a calibration marker, and that applies to the marker's surface only.

**Feature flags.** I did not create `DEPTH_AWARE_WEIGHT_ENABLED` or `PERSPECTIVE_COMPENSATION_ENABLED`, because no numerical correction exists to switch. Existing flags: `DEPTH_ESTIMATION_ENABLED` (compute depth, default off), `DEPTH_INPUT_SIZE`, `DEPTH_THREADS`, `DEPTH_KEEP_LOADED`, `SCAN_DEPTH_CONTEXT_NOTES` (default off). **Rollback:** unset/false these (all already default false). Weight-source priority (measured > calibrated regression > AI estimate > experimental) is unchanged.

**Distance validation protocol (not run; blocker).** Needs real scale-weighed chickens and controlled photos, which do not exist in the project. Protocol: weigh each chicken; photograph at 0.5 / 1 / 1.5 / 2 m, with a lighter bird near and a heavier bird far, then swapped; two angles; repeated captures; two phones. Report MAE, RMSE, MAPE, signed bias, same-chicken spread across distances, and the share of ambiguous pairs whose weight *ordering* is right; compare depth off vs on. Nothing may be claimed solved without it. No ground truth was invented.

## 7. Resources and Render

Client work (decode + encode) happens in the browser worker, not on the server; the server now receives ≤ 8 MiB photos, so server RSS per request falls for oversized phones. Backend analysis time on this laptop (CPU, mock providers): ~2.2-2.8 s for 1440×1920, 5.8 s for the 3072×4096 original, 2.2-2.4 s after client downsizing to 2560 px (the server downscales to 1920 anyway). No extra AI request is introduced by any of this.

## 8. Tests and verification

| Check | Result |
|---|---|
| Backend full suite | 1448 passed |
| New backend tests (`test_upload_limits.py`) | 8 passed |
| Frontend `npm test` | 138 passed (14 new for planning/preparation) |
| `oxlint` | clean (existing warnings only) |
| `vite build` | OK (after removing my temporary 30 MB test images, which the PWA precache had rejected) |
| Real Chrome (headless, desktop), worker path | passed (table above) |
| Desktop Edge, Android Chrome, iOS Safari, real HEIC, real low-end phone | **not tested** (no devices); logic is feature-detected (Worker/OffscreenCanvas fallback to main thread) |
| Full browser → DB → history end-to-end | **not run** (isolated local MySQL not running; use `scripts/local_dev/local_server.py --mode mock` and `e2e_scan.py`) |

## 9. Limitations

- Benchmark references are by eye and not independent; counts on the hardest photos are unstable under any pixel change.
- Quality-versus-detection evidence comes from three annotated and nine unannotated photos, simulated with Pillow, not the browser's encoder.
- Per-pair depth ambiguity thresholds are not data-fitted.
- No weight accuracy claim: no measured weights exist.

## 10. Local test steps

1. `python scripts/local_dev/local_server.py --mode mock`, `npm run dev` in `frontend/`.
2. Upload a 12-20 MB photo: status shows "Optimizing image…", then detection proceeds; no 10 MB error.
3. Upload a renamed text file: "We couldn't prepare this photo. Please try another image."
4. Offline checks: `python scripts/evaluate_compression_detection.py`, `python scripts/evaluate_depth_context.py`.

---

# Final integration pass (2026-12-16): defects found, fixes, verification

## Defects found and fixed

| Pri | Defect (root cause) | Fix |
|---|---|---|
| P1 | **Detection route lossy-encoded every photo twice.** `DetectionController` called `convert_to_jpeg` (full resolution, Pillow default q75) and `DetectionService` then called `prepare_image` (q92, 1920 px). The validate route encoded once, so the same photo could get different results by route (measured: six-chicken 2 vs 3, five-topdown 2 vs 3). | The controller and `/api/ai/predict` now only run `check_decodable` (header + pixel budget + structure, no decode, no re-encode). The single lossy encode is `prepare_image`. |
| P1 | **Server decode memory not bounded.** A 60 MP JPEG cost +338 MB RSS in `prepare_image` (+461 MB via `convert_to_jpeg`), which does not fit a small Render instance. | `open_bounded`: pixel budget from the header, JPEG decoded at reduced scale (`draft`, DCT scaling). 60 MP JPEG now +99 MB. Non-JPEG formats (cannot be reduced while decoding) capped at 25 MP (`MAX_PIXELS_FULL_DECODE`, +153 MB measured). JPEG ceiling stays 60 MP. |
| P1 | `/api/ai/predict` accepts an optional file but was outside the size middleware; anonymous callers had their bodies parsed before the 401. | Added to `LIMITED_PATHS`; requests with no cookie/Bearer credentials get 401 before the body is read (the route still validates the token). |
| P2 | Client passed huge-but-small-file PNG/WebP through to a server that now refuses them. | `imagePlan` reason `'pixels'`: non-JPEG above 25 MP is re-encoded in the browser. Optional prediction upload also goes through `prepareUpload`. |
| P2 | Status text: "Analyzing results…", fallback "Working…". | "Analyzing chickens…", fallback "Preparing photo…". |

## Verification (all measured here)

- **Real-browser compression (headless Chrome, worker):** 13.3 MB 6144×8192 phone JPEG → 1.2 MB 1920×2560 in 1.2 s; 11.3 MB multi-chicken → ~1.5 MB. Three-chicken photo through the real browser encoder at q0.92 / 0.90 / 0.88: 3 chickens each time (original: 3). The two hard photos are 450-500 KB, so the client never re-encodes them (pass-through ≤ 6 MiB); forced re-encode changes their counts in both directions because their detections sit at the confidence threshold (not a compression regression).
- **Real UI end-to-end** (Vite + local mock backend + isolated MySQL; Chrome driven over CDP, desktop 1280 and a 390 px **emulated** phone viewport, not a real device): login → scan → 11.3 MB photo. Status sequence "Preparing photo" → "Optimizing image" (0.6-0.7 s) → "Detecting chickens" → "Analyzing chickens" → "3 chickens scanned, Saved to history". All CORS preflights 200; no 10 MB error; boxes aligned on the three chickens at both widths.
- **API end-to-end** (`scripts/local_dev/e2e_scan.py`, browser-optimized three-chicken photo): 22/22 checks (count 3, boxes inside image, one result per chicken with stable ids, totals consistent, reload/summary/history match, recovered chicken persisted and marked). The raw 13.2 MB phone photo sent straight to the API returns 413 (the original failure, now caught early; the browser never sends it).
- **Equipment-only photos:** rejected with "No chicken found" (400), nothing saved. **Corrupt data:** 400.
- **Consecutive scans with depth on** (9 scans, 3 photos): resting RSS stable 198-224 MB (no growth), peak 238-261 MB without a segmentation-eligible chicken, **422 MB** peak on the three-chicken photo (segmentation + depth). Time 3-4 s typical, ~10-12 s with segmentation + depth on this laptop.
- **Tests:** backend full suite (see report), frontend 138/138, lint clean, build OK.

## Known limitations found in this pass

- **Provider outage blocks multi-candidate scenes.** When the vision provider cannot be reached, YOLO boxes the local classifier cannot *verify* stay UNCERTAIN (the local classifier never rejects, by design), and the scan returns "Unable to verify all chickens. Please scan again." Example: a clear single chicken with two white jugs boxed at 0.90/0.73 YOLO confidence (classifier scores ~1e-5). Safe (no invented or lost chickens, no endless loading) but it means a vision outage can stop scans in cluttered scenes. Not changed: letting the local classifier reject needs a measured false-reject rate on real chickens.
- Mock mode returns no weights, so weight/fat/oil end-to-end values are not exercised there (covered by the unit suites).
- A 108 MP phone photo (above 60 MP) is refused with a plain message; most phones output 12-50 MP by default.
- The measured 422 MB peak is the whole-process figure on a laptop; a 512 MB Render instance has little headroom. Keep `DEPTH_ESTIMATION_ENABLED` off there unless the instance has ≥ 1 GB.
- Live secondary vision (OpenRouter) was **not** exercised: no live request was made. Configured models (`nvidia/nemotron-3.5-super-vl:free`, `google/gemma-4-31b-it:free`) are named as image-capable but unverified live.

## Environment variables (all existing; none invented)

Normal scanning: nothing beyond the current `.env`.
Secondary OpenRouter vision (default off): `SECONDARY_VISION_ENABLED=true`, `SECONDARY_VISION_PROVIDER=openrouter`, `SECONDARY_VISION_API_KEY` (or `OPENROUTER_VISION_API_KEY`), `SECONDARY_VISION_MODEL` (blank uses the first `OPENROUTER_VISION_MODEL`), `SECONDARY_VISION_MODE=adaptive`, `SECONDARY_VISION_MAX_CALLS_PER_SCAN=1`, `SECONDARY_VISION_DAILY_BUDGET=40`, `SECONDARY_VISION_TIMEOUT_SECONDS=20`.
Optional depth (default off): `DEPTH_ESTIMATION_ENABLED=true`, `DEPTH_INPUT_SIZE=252`, `DEPTH_THREADS=1`, `DEPTH_KEEP_LOADED=false`; experimental context sentence: `SCAN_DEPTH_CONTEXT_NOTES=true`.
