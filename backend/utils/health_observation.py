"""Visual observation agent: ONE batched Gemini request per scan chunk.

The model is asked only to describe visibility and visible signs per body
region, using the fixed symptom vocabulary. The response schema has no place
for diseases, probabilities, weights or oil, and anything outside the schema
is discarded by Pydantic. Interpretation happens in the local health engine.
"""
from __future__ import annotations

import json
import logging
import os

from pydantic import ValidationError

from ai.parallel import map_bounded
from schemas.analysis_schema import ChickenObservation
from services.knowledge_loader import load_knowledge
from utils.scan_result_validation import ordered_image_results

logger = logging.getLogger(__name__)

FREE_MODELS = ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-3-flash-preview"]
MAX_PER_CALL = 4          # existing batch size: keeps request size and output bounded
REQUEST_TIMEOUT_MS = 60_000
MAX_OUTPUT_TOKENS = 1800  # bounded output; observations only, no prose

REGIONS = ["head", "eyes", "comb", "wattles", "beak", "nostrils", "feathers", "wings",
           "skin", "legs", "feet", "posture"]

_client = None


def _gemini():
    global _client
    if _client is None:
        from google import genai
        from google.genai import types
        _client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"),
                               http_options=types.HttpOptions(timeout=REQUEST_TIMEOUT_MS))
    return _client


class HealthObservationError(Exception):
    """Every provider failed to return a usable observation response."""


def _facts_block(notes: list[str | None] | None) -> str:
    """Software-measured facts per image. Only facts that exist are listed; nothing is invented."""
    lines = [f"image_{i}: {text}" for i, text in enumerate(notes or [], start=1) if text]
    if not lines:
        return ""
    return ("\nMeasured by software from each image (facts, not your estimates; never repeat or change them):\n"
            + "\n".join(lines) + "\nUse them together with what you see when you give visual_weight_kg. "
            "Ratios and pixel sizes are not weights; ignore any measurement that is not listed.\n")


