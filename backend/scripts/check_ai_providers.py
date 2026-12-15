"""Live, KEY-SAFE diagnosis of every configured AI provider: credentials, authentication, text, and real image understanding.

    python scripts/check_ai_providers.py [--json out.json] [--no-vision]

What it sends: tiny text prompts and ONE synthetic generated image (a green square, a red circle, three black dots).
No user photo is ever used. Vision is verified by the ANSWER (the model must report the right colours and count), not
merely by the request being accepted, so "accepts images" and "understands images" are reported separately.

Key safety: key values are never printed or written. Every message is passed through `sanitize()`, which replaces the
exact configured key values and anything shaped like a key. It is the same environment loading as the application
(`load_dotenv()` without override, so a real OS environment variable would win exactly as it does in production).

Failure classes (what to do differs for each):
  auth          401/403, "User not found", "API key not valid", bound service account disabled -> replace the key
  license       403 "Model Agreement" (Cloudflare 5016)                                         -> the account owner must accept the model licence once
  payment       402                                                                           -> provider needs credit
  quota         429 / RESOURCE_EXHAUSTED mentioning a daily / per-day / quota limit            -> wait or raise the limit
  rate_limit    other 429                                                                     -> retry later
  model         404 / 410 / "no endpoints" / deprecated / not a valid model                   -> change the model id
  input         400 about image / modality                                                    -> model cannot take images
  outage        5xx, timeout, connection error                                                -> provider down, retry
  wrong_answer  200 but the model did not describe the image correctly                        -> not a usable vision model
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import httpx
from dotenv import load_dotenv

load_dotenv()

KEY_VARS = ("GEMINI_API_KEY", "GOOGLE_API_KEY", "OPENROUTER_API_KEY", "OPENROUTER_VISION_API_KEY", "GROQ_API_KEY",
            "CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID")
_KEY_SHAPES = re.compile(r"(AIza|AQ\.|sk-or-v1-|gsk_|cfut_|sk-)[A-Za-z0-9_\-\.]{8,}")
QUESTION = ('Look at the image. Reply with JSON only, no other text: '
            '{"circle_color": "<color of the circle>", "square_color": "<color of the square>", "black_dots": <number of small black dots>}')
TEXT_PROMPT = "Reply with the single word: ok"
TIMEOUT = 60.0
VISION_TOKENS = 1500   # reasoning models (gemini-3-*, nemotron) spend output tokens thinking; 80-120 gave false "wrong answer"


def sanitize(text, limit: int = 170) -> str:
    out = str(text)
    for name in KEY_VARS:
        value = os.environ.get(name)
        if value and len(value) > 6:
            out = out.replace(value, f"<{name}>")
    out = _KEY_SHAPES.sub("<redacted-key>", out)
    return re.sub(r"\s+", " ", out).strip()[:limit]


def test_image() -> bytes:
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (320, 240), "white")
    d = ImageDraw.Draw(img)
    d.rectangle((20, 40, 140, 160), fill=(0, 170, 0))                  # green square, left
    d.ellipse((180, 40, 300, 160), fill=(220, 0, 0))                   # red circle, right
    for x in (60, 160, 260):
        d.ellipse((x, 190, x + 18, 208), fill="black")                 # three black dots
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def vision_answer_ok(text: str) -> bool:
    match = re.search(r"\{.*\}", text or "", re.S)
    try:
        data = json.loads(match.group(0)) if match else {}
        return (str(data.get("circle_color", "")).lower().strip() == "red"
                and str(data.get("square_color", "")).lower().strip() == "green"
                and int(data.get("black_dots", -1)) == 3)
    except (ValueError, TypeError):
        return False


def classify(status: int | None, message: str, exc: Exception | None = None) -> str:
    low = (message or "").lower()
    if exc is not None and status is None:
        return "outage"
    if "model agreement" in low or "must submit the prompt 'agree'" in low:
        return "license"
    if status in (401, 403) or "user not found" in low or "api key not valid" in low or "service account" in low:
        return "auth"
    if status == 402 or "insufficient credit" in low or "payment" in low:
        return "payment"
    if status == 429 or "resource_exhausted" in low or "quota" in low:
        quota = any(w in low for w in ("per day", "daily", "per-day", "quota", "free-models-per-day"))
        return "quota" if quota else "rate_limit"
    if status in (404, 410) or any(w in low for w in ("no endpoints found", "not a valid model", "deprecated", "model not found")):
        return "model"
    if status == 400 and any(w in low for w in ("image", "modal", "vision", "multimodal")):
        return "input"
    if status is not None and status >= 500:
        return "outage"
    return "error" if status and status >= 400 else "ok"


def error_message(response: httpx.Response) -> str:
    try:
        body = response.json()
        err = body.get("error", body) if isinstance(body, dict) else body
        if isinstance(body, dict) and isinstance(body.get("errors"), list) and body["errors"]:
            return sanitize(" ".join(f'{e.get("code", "")} {e.get("message", "")}' for e in body["errors"] if isinstance(e, dict)))
        if isinstance(err, dict):
            reason = ",".join(str(d.get("reason", "")) for d in (err.get("details") or []) if isinstance(d, dict) and d.get("reason"))
            text = f'{err.get("status", "")} {reason} {err.get("message", "")}'
            raw = (err.get("metadata") or {}).get("raw") if isinstance(err.get("metadata"), dict) else None
            return sanitize(f"{text} {raw or ''}")
        return sanitize(err)
    except ValueError:
        return sanitize(response.text)


class Row(dict):
    pass


def call(label: str, fn) -> dict:
    """Run one HTTP exchange; return {status, kind, message, seconds, text}. Never raises, never leaks."""
    started = time.monotonic()
    try:
        response = fn()
    except Exception as exc:  # noqa: BLE001 - a diagnostic reports, never raises
        return {"label": label, "status": None, "kind": classify(None, str(exc), exc), "message": sanitize(f"{type(exc).__name__}: {exc}"),
                "seconds": round(time.monotonic() - started, 2), "text": ""}
    status = response.status_code
    if status >= 400:
        message = error_message(response)
        return {"label": label, "status": status, "kind": classify(status, message), "message": message,
                "seconds": round(time.monotonic() - started, 2), "text": ""}
    return {"label": label, "status": status, "kind": "ok", "message": "", "seconds": round(time.monotonic() - started, 2),
            "text": response.text}


# ---------------------------------------------------------------- provider adapters
def _openai_chat(client: httpx.Client, url: str, key: str, model: str, image: bytes | None, prompt: str, max_tokens: int):
    content = [{"type": "text", "text": prompt}]
    if image is not None:
        content.append({"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(image).decode()}})
    return lambda: client.post(url, headers={"Authorization": f"Bearer {key}"},
                               json={"model": model, "max_tokens": max_tokens, "temperature": 0,
                                     "messages": [{"role": "user", "content": content if image is not None else prompt}]})


def _openai_text(result: dict) -> str:
    try:
        return json.loads(result["text"])["choices"][0]["message"]["content"] or ""
    except (ValueError, KeyError, IndexError, TypeError):
        return ""


def _gemini_call(client: httpx.Client, key: str, model: str, image: bytes | None, prompt: str, max_tokens: int):
    parts = [{"text": prompt}]
    if image is not None:
        parts.insert(0, {"inline_data": {"mime_type": "image/png", "data": base64.b64encode(image).decode()}})
    return lambda: client.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                               headers={"x-goog-api-key": key},
                               json={"contents": [{"parts": parts}], "generationConfig": {"maxOutputTokens": max_tokens, "temperature": 0}})


def _gemini_text(result: dict) -> str:
    try:
        parts = json.loads(result["text"])["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts)
    except (ValueError, KeyError, IndexError, TypeError):
        return ""


def evaluate_vision(result: dict, text_of) -> dict:
    if result["kind"] == "ok":
        answer = text_of(result)
        if not vision_answer_ok(answer):
            result = {**result, "kind": "wrong_answer", "message": "request accepted but the image was not described correctly"}
    return result


def run(do_vision: bool = True) -> list[dict]:
    image = test_image()
    report: list[dict] = []

    def provider(name, env, configured, auth=None, text=None, vision=None, models_note=None):
        report.append({"provider": name, "env": env, "configured": configured, "auth": auth, "text": text,
                       "vision": vision or [], "note": models_note})

    with httpx.Client(timeout=TIMEOUT) as c:
        # ------------------------------------------------ Gemini (the app's primary vision provider)
        key = os.environ.get("GEMINI_API_KEY", "").strip()
        if key:
            auth = call("auth: list models", lambda: c.get("https://generativelanguage.googleapis.com/v1beta/models?pageSize=1",
                                                          headers={"x-goog-api-key": key}))
            models = ("gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-3-flash-preview")
            text = call("text gemini-2.5-flash", _gemini_call(c, key, models[0], None, TEXT_PROMPT, 8))
            vision = [evaluate_vision(call(f"vision {m}", _gemini_call(c, key, m, image, QUESTION, VISION_TOKENS)), _gemini_text)
                      for m in models] if do_vision else []
            note = ("Key format AQ.* is a service-account-bound key" if key.startswith("AQ.") else None)
            provider("gemini", "GEMINI_API_KEY", True, auth, text, vision, note)
        else:
            provider("gemini", "GEMINI_API_KEY", False)

        # ------------------------------------------------ OpenRouter, both keys
        try:
            catalogue = {m["id"]: m for m in c.get("https://openrouter.ai/api/v1/models").json().get("data", [])}
        except Exception:  # noqa: BLE001
            catalogue = {}
        chain = [m.strip() for m in os.environ.get("OPENROUTER_VISION_MODELS", "google/gemma-4-31b-it:free,inclusionai/ling-3.2-flash:free").split(",") if m.strip()]
        dedicated = [m.strip() for m in os.environ.get("OPENROUTER_VISION_MODEL", "").split(",") if m.strip()]
        for name, env, models in (("openrouter", "OPENROUTER_API_KEY", chain),
                                  ("openrouter_vision", "OPENROUTER_VISION_API_KEY", list(dict.fromkeys(dedicated + chain)))):
            key = os.environ.get(env, "").strip()
            if not key:
                provider(name, env, False)
                continue
            auth = call("auth: GET /auth/key", lambda k=key: c.get("https://openrouter.ai/api/v1/auth/key", headers={"Authorization": f"Bearer {k}"}))
            text_model = next((m for m in models if m in catalogue), models[0])
            text = call(f"text {text_model}", _openai_chat(c, "https://openrouter.ai/api/v1/chat/completions", key, text_model, None, TEXT_PROMPT, 8))
            vision, notes = [], []
            for m in models:
                entry = catalogue.get(m)
                if catalogue and entry is None:
                    vision.append({"label": f"vision {m}", "status": None, "kind": "model", "message": "not in the OpenRouter catalogue (delisted or wrong id)", "seconds": 0, "text": ""})
                elif entry is not None and "image" not in (entry["architecture"].get("input_modalities") or []):
                    vision.append({"label": f"vision {m}", "status": None, "kind": "input", "message": "catalogue lists no image input for this model", "seconds": 0, "text": ""})
                elif do_vision:
                    vision.append(evaluate_vision(call(f"vision {m}", _openai_chat(c, "https://openrouter.ai/api/v1/chat/completions", key, m, image, QUESTION, VISION_TOKENS)), _openai_text))
            provider(name, env, True, auth, text, vision, None)

        # ------------------------------------------------ Groq (text; vision only if models are configured)
        key = os.environ.get("GROQ_API_KEY", "").strip()
        if key:
            auth = call("auth: GET /models", lambda: c.get("https://api.groq.com/openai/v1/models", headers={"Authorization": f"Bearer {key}"}))
            text = call("text openai/gpt-oss-20b", _openai_chat(c, "https://api.groq.com/openai/v1/chat/completions", key, "openai/gpt-oss-20b", None, TEXT_PROMPT, 16))
            groq_vision = [m.strip() for m in os.environ.get("GROQ_VISION_MODELS", "").split(",") if m.strip()]
            vision = [evaluate_vision(call(f"vision {m}", _openai_chat(c, "https://api.groq.com/openai/v1/chat/completions", key, m, image, QUESTION, VISION_TOKENS)), _openai_text)
                      for m in groq_vision] if do_vision else []
            provider("groq", "GROQ_API_KEY", True, auth, text, vision, None if groq_vision else "no vision model configured (GROQ_VISION_MODELS empty)")
        else:
            provider("groq", "GROQ_API_KEY", False)

    # ------------------------------------------------ Cloudflare Workers AI (text; vision only when CLOUDFLARE_VISION_MODEL is set)
    token, account = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip(), os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    if token and account:
        base = f"https://api.cloudflare.com/client/v4/accounts/{account}"
        headers = {"Authorization": f"Bearer {token}"}
        text_model = (os.environ.get("CLOUDFLARE_MODEL", "").split(",")[0].strip() or "@cf/meta/llama-3.2-11b-vision-instruct")
        with httpx.Client(timeout=TIMEOUT) as c:
            auth = call("auth: GET /user/tokens/verify", lambda: c.get("https://api.cloudflare.com/client/v4/user/tokens/verify", headers=headers))
            if auth["kind"] != "ok":
                auth = call("auth: GET /accounts/{id}/tokens/verify", lambda: c.get(f"{base}/tokens/verify", headers=headers))
            text = call(f"text {text_model}", lambda: c.post(f"{base}/ai/run/{text_model}", headers=headers,
                                                             json={"messages": [{"role": "user", "content": TEXT_PROMPT}], "max_tokens": 8}))
            alt = [m.strip() for m in os.environ.get("CLOUDFLARE_MODEL", "@cf/meta/llama-3.2-11b-vision-instruct,@cf/mistralai/mistral-small-3.1-24b-instruct").split(",")][1:2]
            alt_results = [call(f"text {m}", lambda m=m: c.post(f"{base}/ai/run/{m}", headers=headers, json={"messages": [{"role": "user", "content": TEXT_PROMPT}], "max_tokens": 8})) for m in alt]
            cf_vision = [m.strip() for m in os.environ.get("CLOUDFLARE_VISION_MODEL", "").split(",") if m.strip()]
            vision = []
            for m in (cf_vision if do_vision else []):
                data_url = "data:image/png;base64," + base64.b64encode(image).decode()
                vision.append(evaluate_vision(call(f"vision {m}", lambda m=m: c.post(f"{base}/ai/run/{m}", headers=headers, json={
                    "messages": [{"role": "user", "content": [{"type": "text", "text": QUESTION}, {"type": "image_url", "image_url": {"url": data_url}}]}],
                    "max_tokens": VISION_TOKENS})), lambda r: json.dumps((json.loads(r["text"]).get("result") or {}))))
        extra = "; ".join(f"{r['label']}: {fmt(r)} {r['message']}".strip() for r in alt_results)
        provider("cloudflare", "CLOUDFLARE_API_TOKEN + CLOUDFLARE_ACCOUNT_ID", True, auth, text, vision,
                 ("no vision model configured (CLOUDFLARE_VISION_MODEL empty: image support is opt-in)" if not cf_vision else "") + (f" | {extra}" if extra else ""))
    else:
        provider("cloudflare", "CLOUDFLARE_API_TOKEN + CLOUDFLARE_ACCOUNT_ID", False, None, None, [], "not configured")
    return report


def _without_bodies(report: list[dict]) -> list[dict]:
    """Raw response bodies are never exported: a success body can contain the provider's own masked key label."""
    def strip(result):
        return {k: v for k, v in result.items() if k != "text"} if isinstance(result, dict) else result
    return [{**p, "auth": strip(p["auth"]), "text": strip(p["text"]), "vision": [strip(v) for v in p["vision"]]} for p in report]


