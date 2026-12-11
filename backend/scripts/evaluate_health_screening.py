"""Compare Gemini-only labels with the enhanced knowledge-based screening on the
SAME expert-verified dataset.

CSV columns: image_id, expert_label, gemini_only_label, enhanced_label
Labels: ABNORMAL / NORMAL, plus INCONCLUSIVE for abstentions. Enhanced statuses
are mapped: NO_VISIBLE_ABNORMALITIES->NORMAL; POSSIBLE/FURTHER/URGENT->ABNORMAL;
INSUFFICIENT/RESCAN->INCONCLUSIVE. expert_label must come from a qualified poultry
health professional; this script only computes metrics and generates no data.

Optional measured columns (leave blank when unknown; blanks are excluded, never filled in):
  expert_market, gemini_only_market, enhanced_market      market-readiness class per image
  gemini_only_tokens, enhanced_tokens                     total tokens used for that image
  gemini_only_requests, enhanced_requests                 provider requests for that image
  gemini_only_latency_ms, enhanced_latency_ms             end-to-end latency

Usage: python scripts/evaluate_health_screening.py labels.csv
"""
from __future__ import annotations

import csv
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from services.eval_metrics import classification_metrics  # noqa: E402

ENHANCED_MAP = {
    "NO_VISIBLE_ABNORMALITIES": "NORMAL", "POSSIBLE_VISIBLE_ABNORMALITIES": "ABNORMAL",
    "FURTHER_EXAMINATION_RECOMMENDED": "ABNORMAL", "URGENT_VET_ASSESSMENT": "ABNORMAL",
    "INSUFFICIENT_VISUAL_EVIDENCE": "INCONCLUSIVE", "RESCAN_REQUIRED": "INCONCLUSIVE",
}


def _mean(rows, column):
    values = []
    for row in rows:
        try:
            values.append(float(row[column]))
        except (KeyError, TypeError, ValueError):
            continue          # missing / blank: not counted
    return {"n": len(values), "mean": (sum(values) / len(values)) if values else None}


def _market_accuracy(rows, system_column):
    pairs = [(r["expert_market"].strip().upper(), r[system_column].strip().upper())
             for r in rows if (r.get("expert_market") or "").strip() and (r.get(system_column) or "").strip()]
    if not pairs:
        return None
    return {"n": len(pairs), "accuracy": sum(e == s for e, s in pairs) / len(pairs)}


def main(argv=None):
    path = (argv if argv is not None else sys.argv[1:])[0]
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        print("No rows.", file=sys.stderr)
        return 2
    expert = [r["expert_label"].strip().upper() for r in rows]
    gem = [r["gemini_only_label"].strip().upper() for r in rows]
    enh = [ENHANCED_MAP.get(r["enhanced_label"].strip().upper(), r["enhanced_label"].strip().upper()) for r in rows]
    report = {"n": len(rows),
              "gemini_only": classification_metrics(expert, gem),
              "enhanced": classification_metrics(expert, enh)}
    for name, prefix in (("gemini_only", "gemini_only"), ("enhanced", "enhanced")):
        extra = {
            "market_readiness": _market_accuracy(rows, f"{prefix}_market"),
            "tokens_per_scan": _mean(rows, f"{prefix}_tokens"),
            "requests_per_scan": _mean(rows, f"{prefix}_requests"),
            "latency_ms": _mean(rows, f"{prefix}_latency_ms"),
        }
        report[name].update({k: v for k, v in extra.items() if v and (v.get("n") or "accuracy" in v)})
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
