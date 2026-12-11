"""Approve, version and roll back the weight / oil regression models (researcher operation).

The fitting scripts write CANDIDATES to models/candidates/. Nothing is used by the scanner until a
researcher approves a candidate here. Approval validates the artifact with the same checks the
server applies at load time, archives the model being replaced, and copies the candidate into place.

    python scripts/model_registry.py list
    python scripts/model_registry.py approve weight models/candidates/weight_model_<version>.json
    python scripts/model_registry.py approve oil    models/candidates/oil_model_<version>.json
    python scripts/model_registry.py rollback weight        # restore the most recent archived model

Deploy by committing models/weight_model.json / oil_model.json (and models/archive/) and pushing.
Ordinary users never run this; scans only read the active files.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scan_cv.weight_model import model_problems as weight_problems  # noqa: E402
from services.oil_estimator import model_problems as oil_problems  # noqa: E402

MODELS = os.path.join(os.path.dirname(__file__), "..", "models")
KINDS = {"weight": ("weight_model.json", weight_problems), "oil": ("oil_model.json", oil_problems)}


def _paths(kind, models_dir):
    name, check = KINDS[kind]
    return os.path.join(models_dir, name), os.path.join(models_dir, "archive"), check


def _read(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def approve(kind, candidate, models_dir=MODELS):
    active, archive, check = _paths(kind, models_dir)
    model = _read(candidate)
    problems = check(model)
    if problems:
        raise SystemExit("Refused - the candidate would be rejected by the server: " + "; ".join(problems))
    archived = None
    if os.path.exists(active):
        os.makedirs(archive, exist_ok=True)
        old = _read(active)
        stamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        archived = os.path.join(archive, f"{kind}_{old.get('version', 'unknown')}_{stamp}.json")
        shutil.copyfile(active, archived)
    shutil.copyfile(candidate, active)
    return {"activated": active, "version": model.get("version"), "archived_previous": archived}


def rollback(kind, models_dir=MODELS):
    active, archive, check = _paths(kind, models_dir)
    files = sorted(f for f in os.listdir(archive) if f.startswith(kind + "_")) if os.path.isdir(archive) else []
    if not files:
        raise SystemExit("Nothing archived to roll back to.")
    previous = os.path.join(archive, files[-1])
    problems = check(_read(previous))
    if problems:
        raise SystemExit("The archived model is no longer valid: " + "; ".join(problems))
    shutil.copyfile(previous, active)
    os.remove(previous)
    return {"restored": previous, "active": active}


def listing(models_dir=MODELS):
    out = {}
    for kind, (name, _) in KINDS.items():
        active = os.path.join(models_dir, name)
        out[kind] = {
            "active": (_read(active).get("version") if os.path.exists(active) else None),
            "candidates": sorted(f for f in os.listdir(os.path.join(models_dir, "candidates")) if f.startswith(kind + "_"))
            if os.path.isdir(os.path.join(models_dir, "candidates")) else [],
            "archived": sorted(f for f in os.listdir(os.path.join(models_dir, "archive")) if f.startswith(kind + "_"))
            if os.path.isdir(os.path.join(models_dir, "archive")) else [],
        }
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    a = sub.add_parser("approve"); a.add_argument("kind", choices=KINDS); a.add_argument("candidate")
    r = sub.add_parser("rollback"); r.add_argument("kind", choices=KINDS)
    args = ap.parse_args(argv)
    result = (listing() if args.cmd == "list" else approve(args.kind, args.candidate)
              if args.cmd == "approve" else rollback(args.kind))
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
