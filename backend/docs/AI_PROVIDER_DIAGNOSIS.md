# AI provider authentication diagnosis (2026-12-15)

Reproduce with `python scripts/check_ai_providers.py [--json out.json] [--no-vision]`. It sends tiny text prompts and ONE
synthetic image (green square, red circle, three black dots) and checks the *answer*, so "accepts images" and "understands
images" are reported separately. It never prints, stores or exports a key (`sanitize()` redacts configured values and
key-shaped strings; raw response bodies are dropped from `--json`). Tests: `tests/test_provider_failure_kind.py`.

## Root cause of the 401s
The Chicken Object Validator was **not** mis-authenticating. It uses the same provider chain as the existing chicken checks
(`utils/chicken_verifier._ask_models`: Gemini via `GEMINI_API_KEY`, then OpenRouter via `OPENROUTER_API_KEY`). Both credentials in
the **local** `backend/.env` were dead:

| Credential | Finding |
|---|---|
| Local `GEMINI_API_KEY` | HTTP 401 `UNAUTHENTICATED` / `ACCOUNT_STATE_INVALID`: "The bound service account is deleted or disabled." The key has the newer `AQ.` format, which is bound to a Google Cloud service account; that account no longer exists. The same error came back from the Gemini Developer API and from Vertex AI, so it is the credential, not the endpoint or header. The key on **Render is different** and works; the local file was stale. |
| `OPENROUTER_API_KEY` (identical locally and on Render) | HTTP 401 "User not found." The account behind the key is gone. |

Not causes (checked): variable names, `.env` parsing (CRLF handled, no quotes/whitespace), precedence (no OS or user-level variable
shadows `.env`; `load_dotenv()` does not override, so Render's real environment wins in production), endpoints, and auth headers
(`x-goog-api-key` / `Authorization: Bearer`, the same ones the SDKs send).

## Per-provider results (final state)
| Provider | Env var | Configured | Auth | Text | Vision capability | Actual vision request | HTTP | Sanitized error | Recommended fix |
|---|---|---|---|---|---|---|---|---|---|
| Gemini | `GEMINI_API_KEY` | yes (local now = Render's key) | OK | OK | yes | **OK** on `gemini-2.5-flash`, `gemini-2.5-flash-lite`, `gemini-3-flash-preview` (answered colours + count correctly) | 200 | none (old local key: 401 ACCOUNT_STATE_INVALID) | None needed. Local `.env` was updated to Render's working key. |
| OpenRouter (key 1) | `OPENROUTER_API_KEY` | yes (dead) | **FAIL** | FAIL | n/a | FAIL | 401 | "User not found." | **Replace the value** with a valid OpenRouter key (the app's fallback depends on it). |
| OpenRouter (dedicated vision key) | `OPENROUTER_VISION_API_KEY` | yes | OK (free tier, 0 usage) | OK | yes | `nvidia/nemotron-3.5-super-vl:free` **OK**; `google/gemma-4-31b-it:free` 429 (upstream rate-limited, transient); `inclusionai/ling-3.2-flash:free` **delisted** | 200 / 429 / n/a | "temporarily rate-limited upstream" | Only used by the optional `dual_vision` route (off). See model list below. |
| Groq | `GROQ_API_KEY` | yes | OK | OK (`openai/gpt-oss-20b`) | not configured | not tested | 200 | none | None. No vision model is configured (`GROQ_VISION_MODELS` empty); the validator does not use Groq. |
| Cloudflare Workers AI | `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID` (set on Render, empty in the local `.env`) | yes on Render | OK (a valid, active **user** token) | `llama-3.2-11b-vision-instruct`: **403 code 5016** (licence not accepted); `mistral-small-3.1-24b-instruct`: OK | opt-in (`CLOUDFLARE_VISION_MODEL` empty) | not tested | 403 | "Model Agreement: you must submit the prompt 'agree'" | The account owner must accept Meta's Llama licence once (Cloudflare's documented step) **or** set `CLOUDFLARE_MODEL=@cf/mistralai/mistral-small-3.1-24b-instruct`. The validator does not use Cloudflare. |

## Fallback models (OpenRouter free, image input) checked against the live catalogue
Listed with image input today: `google/gemma-4-31b-it:free`, `google/gemma-4-26b-a4b-it:free`, `nvidia/nemotron-3.5-super-vl:free`,
`nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`, `meta/muse-ember-1.1:free`. **Not listed: `inclusionai/ling-3.2-flash:free`**,
which is still in Render's `OPENROUTER_VISION_MODELS` and in the code defaults (`ai/config.py`, `utils/openrouter_vision.py`); every
request to it is wasted. Suggested env value: `OPENROUTER_VISION_MODELS=google/gemma-4-31b-it:free,nvidia/nemotron-3.5-super-vl:free`.

Reasoning models (`nemotron-3.5-super-vl`, `gemini-3-flash-preview`) spend output tokens thinking. In the diagnostic a small token
budget (80-120) made both look "wrong" even though they answered correctly with room; the validator's own 900-token budget was
exercised separately (Gemini forced to fail, OpenRouter only) and worked.

## What was changed in code (confirmed problems only)
* `ai/providers_errors.failure_kind()` + `utils/chicken_verifier._log_failure()`: a failed provider call now logs *kind + HTTP
  status + which env var to check* (e.g. `auth (HTTP 401) - the provider rejected the credentials, check GEMINI_API_KEY`) instead of
  only `ClientError`. It never logs a response body or credential.
* `scripts/check_ai_providers.py` + tests (above).
* Local `backend/.env` (git-ignored, never committed): `GEMINI_API_KEY` replaced with the working value from Render.
* **Not changed:** the provider chain, the "no silent substitution" rule for the dedicated vision key, object validation (it is
  never bypassed when providers fail), scientific calculations, saving.

## Security note
The Render environment pasted into the chat contained live secrets beyond the AI keys (database password, Brevo, Cloudinary,
Roboflow, JWT/session secrets). Treat them as exposed and rotate them.
