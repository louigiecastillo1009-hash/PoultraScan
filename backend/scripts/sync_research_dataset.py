"""Pull the approved research dataset from the authoritative database into a local, reproducible CSV.

    python scripts/sync_research_dataset.py                       # via the deployed backend API
    python scripts/sync_research_dataset.py --db --user-id 1      # directly from the database (needs DB access)
    python scripts/sync_research_dataset.py --watch 900           # optional: repeat every 15 minutes while this PC is on

The deployed Render backend cannot write into your local repository, so this script runs on YOUR machine and fetches.
API mode reads POULTRY_API_URL and POULTRY_SYNC_TOKEN (a signed-in session token for the account that owns the scans)
from backend/.env - never put them in code or commit them. Nothing is downloaded by ordinary users.

Output (git-ignored, under datasets/chicken_weight/research/):
  approved_research.csv        ACCEPTED + ELIGIBLE samples only, validated, de-duplicated, written atomically
  approved_research.version.json  {version, rows, synced_at, source, dropped}
  historical_pending.csv       (--historical) the earlier labelled photos as PENDING candidates; never auto-accepted
The generated CSV is an artifact of the database, never the primary record. A failed run leaves the previous file intact.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import os
import sys
import tempfile
import time
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(BACKEND, ".env"))

from services import research_collection as rc  # noqa: E402

DEFAULT_OUT = os.path.join(BACKEND, "datasets", "chicken_weight", "research")
MIN_KG, MAX_KG = rc.MIN_KG, rc.MAX_KG


class SyncError(RuntimeError):
    pass


def validate_csv(text: str) -> tuple[list[dict], dict]:
    """Rows that satisfy the expected schema, units and ranges; everything else is dropped and counted."""
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames != rc.CSV_COLUMNS:
        raise SyncError("unexpected CSV columns; refusing to overwrite the local dataset")
    rows, seen, dropped = [], set(), {"duplicate": 0, "bad_label": 0, "bad_feature": 0, "bad_source": 0}
    for rec in reader:
        if rec["id"] in seen:
            dropped["duplicate"] += 1
            continue
        try:
            kg = float(rec["actual_kg"])
        except (TypeError, ValueError):
            dropped["bad_label"] += 1
            continue
        if not (math.isfinite(kg) and MIN_KG <= kg <= MAX_KG):
            dropped["bad_label"] += 1                          # also catches grams typed as kilograms
            continue
        if rec["label_source"] not in ("scale", "user"):
            dropped["bad_source"] += 1                         # an AI estimate can never be a label
            continue
        try:
            feats = [float(rec[f]) for f in rc.FEATURES]
        except (TypeError, ValueError):
            dropped["bad_feature"] += 1
            continue
        if not all(math.isfinite(v) and v > 0 for v in feats):
            dropped["bad_feature"] += 1
            continue
        seen.add(rec["id"])
        rows.append({**rec, "actual_kg": kg, **dict(zip(rc.FEATURES, feats))})
    return rows, dropped


def write_atomic(path: str, text: str):
    """Write beside the target then os.replace: readers see the old file or the new one, never half of one."""
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".tmp_", suffix=".part")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def sync_from_text(text: str, out_dir: str, source: str) -> dict:
    rows, dropped = validate_csv(text)
    version = rc.dataset_version(rows)
    target = os.path.join(out_dir, "approved_research.csv")
    meta_path = os.path.join(out_dir, "approved_research.version.json")
    try:
        current = json.load(open(meta_path, encoding="utf-8")).get("version")
    except (OSError, ValueError):
        current = None
    if current == version and os.path.isfile(target):
        return {"status": "up_to_date", "version": version, "rows": len(rows), "dropped": dropped}
    write_atomic(target, rc.to_csv(rows))                       # re-serialised from validated rows only
    write_atomic(meta_path, json.dumps({"version": version, "rows": len(rows), "source": source, "dropped": dropped,
                                        "synced_at": datetime.now(timezone.utc).isoformat()}, indent=1))
    return {"status": "updated", "version": version, "rows": len(rows), "dropped": dropped}


def fetch_api(url: str, token: str) -> str:
    import httpx
    if not url or not token:
        raise SyncError("set POULTRY_API_URL and POULTRY_SYNC_TOKEN in backend/.env (or use --db)")
    try:
        r = httpx.get(url.rstrip("/") + "/api/research/samples/approved.csv", headers={"Authorization": f"Bearer {token}"}, timeout=60)
    except httpx.HTTPError as exc:
        raise SyncError(f"backend unreachable ({type(exc).__name__}); local dataset left unchanged")
    if r.status_code in (401, 403):
        raise SyncError("backend refused the token (expired or not the scan owner); local dataset left unchanged")
    if r.status_code != 200:
        raise SyncError(f"backend returned HTTP {r.status_code}; local dataset left unchanged")
    return r.text


def fetch_db(user_id: int) -> str:
    from database.database import SessionLocal
    try:
        with SessionLocal() as db:
            return rc.to_csv(rc.approved_rows(db, user_id))
    except Exception as exc:  # noqa: BLE001
        raise SyncError(f"database unavailable ({type(exc).__name__}); local dataset left unchanged")


def write_historical(base: str, out_dir: str) -> int:
    """Earlier labelled photos as PENDING candidates (never accepted automatically, never in approved_research.csv)."""
    from services import research_dataset as rd
    labels_path, feats_path = os.path.join(base, "labels.csv"), os.path.join(base, "features", "features.csv")
    if not (os.path.isfile(labels_path) and os.path.isfile(feats_path)):
        return 0
    labels = rd.load_labels(labels_path)
    with open(feats_path, newline="", encoding="utf-8") as fh:
        feats = {r["sample_id"]: r for r in csv.DictReader(fh)}
    out = io.StringIO()
    wr = csv.writer(out, lineterminator="\n")
    wr.writerow(["sample_id", "label_status", "actual_kg", "review_status", "mask_area_frac", "mask_aspect", "note"])
    n = 0
    for sid, lab in sorted(labels.items()):
        if lab.get("label_status") != "VERIFIED" or sid not in feats or feats[sid].get("segmentation") != "reliable":
            continue
        wr.writerow([sid, "VERIFIED", lab["actual_kg"], "PENDING", feats[sid].get("mask_area_frac"), feats[sid].get("mask_aspect"),
                     "historical photo; requires human review; photos matched by checksum id only"])
        n += 1
    write_atomic(os.path.join(out_dir, "historical_pending.csv"), out.getvalue())
    return n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out-dir", default=DEFAULT_OUT)
    ap.add_argument("--db", action="store_true", help="read the database directly instead of the backend API")
    ap.add_argument("--user-id", type=int, default=None, help="owner whose approved samples to export (--db)")
    ap.add_argument("--historical", action="store_true", help="also write historical_pending.csv from the earlier labelled photos")
    ap.add_argument("--watch", type=int, default=0, metavar="SECONDS", help="repeat forever (this computer must stay on)")
    args = ap.parse_args(argv)
    if args.db and args.user_id is None:
        print("ERROR: --db needs --user-id")
        return 2
    while True:
        try:
            text = fetch_db(args.user_id) if args.db else fetch_api(os.environ.get("POULTRY_API_URL", ""), os.environ.get("POULTRY_SYNC_TOKEN", ""))
            result = sync_from_text(text, args.out_dir, "database" if args.db else "api")
            print(f"{result['status']}: version {result['version']}, {result['rows']} approved samples, dropped {result['dropped']}")
            if args.historical:
                print(f"historical candidates written (pending review): {write_historical(os.path.dirname(args.out_dir), args.out_dir)}")
            code = 0
        except SyncError as exc:
            print(f"SYNC FAILED (safe to retry): {exc}")
            code = 1
        if not args.watch:
            return code
        time.sleep(max(60, args.watch))


if __name__ == "__main__":
    raise SystemExit(main())
