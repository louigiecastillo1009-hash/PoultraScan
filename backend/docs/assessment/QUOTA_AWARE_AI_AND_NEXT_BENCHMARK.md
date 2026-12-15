# Quota-aware AI layer and the next live benchmark (2026-12-15)

## What was wrong
Gemini (per model, per day) and OpenRouter (`free-models-per-day`, per account) ran out. `utils/chicken_verifier._ask_models`, `utils/health_observation._observe_gemini` and `utils/openrouter_vision.observe_batch_openrouter` looped over models with no memory, so one exhausted scan produced 100+ doomed requests (131 per model in one benchmark). Every 429 was also classified the same way, so a per-minute limit and a daily cap could not be told apart. This was a resource limit, not an authentication failure.

## What changed (no new keys, no paid services)
* `ai/resilience.py`: `classify()` separates `rate_limit` (temporary; honours the retry delay; exponential back-off 30 s up to 300 s) from `quota_daily` (circuit open about an hour, then ONE probe request; never retried per scan), `auth`/`payment` (6 h), `model_unavailable` (24 h), `transient`. Gemini quota is scoped per model, OpenRouter per account. Error text is used for the decision only and is never logged or stored.
* `CircuitBreaker` (closed, open, half-open, single probe) is now consulted by the three direct call sites and by `ai/orchestrator.py`, and it counts requests, successes, failures by kind and calls refused by the circuit (`/api/ai/status` → `circuits`).
* `SingleFlight`: identical concurrent object-validation questions are asked once.
* `ai/providers.py` now returns `quota_daily` for a 429 body naming a daily cap, so the orchestrator applies its long cooldown.
* Fallback is automatic: an open circuit skips that model and the next eligible provider/model is tried. Per-scan budgets and bounded retries are unchanged.
* **Safeguards untouched:** when every circuit is open the callers get "no answer" and keep their fail-safe results (candidates stay UNCERTAIN, weights unavailable). Nothing is estimated or verified without a provider.

## Benchmark harness (`scripts/benchmark_assessment_coverage.py`)
`--dry-run` (plan plus request estimate), `--simulate` (mocked providers, whole pipeline offline; wiring check only), `--per-size N` / `--sizes` (stratified, deterministic), `--max-requests`, `--resume`, `--stop-after-disrupted`, `--repeat` (live only). Results are appended per photo to `coverage_live.jsonl` or `coverage_simulated.jsonl` (never mixed) and flushed, so a quota stop keeps everything completed. The run stops itself on request budget, when every provider is quota-exhausted, or after consecutive disrupted photos. A photo during which any provider answered quota/rate-limit/auth/outage is flagged `provider_disruption` and excluded from the coverage table; it is listed under `operational`. Simulated run verified end to end offline; no live run happened.

## Next live benchmark (after quotas reset), in order
1. `python scripts/check_ai_providers.py` (one minimal call per provider; confirms availability first).
2. `python scripts/benchmark_assessment_coverage.py --dry-run --per-size 2` (about 22 requests estimated for 7 photos).
3. Small pass: `python scripts/benchmark_assessment_coverage.py --per-size 1 --max-requests 25`. Read the JSONL: verify verified counts, reasons and requests per scan before expanding.
4. Expand: `--per-size 2 --resume --max-requests 60`, then `--per-size 4 --resume`; add `--repeat` only for the last pass.
5. Report separately: provider availability / disrupted photos, and coverage (verified chickens, weight/fat/oil/complete %, failure reasons, requests per scan, latency).

Coverage is not accuracy. Weights are unvalidated visual estimates; independent physical measurements are still required.

## Needs restored API quota
Full validator rerun of the refined scene-depiction guard; coverage benchmark (live, with `--repeat`); decision on `SCAN_VISUAL_WEIGHT_MIN_CROP_PX`; live check that half-open probing recovers after a real reset.
