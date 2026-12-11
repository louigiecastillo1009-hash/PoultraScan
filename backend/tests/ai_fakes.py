"""Scripted provider doubles. No network, no keys."""
import json

from ai.config import DEFAULT_ROUTES, ProviderConfig, Settings
from ai.orchestrator import Orchestrator
from ai.providers import Provider

ALL = ["head", "eyes", "comb", "wattles", "beak", "nostrils", "feathers", "wings", "skin", "legs", "feet", "posture"]


def raw_obs(observations=(), hidden=()):
    return {
        "chicken_visible": True,
        "image_quality": {"usable": True, "blurry": False, "issues": [], "note": ""},
        "regions": {r: ("NOT_VISIBLE" if r in hidden else "VISIBLE") for r in ALL},
        "observations": [{"region": r, "symptom": s, "status": st, "evidence": "seen"}
                         for r, s, st in observations],
    }


class Fake(Provider):
    def __init__(self, name, models, script, vision=(), enabled=True, key="k"):
        super().__init__(ProviderConfig(name, enabled, key, models=tuple(models), vision_models=tuple(vision)))
        self.script = script
        self.calls = []

    def _send(self, model, system, user, max_tokens, images):
        self.calls.append({"model": model, "user": user, "images": images})
        out = self.script(model, user, images)
        if isinstance(out, Exception):
            raise out
        return out, 10, 5


def make_orch(providers, **overrides):
    settings = Settings(providers={p.name: p.config for p in providers},
                        routes={k: list(v) for k, v in DEFAULT_ROUTES.items()},
                        max_tokens={}, **overrides)
    return Orchestrator(settings, {p.name: p for p in providers})


def verdicts(verdict_for, extra=None):
    """Script that answers a review prompt: verdict_for(chicken, symptom) -> verdict or None."""
    def script(model, user, images):
        payload = json.loads(user)
        items = []
        for c in payload["chickens"]:
            obs = []
            for sign in c["signs"]:
                v = verdict_for(c["chicken"], sign["symptom"])
                if v:
                    obs.append({"symptom": sign["symptom"], "verdict": v, "note": "n",
                                **((extra or {}).get(sign["symptom"], {}))})
            items.append({"chicken": c["chicken"], "observations": obs})
        return json.dumps({"items": items})
    return script