def build_prompt(count: int, notes: list[str | None] | None = None) -> str:
    kb = load_knowledge()
    vocab = "\n".join(
        f"- {s.id} (regions: {', '.join(s.regions)}): {s.description}" for s in kb.symptoms.values()
    )
    return f"""You are a visual observer for a poultry farm app. For EACH of the {count} chicken images
(labelled image_1..image_{count}; each is a crop around ONE target chicken near its center, ignore
neighbouring birds) report ONLY what is visible. Do NOT name diseases, give probabilities, weights,
oil yield, measurements or treatment. A separate rule engine interprets your observations.

Body regions: {', '.join(REGIONS)}.
Rate each region: VISIBLE (clearly seen), PARTLY_VISIBLE (part of it seen), or NOT_VISIBLE (hidden, cropped out or too small/blurred
to judge). Rate what you can actually see: a chicken photographed from above, from behind or with its head turned still has
visible regions (feathers, wings, back, posture, legs). A region you cannot see is NOT_VISIBLE, never normal, and you must not
report a sign in it.

Look carefully at what IS visible for: eye appearance, eye discharge or swelling; nasal discharge; beak abnormalities; comb and
wattle colour and swelling (allow for breed, age and lighting); facial injury; visible wounds; abnormal swelling; unusual feather
loss or damage; skin abnormalities; abnormal posture; leg or foot injury, swelling or deformity; visible distress.

Describe evidence, do not interpret it. For each sign check it is on the target chicken (on_target false for another bird or the
background) and whether something ordinary fits as well: shadow, dirt, reflection, lighting, natural skin between feathers, uneven
or ruffled feathers, breed or age, resting or head-down posture. If so name it in normal_cause; if the sign is faint, small or
partly hidden set clearly_visible false. Never name a normal_cause for a plainly visible wound, bleeding, marked swelling or deformity.

List an observation ONLY for a sign you can point to (status OBSERVED), or (UNCERTAIN) for ONE specific sign you genuinely cannot
decide. Do not list normal findings and do not use UNCERTAIN to say the photo is poor: that belongs in image_quality. If the bird
is clearly visible and you see nothing abnormal in the visible regions, return an empty observations list. Use symptom ids from
this vocabulary exactly:
{vocab}

Resting, sitting, fluffed feathers and colour variation of comb/wattles are common in healthy birds:
report them only if clearly abnormal. A chicken sitting on a weighing scale or held for weighing is normal.
Sitting is NOT lameness, paralysis or inability to stand. Legs/feet hidden by the body, a scale, a hand
or feathers are NOT_VISIBLE, never abnormal. People, hands, cages, scales and busy backgrounds are not the
chicken: describe only the target bird and never report a sign for something that is not the bird. Do not infer anything not visible (temperature, sounds, appetite,
droppings unless visible, internal disease).

If a weighing scale is in the image, set scale_reading.visible and display_type ("digital" for a numeric
screen, "analog" for a dial with a needle). Transcribe a value ONLY for a digital display whose every digit is
clearly legible (legible=true, value, unit kg/g/lb/oz). Never read a needle position or printed dial numbers:
for an analog dial always use legible=false and value=null. Never guess digits.

visual_weight_kg: your rough visual guess of this bird's live weight in kg, or null if the whole bird is not
clearly visible. It is an unvalidated estimate and is shown to the user as such.
{_facts_block(notes)}

image_quality: set usable=false only if the bird cannot be examined at all, and blurry=true only if its feathers and head
cannot be made out. A small or distant bird that can still be examined is usable.

Respond ONLY with a JSON array of exactly {count} objects, no markdown:
[{{"image_id":"image_1","chicken_visible":true,
"image_quality":{{"usable":true,"blurry":false,"issues":[],"note":""}},
"regions":{{"head":"VISIBLE","eyes":"VISIBLE","comb":"VISIBLE","wattles":"NOT_VISIBLE", ...all 12 regions...}},
"scene":{{"posture":"standing|sitting|resting|crouching|unknown","on_scale":false,"scale_visible":false,
"people_visible":false,"complex_background":false,"partly_obstructed":false}},
"scale_reading":{{"visible":false,"display_type":"unknown","legible":false,"value":null,"unit":null}},
"visual_weight_kg":null,
"observations":[{{"region":"eyes","symptom":"EYE_DISCHARGE","status":"OBSERVED","evidence":"<=20 words of what you see",
"clearly_visible":true,"on_target":true,"normal_cause":"none|shadow|dirt|lighting|reflection|normal_skin|normal_feathers|breed_or_age|resting_posture"}}]}}]
"""


def _parse(raw_text: str, count: int) -> list[ChickenObservation | None]:
    text = (raw_text or "").replace("```json", "").replace("```", "").strip()
    data = ordered_image_results(json.loads(text), count)  # explicit image ids, no positional guessing
    out = []
    for item in data:
        try:
            out.append(ChickenObservation.model_validate(item))
        except ValidationError:
            out.append(None)  # that chicken becomes RESCAN_REQUIRED, not "healthy"
    return out


def _usage(response) -> dict:
    meta = getattr(response, "usage_metadata", None)
    return {"prompt_tokens": getattr(meta, "prompt_token_count", None),
            "output_tokens": getattr(meta, "candidates_token_count", None)}


def _observe_gemini(crops: list[bytes], notes=None) -> tuple[list, dict]:
    from google.genai import types
    parts = []
    for i, img in enumerate(crops, start=1):
        parts.append(types.Part.from_text(text=f"image_{i}"))
        mime = "image/png" if img.startswith(b"\x89PNG\r\n\x1a\n") else "image/jpeg"
        parts.append(types.Part.from_bytes(data=img, mime_type=mime))
    config = types.GenerateContentConfig(response_mime_type="application/json", temperature=0.2,
                                         max_output_tokens=MAX_OUTPUT_TOKENS)
    from ai.resilience import CircuitOpen, guarded
    for model in FREE_MODELS:  # bounded: at most len(FREE_MODELS) attempts, no loops
        try:
            response = guarded("gemini", model, lambda m=model: _gemini().models.generate_content(
                model=m, contents=parts + [build_prompt(len(crops), notes)], config=config))
            results = _parse(response.text, len(crops))
            usage = {"provider": "gemini", "model": model, "requests": 1, **_usage(response)}
            logger.info("health observation via %s: %s", model, usage)
            return results, usage
        except CircuitOpen:
            continue                       # known exhausted / rate-limited: no request sent
        except Exception as exc:  # quota, timeout, invalid JSON: try the next free model
            logger.warning("health observation model %s failed: %s", model, type(exc).__name__)
    raise HealthObservationError("All Gemini models failed.")


