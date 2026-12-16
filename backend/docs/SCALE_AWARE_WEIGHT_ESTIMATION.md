# Scale-aware weight estimation: perspective ambiguity, depth, morphology, calibration

Date: 2026-12-16. Companion to `ASSESSMENT_COMPLETENESS_EVALUATION.md` (root causes, regression, coverage, tests, rollback).

**Bottom line.** The panel's question is a real limitation and this work does **not** solve it. Apparent size and relative depth cannot establish a chicken's absolute size or weight. What was added is honest bookkeeping: the scan now *detects and says* when two chickens look alike in size but sit at different relative depths, and it does not adjust any weight for that. No accuracy improvement was measured, because no scale-weighed chickens or controlled photographs exist.

## 1. Audit (what is actually functional)

| Question | Finding |
|---|---|
| Was Depth Anything V2 already contributing to weight? | **No.** It is off by default (`DEPTH_ESTIMATION_ENABLED=false`). When on, per-chicken depth features are computed (`scan_cv/enrich.py`: one inference per photo, one mask per chicken) and reach the vision model only as a *sentence* in that chicken's note (`weight_evidence.depth_note`: "relative depth (not centimetres, not thickness)..."). No regression and no weight formula uses depth. |
| Was perspective compensation implemented? | **No.** The vision instructions say not to infer weight from pixel area, crop occupancy or camera distance (`utils/scan_estimation.py`). That is a prompt rule, not a computation. |
| Model | `models/depth/depth_anything_v2_small_int8.onnx`, input size 252 (`DEPTH_INPUT_SIZE`, multiple of 14), output a relative **inverse** depth map normalised to 0-1 per image ("larger = nearer"), resampled to the photo size (1280 x 1280 in my run). Not metric. |
| Cost (measured on this laptop, CPU) | First call including model load 866 ms; steady 384 ms; process memory +129 MB while loaded, about 83 MB after `release()` (the app releases it after each photo unless `DEPTH_KEEP_LOADED`). On a small server this is meaningful, which is why it stays off. |
| Does the vision request get the original scene? | The batched observation takes **crops** plus software-measured notes; the scene is not sent. Each crop is judged alone. |
| Per-chicken evidence available when depth is on | `median_relative_depth`, `relative_depth_spread`, `relative_depth_std`, `foreground_background_separation`, gradient, axial trend, mask pixels, and `mask_area_fraction`, `oriented_length_px`, `oriented_width_px`, `length_to_width`, `solidity`, `touches_edge` from the segmentation. Pixels and ratios only. |
| Calibration | Optional ArUco support exists in `scan_cv/calibration.py` (marker id allow-list `SCAN_MARKER_IDS`, size and skew checks). A detected marker yields a scale for *the marker's surface only*; the prompt note says "approximate", and the new perspective notes repeat that it is not the scale of every chicken. Never required. |

## 2. Why the panel's scenario cannot be resolved from one photo

Apparent size is roughly (physical size) x (focal length) / (distance). A smaller chicken near the camera and a larger one farther away produce the same silhouette. Relative inverse depth is defined only up to an unknown scale and offset *per photo*, so it can say which bird is nearer, not by how many centimetres, and it cannot be compared across photos. The simple projection relationship (physical = pixels x metric depth / focal length in pixels) needs metric depth and camera intrinsics; the app has neither (no intrinsics, and the depth is relative). **It was therefore not implemented, and relative depth was not converted to distance.** Multiplying a weight by relative depth would be an unsupported formula and was not done. A farther bird is also never assumed heavier.

## 3. What was implemented: perspective evidence (diagnostic)

