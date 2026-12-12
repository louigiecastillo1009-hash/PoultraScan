# Weight research: pipeline guide and pilot report

Status of every statement is marked **CONFIRMED** (reproducible now), **PRELIMINARY** (real but tiny sample),
**UNAVAILABLE** (could not run), or **FAILED/UNRESOLVED**. Nothing here approves a model.

## 1. How research data now flows
1. A scan finishes -> eligible chickens are collected automatically (`services/research_collection.py`, table `research_samples`).
2. The results screen shows a compact **Regression Data** section: *Reject / Accept*. No typing, no downloads.
3. The database is the source of truth. `approved_research.csv` is generated from it: **review = ACCEPTED and eligibility = ELIGIBLE**.
4. Label = a reliably read scale display (or a weight the farmer typed). AI estimates (Gemini/OpenRouter/regression) are never labels; they are stored in `ai_estimate_kg` for comparison only.
5. Nothing retrains or activates a model automatically.

### Local sync (your computer; Render cannot write into your repo)
```
# backend/.env: POULTRY_API_URL=https://<your-backend>   POULTRY_SYNC_TOKEN=<session token of the account that owns the scans>
python scripts/sync_research_dataset.py                    # fetch -> datasets/chicken_weight/research/approved_research.csv
python scripts/sync_research_dataset.py --historical       # also list earlier photos as PENDING candidates
python scripts/sync_research_dataset.py --db --user-id 1   # alternative: read the database directly
python scripts/sync_research_dataset.py --watch 900        # optional repeat while this PC is on
```
### Controlled evaluation / training input
```
python scripts/benchmark_weight_models.py --accepted-csv datasets/chicken_weight/research/approved_research.csv
python scripts/benchmark_weight_models.py --live        # also tries AI providers; unavailable ones are reported as UNAVAILABLE
python scripts/evaluate_weight_regression.py
```
### Rollback
Frontend: restore `ResultsView.jsx`/`apiClient.js` from git. Backend: `alembic downgrade b4e7d2a9c1f6` drops only the two research tables; scans, weights, health, oil and Market Readiness are untouched. The hook in `ai_prediction_service.predict` is wrapped in try/except.

## 2. Provider outages (investigated)
| Provider | Finding | Status |
|---|---|---|
| Gemini | HTTP 401 "bound service account is deleted or disabled" (ACCOUNT_STATE_INVALID). Key present and well-formed; model ids are not the problem. | **FAILED/UNRESOLVED** - the key must be replaced by its owner |
| OpenRouter key 1 | HTTP 401 "User not found" from `/api/v1/key` - the account behind the key no longer exists | **FAILED/UNRESOLVED** - needs a new key; not rotated by me |
| OpenRouter key 2 (vision) | Valid, free tier, usage normal. Works independently of key 1 (separate provider name, separate cooldown, `only=` routing). | **CONFIRMED** |
| Groq | Key valid, but no vision models configured (text only) | CONFIRMED |
| Cloudflare | Token not set | CONFIRMED |

Why key 1 being down did **not** block key-2 verification: it does not - `run_secondary` calls only `openrouter_vision`. What *is* missing in a live scan is the **primary** read to compare against; with Gemini and key 1 both dead there is nothing to compare, so the result is `SINGLE_VISION`, never "verified".
Bugs found and fixed while investigating: the reasoning model returned an **empty reply at 600 tokens** (it spends ~1.2k tokens thinking) -> new `dual_vision` task with 2500 tokens; the orchestrator's Gemini adapter does not serve images (`unsupported`; images go through `utils/gemini_client`), so the benchmark treats that as UNAVAILABLE.

## 3. The eight questions
Data: 12 unique photos; **5** eligible for evaluation (VERIFIED label + reliable chicken mask). 3 photos have no detection at the production threshold, 1 mask is the farmer's arm, 1 includes the platform, 1 display unreadable. Labels were read by me by eye from enlarged crops and corroborated by the dedicated vision key's digits (or your listed value) - **please verify them**; they are not independent laboratory truth.

1. **Did experimental regression outperform Gemini?** **UNAVAILABLE.** Gemini cannot run, and the 19.49 % figure cannot be reproduced (records unrecoverable). Only against a *mean baseline*: PRELIMINARY - area+aspect 4.8 % MAPE vs mean 37.7 % (n=5); with one more bird (n=6) it is 10.4 %. That instability is itself the finding.
2. **Which features helped?** PRELIMINARY (n=5-6). Mask area ~15-17 % MAPE alone; area + aspect best (4.8-10.4 %). Aspect alone and mask length alone were no better than the mean. Area depends on camera distance, which is uncontrolled - it may be partly measuring distance.
3. **Did Depth Anything V2 help?** **No evidence of benefit.** Area+depth ridge 16.3 % vs area ridge 16.8 %; unregularised area+depth had a 164 % worst error. Memory/latency benchmarked locally only (~+83 MB, ~2 s/photo); not tested on Render.
4. **Did camera angle reduce reliability?** **PRELIMINARY / not measurable statistically** (angle is not recorded; n tiny). Observation: the detector found no chicken in 3 of 12 oblique/close photos where only legs or a partial body were visible, and one frame was dominated by a hand.
5. **Can reference-object calibration improve this dataset?** **UNAVAILABLE for markers** (no photo contains one). An experimental "scale LCD as ruler" feature did worse (ref_area 25-31 %, ref_length 189-308 %) and cannot exist in scale-free scans. Not helpful here.
6. **Did secondary vision improve reliability?** **PRELIMINARY, weak.** On 12 display crops it returned valid output for 7; its digits matched my reading on 6 of 7 scored, but it dropped or misplaced the decimal point on every value (1962, 1358, 10.92, 16.1, 12.0), and 5 replies were invalid. Useful only as a digit cross-check; it cannot confirm decimals, and my reading is not independent. Live in-scan comparison against Gemini: **UNAVAILABLE**.
7. **Suitable for production?** **No.** Candidate only (kept, not activated).
8. **Evidence required before approval:** (a) a working primary provider or an agreed comparison baseline; (b) at least several dozen independently weighed birds, ideally with a fixed camera distance or a calibration marker; (c) bird identity recorded so photos of one bird stay in one validation group; (d) held-out/grouped validation with a pre-set pass threshold (e.g. MAPE and worst-case error); (e) comparison against the mean baseline and the recorded AI estimate on the same birds; (f) a Render memory/latency test; (g) human-confirmed labels.

## 4. Remaining limitations
Marker size is inconsistent in the docs (5 cm in code vs 10 cm card) - confirm. Landmarks are blocked (no pretrained chicken pose model). The depth model file is uncommitted. The frontend Accept/Reject UI was built and compiles (vite build) but has no automated browser test and was not exercised on a phone/PWA. The scan hook that auto-collects after `predict` is covered by service tests, not an end-to-end scan (DB credentials are denied locally).