def _observe_fallback(chunk: list[bytes], notes=None) -> tuple[list, dict]:
    """Task-aware fallback after Gemini: only providers configured with a VISION model are tried.

    Order comes from the `visual_observation` route (default openrouter, groq, cloudflare). A text-only
    model is never sent an image. OpenRouter keeps its existing tested client.
    """
    from ai.orchestrator import ScanBudget, get_orchestrator
    orch = get_orchestrator()
    last_error: Exception | None = None
    for name in orch.settings.routes.get("visual_observation", []):
        if name == "gemini":
            continue
        try:
            if name == "openrouter":
                from utils.openrouter_vision import observe_batch_openrouter
                return observe_batch_openrouter(chunk, build_prompt(len(chunk), notes), _parse)
            if not orch.can_run("visual_observation", vision=True, only=name):
                continue   # not configured with a validated vision model: never sent an image
            budget = ScanBudget(orch.settings)
            res = orch.run_json(
                "visual_observation", system=build_prompt(len(chunk), notes),
                user=f"The {len(chunk)} images below are image_1..image_{len(chunk)} in order. Reply JSON only.",
                images=chunk, budget=budget, only=name,
                validate=lambda data, n=len(chunk): _parse(json.dumps(data), n))
            if res.ok:
                att = budget.attempts[-1]
                return res.value, {"provider": res.provider, "model": res.model, "requests": budget.requests,
                                   "prompt_tokens": att["prompt_tokens"], "output_tokens": att["output_tokens"]}
        except Exception as exc:  # noqa: BLE001 - try the next capable provider
            last_error = exc
            logger.warning("observation fallback %s failed: %s", name, type(exc).__name__)
    raise HealthObservationError(f"No vision fallback succeeded ({type(last_error).__name__ if last_error else 'none'}).")


def _parallel_limit() -> int:
    try:
        return max(1, int(os.getenv("AI_MAX_PARALLEL", "3")))
    except ValueError:
        return 3


def observe_chickens(crops: list[bytes], notes: list[str | None] | None = None) -> tuple[list[ChickenObservation | None], dict]:
    """Returns (observations aligned to crops, usage meta). Failed items are None.

    Raises HealthObservationError only if every provider fails for a chunk; the
    caller maps that to an explicit 'unavailable' state, never to 'healthy'.
    """
    results: list = []
    meta = {"requests": 0, "prompt_tokens": 0, "output_tokens": 0, "providers": [], "failed": False}
    def observe_chunk(item):
        chunk, chunk_notes = item
        try:
            return (_observe_gemini(chunk, chunk_notes) if any(chunk_notes) else _observe_gemini(chunk)), False
        except HealthObservationError:
            try:
                return (_observe_fallback(chunk, chunk_notes) if any(chunk_notes) else _observe_fallback(chunk)), False
            except Exception as exc:  # noqa: BLE001 - includes OpenRouterVisionError / missing key
                logger.warning("observation fallback failed: %s", type(exc).__name__)
                return ([None] * len(chunk), None), True

    notes = list(notes or [])
    notes += [None] * (len(crops) - len(notes))
    chunks = [(crops[s:s + MAX_PER_CALL], notes[s:s + MAX_PER_CALL]) for s in range(0, len(crops), MAX_PER_CALL)]
    # Chunks hold different chickens, so they are independent: run them concurrently (bounded).
    for chunk_result, failed in map_bounded(observe_chunk, chunks, _parallel_limit()):
        items, usage = chunk_result
        if failed:
            meta["failed"] = True
        results.extend(items)
        if usage:
            meta["requests"] += usage.get("requests", 1)
            meta["prompt_tokens"] += usage.get("prompt_tokens") or 0
            meta["output_tokens"] += usage.get("output_tokens") or 0
            meta["providers"].append(f"{usage['provider']}:{usage['model']}")
    return results, meta
