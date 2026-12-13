"""Independent count of DISTINCT physical chickens, asked only when local evidence is ambiguous (final photos).

The secondary model (dedicated OpenRouter key, provider openrouter_vision) is never told what the box detector found,
so it cannot be anchored by it. Parts of one animal (head, body, legs, wings) are one chicken; scales, drums, hands and
other objects are not chickens. The answer is compared with the primary chain's count in Python; disagreement or silence
yields None (uncertain), never a guess.
"""
from __future__ import annotations

from ai import dual_vision

SYSTEM = ("You count live chickens in one photo for a farm app. Report only what you can see. "
          "Reply with one JSON object only.")
USER = ('Return JSON {"chicken_count": <integer: number of DISTINCT live chickens, whole or partly visible>}. '
        "The head, body, legs and wings of one bird are ONE chicken. Weighing scales, drums, trays, hands, cages and "
        "other objects are not chickens. Use 0 if no live chicken is visible.")


def validate(value) -> int:
    if not isinstance(value, dict):
        raise ValueError("not an object")
    n = value.get("chicken_count")
    if isinstance(n, bool) or not isinstance(n, (int, float)) or n != int(n) or not 0 <= n <= 200:
        raise ValueError("chicken_count must be a small non-negative integer")
    return int(n)


def ask_secondary(image: bytes, orch=None) -> int | None:
    """Count from the dedicated key only; None when disabled, unavailable or invalid."""
    try:
        from ai.orchestrator import ScanBudget, get_orchestrator
        orch = orch or get_orchestrator()
        if not dual_vision.enabled(orch):
            return None
        res = orch.run_json("dual_vision", system=SYSTEM, user=USER, validate=validate,
                            budget=ScanBudget(orch.settings), images=[image], only=dual_vision.SECONDARY)
        return res.value if res.ok else None
    except Exception:  # noqa: BLE001 - verification is optional
        return None


def combine(primary: int | None, secondary: int | None) -> dict:
    """{count, sources, agree}. Two answers must agree; one answer stands alone (flagged); none or a conflict -> None."""
    answers = {k: v for k, v in (("primary", primary), ("secondary", secondary)) if v is not None}
    if not answers:
        return {"count": None, "sources": [], "agree": None}
    values = set(answers.values())
    if len(values) > 1:
        return {"count": None, "sources": sorted(answers), "agree": False}
    return {"count": values.pop(), "sources": sorted(answers), "agree": True if len(answers) == 2 else None}
