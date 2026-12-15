# Release notes: Render environment, resources and licences (2026-12-15)

No value is recorded here. Set values in the Render dashboard; never commit them.

## Environment variables (names only)
**Required to boot:** `JWT_SECRET`, `SECRET_KEY`, `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `DB_SSL_CA`, `ALLOWED_ORIGINS`, `FRONTEND_URL`.
**Vision / AI (at least one vision provider is needed for group verification):** `GEMINI_API_KEY` (primary), `OPENROUTER_API_KEY` (fallback; verified working locally), optional `OPENROUTER_VISION_API_KEY`, `OPENROUTER_VISION_MODELS`, `GROQ_API_KEY`, `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID` (+ `CLOUDFLARE_MODEL`).
**Storage / mail:** `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`, `BREVO_API_KEY`, `BREVO_SENDER_EMAIL`, `BREVO_SENDER_NAME`, `FEEDBACK_TO_EMAIL`, `ABSTRACT_API_KEY`, `APP_ENV`.
**Behaviour switches (defaults shown are the code defaults):**

| Variable | Default | Effect |
|---|---|---|
| `SCAN_OBJECT_VALIDATION` | on | per-candidate chicken verification (rollback: `false`) |
| `SCAN_ALLOW_LEGACY_VISUAL_WEIGHT` | `true` | unvalidated visual weight estimate; `false` also disables the weight-omission retry |
| `SCAN_MIN_FRAMING_SIDE_PX` | disabled | optional pixel-based framing waiver (e.g. `224`); unvalidated, keep off |
| `ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION` | `true` | 0.8-3.4 kg experimental fat/oil extrapolation (authorised 2026-12-15); `false` restores the 1.6-2.5 kg range |
| `FAT_OIL_ESTIMATION_ENABLED` | `true` | fat and oil regression |
| `CROP_MAX_PIXELS` | `768` | cap on crops sent to vision |
| `AI_MAX_PARALLEL` | `3` | concurrent vision chunks (use `1`-`2` on a small instance) |
| `VALIDATION_MAX_CONCURRENT` | `1` | concurrent scan validations |
| `SCAN_ONNX_THREADS` | `1` | ONNX threads |
| `SCAN_SEGMENTATION`, `DEPTH_ESTIMATION_ENABLED`, `DUAL_VISION_ENABLED` | on / off / off | optional heavy stages |

A real OS/Render variable overrides `.env`. A copy-pasted dashboard export contains secrets: rotate anything that was exposed.

## Resources (measured locally, not on Render)
See `docs/assessment/resources.json` (filled by `scripts/benchmark_assessment_coverage.py` runs and the RSS probe). The validator benchmark measured peak RSS about 161 MB for detection plus validation. Render's free instance has 512 MB: keep `VALIDATION_MAX_CONCURRENT=1`, segmentation and depth off if memory is tight, and treat group scans (about 1.35 vision requests each, p95 about 9 s) as the latency-sensitive path. **Not measured:** Render cold start and real free-tier request timeouts.

## Licences
* **GEL** Broiler Chicken v8: CC BY 4.0 (self-declared on Roboflow Universe). Attribute the University of Agricultural, Forest and Food Sciences HAFL, Switzerland, in any model card. Not independently verified.
* **PIO**: CC BY 4.0 (see `PIO_DATASET_AUDIT.md`).
* **Ultralytics YOLOv8** code and `yolov8n.pt`: AGPL-3.0. Weights derived from it carry AGPL-3.0 obligations (or need an Ultralytics enterprise licence). Decide before distributing any V2 weights.
* **Third-party vision providers** (Gemini, OpenRouter free models): images are sent to them for verification and estimation. Free tiers may retain or use inputs to improve products; confirm the current terms and tell farmers. Private photos are never committed.
* **Scientific status:** weights are unvalidated visual estimates; fat and oil use an experimental regression fitted to five research chickens (supported range 1.6-2.5 kg). Nothing here is independently validated against physical measurements.
