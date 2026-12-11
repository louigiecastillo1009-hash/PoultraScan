"""Live check of the Cloudflare Workers AI setup (run it yourself; it needs real credentials).

Usage (from backend/):  python scripts/check_cloudflare.py

Sends ONE tiny JSON request to each configured model and prints, per model, whether it worked and
what the failure kind was (deprecated model, terms not accepted, daily limit, bad token, ...).
A request uses only a few neurons. It never prints the token or account id.
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv  # noqa: E402

load_dotenv()

from ai.config import load_settings  # noqa: E402
from ai.orchestrator import extract_json  # noqa: E402
from ai.providers import CloudflareProvider, ProviderError  # noqa: E402

HINTS = {
    "model_unavailable": "Model is deprecated, unknown, needs a paid plan, or its terms were not accepted. "
                         "Pick another id from https://developers.cloudflare.com/workers-ai/models/",
    "quota_daily": "Daily free allocation (10,000 neurons) used up; resets at 00:00 UTC.",
    "capacity": "Cloudflare is temporarily at capacity; try again shortly.",
    "auth": "Token or account id rejected. Token needs Workers AI Read + Edit permissions.",
    "invalid": "Cloudflare answered but the output was not usable JSON.",
    "timeout": "Timed out; raise CLOUDFLARE_TIMEOUT_SECONDS.",
}


def main() -> int:
    cfg = load_settings().providers["cloudflare"]
    if not cfg.usable:
        print("Cloudflare is NOT configured. Set CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN "
              "(and leave CLOUDFLARE_AI_ENABLED unset or true).")
        return 2
    provider = CloudflareProvider(cfg)
    print(f"Models to test: {', '.join(cfg.models)}")
    failures = 0
    for model in cfg.models:
        try:
            result = provider.complete(
                model=model, max_tokens=60, system="Reply with JSON only.",
                user='Return exactly {"ok": true}.')
            extract_json(result.text)          # prove the output is usable structured JSON
            print(f"  OK   {model}  {result.duration_ms} ms  tokens in/out="
                  f"{result.prompt_tokens}/{result.output_tokens}  est. neurons={result.estimated_neurons}")
        except ProviderError as exc:
            failures += 1
            print(f"  FAIL {model}  [{exc.kind}] {HINTS.get(exc.kind, '')}")
        except ValueError:
            failures += 1
            print(f"  FAIL {model}  [invalid] {HINTS['invalid']}")
    print(json.dumps(provider.quota_status(), indent=2))
    return 1 if failures == len(cfg.models) else 0


if __name__ == "__main__":
    raise SystemExit(main())