def fmt(result: dict | None) -> str:
    if not result:
        return "-"
    code = result["status"] if result["status"] is not None else "n/a"
    return "OK" if result["kind"] == "ok" else f"{result['kind'].upper()} (HTTP {code})"


def render(report: list[dict]) -> str:
    lines = []
    for p in report:
        lines.append(f"\n== {p['provider']}   env: {p['env']}   configured: {'yes' if p['configured'] else 'NO'}")
        if not p["configured"]:
            lines.append(f"   {p['note'] or ''}")
            continue
        lines.append(f"   authentication : {fmt(p['auth'])}" + (f"  | {p['auth']['message']}" if p['auth'] and p['auth']['message'] else ""))
        lines.append(f"   text generation: {fmt(p['text'])}" + (f"  | {p['text']['message']}" if p['text'] and p['text']['message'] else ""))
        if not p["vision"]:
            lines.append("   vision         : not tested / not configured")
        for v in p["vision"]:
            lines.append(f"   {v['label']:<48}: {fmt(v)}" + (f"  | {v['message']}" if v["message"] else "") + (f"  [{v['seconds']}s]" if v['kind'] == 'ok' else ""))
        if p["note"]:
            lines.append(f"   note: {p['note']}")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json")
    ap.add_argument("--no-vision", action="store_true", help="skip the (billable-quota) image requests")
    args = ap.parse_args()
    report = run(not args.no_vision)
    print(render(report))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump(_without_bodies(report), handle, indent=2)


if __name__ == "__main__":
    main()