`services/perspective_evidence.py`, called once per scan, wrapped so it cannot break a scan:
- Per chicken: silhouette share, relative depth (valid only if the outline is reliable and depth is available), depth spread, edge contact, marker presence. Depth is read **per chicken** from that chicken's own mask, never one scene value.
- Ambiguous pair: silhouette share ratio at least 0.80 *and* relative-depth gap at least 0.15 (depth-map noise floor on the photo's own 0-1 scale; both numbers are conservative engineering thresholds, not fitted to data).
- Output: `adjusts_weight: false`, `metric_depth: false`, the nearest-to-farthest ordering, the pairs, plain-language notes, and limitation codes. Chickens in a pair get a short "Camera view" note in Show More; the weights themselves are unchanged.
- Excluded rather than guessed: unreliable outlines, missing depth.
- Because depth is off by default, in a default deployment this module sees no depth and reports no pairs. That is the correct, honest behaviour; enabling `DEPTH_ESTIMATION_ENABLED=true` turns the context on at the cost above.

## 4. Body morphology and posture

The existing segmentation features (above) are reused. Pixel measures are kept apart from ratios and from calibrated centimetres; centimetres appear only when a marker gave that photo a scale. Nothing converts pixels to centimetres without one. I did not add new morphology extractors: breast fullness, torso region, posture classification and pose-quality ranking would need new methods and labelled data to validate, and none was available. Posture limits stay as the existing per-chicken validation statuses and image-quality flags; a chicken with a poor posture remains a verified chicken.

## 5. Weight-source selection and fallbacks

Unchanged and verified: typed weight > verified scale > approved calibrated regression > visual AI estimate (labelled unvalidated) > nothing. No rejected model is used; no constant, group average or distributed weight exists anywhere. Fallbacks that already exist are the provider fallback chain, one batched request for the group, and one selective retry. A fallback result keeps its actual source and method. A buffered clearer-frame fallback and a second look at the chicken were not added (see the completeness document for why).

## 6. Scientific validation protocol (not run)

For the panel's scenario: weigh each chicken on a scale; photograph with a smaller bird near and a larger bird far, then swapped; at 0.75, 1, 1.5 and 2 m (experimental distances, not operating limits); two angles; repeated captures; two phones. Record the scale weight and the app estimate for each chicken. Report mean absolute error, root mean squared error, mean absolute percentage error, mean signed error, same-chicken spread across distances and angles, and the share of ambiguous pairs whose *ordering* of weights is correct. Compare depth-off against depth-on estimates. Do not claim the problem solved unless measured results support it. For fat and oil, compare with the researchers' measured extraction results, never with the regression's own output.

## 7. Defense answers (English, then Taglish)

**Q1. Two chickens of different weight look the same size because of camera distance. How does the system tell them apart?**
EN: It cannot reliably, from one photo; that is a known limit. The system does not use pixel size as weight. When depth is enabled it estimates which chicken is nearer, flags any pair that looks the same size at different depths, and tells the farmer those estimates are approximate. It never adjusts a weight for depth, because relative depth is not a distance. A weighing scale or a marker gives a trustworthy weight or scale, and experiments with scale-weighed chickens are still needed.
Taglish: Hindi po talaga niya kayang tiyakin mula sa isang litrato; limitasyon po iyon. Hindi po sukat ng pixel ang ginagamit na timbang. Kapag naka-on ang depth, tinitingnan niya kung sino ang mas malapit sa camera at sinasabing "approximate" ang timbang kapag magkasinlaki ang itsura pero magkaiba ang layo. Hindi po namin binabago ang timbang base sa depth. Kailangan pa po ng pagsusukat gamit ang timbangan para mapatunayan.

**Q2. The system estimates weight but cannot estimate fat or oil. What happens?**
EN: Fat and oil are computed locally from the weight, so they are produced whenever the weight is inside the supported range: the fitted range 1.6-2.5 kg, or the experimental extrapolation 0.8-3.4 kg, labelled as an estimate that is not validated. Outside that, the chicken keeps its weight and identity, fat and oil are withheld with the reason (no invented number), and the result is marked incomplete.
Taglish: Kapag may timbang, kinukuwenta po ang fat at oil sa mismong computer, kaya hindi na kailangan ng AI. Kung wala sa supported range ang timbang, itatago po ang fat at oil at sasabihin kung bakit; hindi po kami gagawa ng numero.

**Q3. What if the AI provider reaches its daily quota?**
EN: Existing quota handling avoids repeated calls to an exhausted provider and falls back to other configured providers. If none can answer, the chicken is kept with no weight and a "try again later" message, never a default value or a Healthy result. If a weight already exists, fat and oil still compute because they do not use any provider (tested with the network blocked).
Taglish: Kapag naubos ang quota, hindi na po inuulit ang tawag sa provider na iyon at sinusubukan ang iba. Kung wala talaga, nananatili ang manok sa resulta na walang timbang at may mensaheng subukan ulit. Kung may timbang na, tuloy pa rin ang fat at oil.

**Q4. How do you ensure every chicken gets an individual assessment?**
EN: Each verified chicken has a stable database id; assessment, retry and persistence are keyed by it, never by list position, and every chicken is saved in its own transaction savepoint, so one failure cannot remove another. Tests with six chickens and with one missing answer show no chicken dropped and no cross-attachment.
Taglish: May sariling ID po ang bawat manok at hiwalay ang pag-save, kaya hindi nawawala o nahahalo ang resulta kahit may isang pumalpak.

**Q5. How do you validate that estimated weight, fat and oil are accurate?**
EN: Honestly, we have not yet. The weights are unvalidated visual estimates; the fat and oil formulas were fitted to five chickens and are experimental, and the extrapolated range has no measurements. Software tests prove the arithmetic, range handling and independence, not biological accuracy. Validation needs scale-weighed chickens and measured extraction results; the protocol is in section 6.
Taglish: Sa totoo lang, hindi pa po napapatunayan ang accuracy. Limang manok lang ang pinagbatayan ng formula at ang timbang ay tantiya pa lang ng AI. Pinatutunayan lang ng tests na tama ang computation, hindi pa ang aktwal na timbang o langis. Kailangan pa po ng eksperimento gamit ang timbangan.

## 8. Final answers (the twenty questions)

1. Depth contributing to weight: no (off by default; text note only). 2. Perspective compensation: no; now flagged, not corrected. 3. Missing weight: provider omission/outage, framing or quality gating, disabled flag (original photo unavailable). 4-5. Missing fat/oil: the 1.6-2.5 kg range gate (reproduced). 6. Experimental regression disabled: it was off until 2026-12-15; the code default is now on. 7. Available for local testing: yes, by default; `.env` does not override it; the production deployment's environment was not inspected. 8. A valid weight triggers fat and oil: yes, locally, already. 9. With quotas exhausted: yes (tested). 10. Identity retained: yes. 11. Six independent: yes (tested). 12. One chicken fails: the others continue; it is kept and flagged. 13. Recovery methods: existing selective retry and provider fallback; new local fat/oil recovery function (not auto-scheduled). 14. Measured coverage before/after: synthetic only (33.3% to 90.0% on a grid); field coverage not measured. 15. Measured accuracy improvement: none measured. 16. Another trained model: no. 17. Another provider: no. 18. Hardware: no. 19. Unvalidated: all weights, all fat/oil, the extrapolation, perspective thresholds, depth usefulness. 20. Test next: scale-weighed chicken sessions (section 6), the live coverage benchmark with real quota, and a browser run of the new rows.
