"""Per-chicken weight / fat / oil COVERAGE by group size, through the real detection + assessment services.

    python scripts/benchmark_assessment_coverage.py --dry-run                      # plan + request estimate, nothing sent
    python scripts/benchmark_assessment_coverage.py --simulate --per-size 2        # full pipeline, MOCKED providers, offline
    python scripts/benchmark_assessment_coverage.py --per-size 2 --max-requests 60 # LIVE: small stratified sample first
    python scripts/benchmark_assessment_coverage.py --per-size 6 --resume          # expand later; completed photos are kept

COVERAGE (a value was produced) is NOT accuracy: every weight is an unvalidated visual estimate and no independent physical
measurement exists in this dataset. Three things are kept strictly apart:
  * LIVE results (`coverage_live.jsonl`) and SIMULATED results (`coverage_simulated.jsonl`, mocked providers, pipeline-wiring
    check only, no scientific meaning) are written to different files and never summed together.
  * OPERATIONAL availability: a photo during which any provider answered quota / rate limit / auth / outage is marked
    `provider_disruption` and is EXCLUDED from the coverage table (a missing value there is not an estimation failure); the
    table of such photos is reported separately.
  * Results are appended per photo (JSONL), so a quota stop never loses completed observations; `--resume` skips valid ones
    and retries disrupted ones. The run stops by itself on request budget, on every provider's quota being exhausted, or after
    `--stop-after-disrupted` consecutive disrupted photos.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv  # noqa: E402

load_dotenv()

DISRUPTIVE = ("quota_daily", "rate_limit", "auth", "payment", "transient")


# ------------------------------------------------------------------------------------------------ sampling / planning
def plan(labels: dict, per_size: int, sizes: list[int], seed: int = 7) -> list[tuple[str, int]]:
    """Deterministic stratified sample: up to `per_size` photos for each LABELLED group size in `sizes`."""
    by = collections.defaultdict(list)
    for key, rec in sorted(labels.items()):
        n = rec.get("chickens")
        if n in sizes:
            by[n].append(key)
    chosen = []
    for n in sorted(by):
        ordered = sorted(by[n], key=lambda k: hashlib.sha256(f"{seed}:{k}".encode()).hexdigest())
        chosen += [(k, n) for k in ordered[:per_size]]
    return chosen


def estimate_requests(n: int, repeat: bool) -> int:
    """Rough LIVE request estimate per photo (whole-photo check + one object batch + observation chunks [+ repeat]). An estimate only."""
    chunks = math.ceil(max(n, 1) / 4)
    return 1 + 1 + chunks + (chunks if repeat else 0)


# ------------------------------------------------------------------------------------------------ simulation (mocked providers)
def install_simulation():
    """Mock every provider call so the WHOLE pipeline runs offline. Values are synthetic: wiring check only."""
    import re
    import services.ai_prediction_service as svc
    import services.scan_validation_service as sv
    import utils.chicken_verifier as cv
    from ai import chicken_count
    from schemas.analysis_schema import ChickenObservation

    regions = {r: "VISIBLE" for r in ["head", "eyes", "comb", "wattles", "beak", "nostrils", "feathers", "wings", "skin", "legs", "feet", "posture"]}

    def fake_ask_models(image_bytes, prompt=None, parse=None, max_tokens=300):
        prompt = prompt or ""
        ids = re.findall(r"detection-\d+", prompt) or ["detection-1"]
        if "Judge only these red boxes" in prompt or "PHYSICALLY PRESENT" in prompt or "outlined" in prompt:
            reply = {"candidates": [{"candidate_id": i, "classification": "chicken", "reason": "simulated"} for i in dict.fromkeys(ids)],
                     "potential_missed_chickens": False, "requires_recovery": False, "scene_is_depiction": False}
        else:
            reply = {"chicken_present": True, "count": 1, "other": "", "clear_enough": True}
        return (parse or cv._parse)(json.dumps(reply))

    def fake_observe(crops, notes=None):
        obs = [ChickenObservation.model_validate({"image_id": f"image_{i + 1}", "chicken_visible": True, "image_quality": {"usable": True},
                                                  "regions": regions, "visual_weight_kg": round(1.8 + 0.15 * (i % 5), 2)})
               for i in range(len(crops))]
        return obs, {"requests": 0, "prompt_tokens": 0, "output_tokens": 0, "providers": ["simulated"], "failed": False}

    cv._ask_models = fake_ask_models
    sv._count_check = lambda image_bytes: chicken_count.combine(None, None)
    svc.observe_chickens = fake_observe
    svc.review_screenings = lambda items, scan_id=None: ([i.screening for i in items], {"requests": 0, "by_task": {}})


# ------------------------------------------------------------------------------------------------ one photo
def provider_counters() -> dict:
    from ai.resilience import breaker
    snap = breaker.snapshot()["usage"]
    total = sum(v["requests"] for v in snap.values())
    refused = sum(v["refused_open"] for v in snap.values())
    bad = sum(c for v in snap.values() for k, c in v["failures"].items() if k in DISRUPTIVE)
    return {"requests": total, "refused": refused, "disruptive": bad}


def run_photo(path: str, mode: str, repeat: bool, simulate: bool) -> dict:
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    import models.ai_prediction, models.chicken_image, models.detected_chicken, models.farm, models.scan_photo, models.scan_summary, models.user  # noqa: F401,E401
    from database.base import Base
    from models.detected_chicken import DetectedChicken
    from models.scan_session import ScanSession, ScanType
    import services.ai_prediction_service as svc
    import services.individual_assessment as ia
    import utils.image_storage as storage
    from services.detection_service import DetectionService

    storage.UPLOAD_DIR = svc.UPLOAD_DIR = tempfile.mkdtemp(prefix="cov_")
    before = provider_counters()
    screenings, crops_seen, retry = [], [], {}
    real_screen, real_observe, real_retry = svc.screen_chicken, svc.observe_chickens, ia.retry_missing_observations

    def screen(obs, reported):
        out = real_screen(obs, reported)
        screenings.append(out)
        return out

    def observe(crops, notes=None):
        crops_seen.append(list(crops))
        return real_observe(crops, notes) if notes is not None and any(notes) else real_observe(crops)

    def retrying(*a, **k):
        usage = real_retry(*a, **k)
        retry.update(usage)
        return usage

    svc.screen_chicken, svc.observe_chickens, ia.retry_missing_observations = screen, observe, retrying
    rec = {"photo": "/".join(path.replace("\\", "/").split("/")[-2:]), "mode": mode, "chickens": [], "simulated": simulate}
    try:
        engine = create_engine("sqlite://")
        Base.metadata.create_all(engine)
        with Session(engine) as db:
            db.add(ScanSession(id=1, farm_id=1, scan_type=ScanType.UPLOAD))
            db.commit()
            try:
                det = DetectionService.detect_and_count(db, 1, open(path, "rb").read(), "FRONT", mode=mode)
            except Exception as exc:  # noqa: BLE001 - why a scan is not accepted is itself a result (or a provider disruption)
                rec["not_accepted"] = f"{type(exc).__name__}: {str(exc)[:90]}"
                return rec
            rec["verified"] = det["total_chickens"]
            try:
                result = svc.AIPredictionService.predict(db, 1, "FRONT")
            except Exception as exc:  # noqa: BLE001
                rec["assessment_error"] = f"{type(exc).__name__}: {str(exc)[:90]}"
                return rec
            guess2 = [None] * len(screenings)
            if repeat and crops_seen and not simulate:
                try:
                    again, _ = real_observe(crops_seen[0])
                    guess2 = [getattr(o, "visual_weight_kg", None) for o in again]
                except Exception:  # noqa: BLE001
                    pass
            recovered = set(retry.get("recovered_indices", []))
            for i, c in enumerate(result["chickens"]):
                row = db.get(DetectedChicken, c["detected_chicken_id"])
                tr = c["assessment_trace"]
                rec["chickens"].append({
                    "id": c["detected_chicken_id"], "validation": c["validation_status"],
                    "short_side_px": round(min(row.bounding_box_width, row.bounding_box_height)),
                    "raw_guess_kg": screenings[i].get("visual_weight_kg") if i < len(screenings) else None,
                    "raw_guess_2_kg": guess2[i] if i < len(guess2) else None,
                    "provider_unavailable": bool(screenings[i].get("provider_unavailable")) if i < len(screenings) else False,
                    "weight": c["effective_weight"], "weight_method": c["weight_method"], "recovered_by_retry": i in recovered,
                    "fat_g": c["estimated_fat_g"], "oil_g": c["estimated_oil_g"], "reasons": tr["reason_codes"]})
            for s in result.get("skipped_chickens", []):
                rec["chickens"].append({"id": s["detected_chicken_id"], "validation": s["validation_status"], "skipped": True,
                                        "weight": None, "fat_g": None, "oil_g": None, "provider_unavailable": False,
                                        "reasons": [s.get("reason_code") or s["validation_status"]]})
        return rec
    finally:
        svc.screen_chicken, svc.observe_chickens, ia.retry_missing_observations = real_screen, real_observe, real_retry
        after = provider_counters()
        rec["provider_requests"] = after["requests"] - before["requests"]
        rec["provider_refused_by_circuit"] = after["refused"] - before["refused"]
        # operational disruption: any quota / rate-limit / auth / outage answer, a refused call, or a chicken with no vision result
        rec["provider_disruption"] = bool(after["disruptive"] - before["disruptive"] or after["refused"] - before["refused"]
                                          or any(c.get("provider_unavailable") for c in rec["chickens"]))


# ------------------------------------------------------------------------------------------------ summary
def summarise(records: list[dict]) -> dict:
    valid = [r for r in records if not r.get("provider_disruption")]
    disrupted = [r for r in records if r.get("provider_disruption")]
    by = collections.defaultdict(collections.Counter)
    reasons = collections.defaultdict(collections.Counter)
    for r in valid:
        n = r.get("verified")
        if not n or not 1 <= n <= 6:
            continue
        g = by[n]
        g["photos"] += 1
        g["requests"] += r.get("provider_requests", 0)
        for c in r["chickens"]:
            g["chickens"] += 1
            w, f, o = c["weight"] is not None, c["fat_g"] is not None, c["oil_g"] is not None
            g["weight"] += w
            g["fat"] += f
            g["oil"] += o
            g["complete"] += w and f and o
            g["weight_without_retry"] += w and not c.get("recovered_by_retry")
            for code in (c["reasons"] or (["NONE"] if (w and f and o) else ["UNKNOWN"])):
                reasons[n][code] += 1
    table = {}
    for n in sorted(by):
        g, t = by[n], by[n]["chickens"]
        pct = lambda k: round(100 * g[k] / t, 1) if t else None  # noqa: E731
        table[n] = {"photos": g["photos"], "chickens": t, "weight_pct": pct("weight"), "weight_pct_without_retry": pct("weight_without_retry"),
                    "fat_pct": pct("fat"), "oil_pct": pct("oil"), "complete_pct": pct("complete"),
                    "requests_per_scan": round(g["requests"] / g["photos"], 2), "reasons": dict(reasons[n])}
    return {"coverage_by_group_size": table,
            "operational": {"photos_total": len(records), "photos_valid": len(valid), "photos_provider_disrupted": len(disrupted),
                            "not_accepted_valid": collections.Counter((r.get("not_accepted") or "")[:40] for r in valid if r.get("not_accepted")),
                            "disrupted_photos": [r["photo"] for r in disrupted]}}


def load_done(path: str) -> dict:
    done = {}
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            try:
                rec = json.loads(line)
            except ValueError:
                continue                            # a torn last line from an interrupted write
            done[rec["photo"]] = rec
    return done


def providers_exhausted() -> bool:
    """True when no configured vision provider can answer: every Gemini model quota-open AND OpenRouter quota/auth-open."""
    from ai.resilience import breaker
    open_ = {(o["provider"], o["model"]): o["kind"] for o in breaker.snapshot()["open"]}
    try:
        from utils.health_observation import FREE_MODELS
        gemini_models = list(FREE_MODELS)
    except Exception:  # noqa: BLE001
        gemini_models = []
    bad = ("quota_daily", "auth", "payment")
    gemini = ("gemini", "*") in open_ and open_[("gemini", "*")] in bad or (
        bool(gemini_models) and all(open_.get(("gemini", m)) in bad for m in gemini_models))
    router = open_.get(("openrouter", "*")) in bad
    return bool(gemini and router)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--labels", default="research_local/recognition_eval/labels.json")
    ap.add_argument("--images", default="research_local/recognition_eval")
    ap.add_argument("--out-dir", default="docs/assessment")
    ap.add_argument("--per-size", type=int, default=2, help="photos per labelled group size (stratified, deterministic)")
    ap.add_argument("--sizes", default="1,2,3,4,5,6")
    ap.add_argument("--max-requests", type=int, default=0, help="stop before a photo once this many LIVE provider requests were used (0 = no cap)")
    ap.add_argument("--stop-after-disrupted", type=int, default=3)
    ap.add_argument("--repeat", action="store_true", help="LIVE only: re-ask the vision model once per photo to measure repeatability")
    ap.add_argument("--simulate", action="store_true", help="mock every provider (offline wiring check; results are NOT scientific)")
    ap.add_argument("--dry-run", action="store_true", help="print the plan and a request estimate; send nothing")
    ap.add_argument("--resume", action="store_true", help="skip photos already completed without provider disruption")
    args = ap.parse_args()

    labels = json.load(open(args.labels, encoding="utf-8"))
    sizes = [int(s) for s in args.sizes.split(",") if s.strip()]
    chosen = plan(labels, args.per_size, sizes)
    mode_name = "simulated" if args.simulate else "live"
    jsonl = os.path.join(args.out_dir, f"coverage_{mode_name}.jsonl")
    done = load_done(jsonl) if args.resume else {}

    if args.dry_run:
        est = sum(estimate_requests(n, args.repeat) for _, n in chosen)
        print(json.dumps({"mode": "dry-run", "photos": len(chosen), "by_size": dict(collections.Counter(n for _, n in chosen)),
                          "estimated_live_requests": est, "note": "estimate only; sends nothing", "would_write": jsonl,
                          "already_done_valid": sum(1 for k, _ in chosen if k in done and not done[k].get("provider_disruption"))}, indent=1))
        return 0

    if args.simulate:
        install_simulation()
    os.makedirs(args.out_dir, exist_ok=True)
    stop, disrupted_run, used = None, 0, 0
    with open(jsonl, "a", encoding="utf-8") as sink:
        for key, n in chosen:
            if key in done and not done[key].get("provider_disruption"):
                continue
            if not args.simulate and providers_exhausted():
                stop = "all providers quota-exhausted (circuit open); completed photos are kept, resume later"
                break
            if args.max_requests and used >= args.max_requests:
                stop = f"request budget reached ({used}/{args.max_requests})"
                break
            rec = run_photo(os.path.join(args.images, key), "single" if n == 1 else "multiple", args.repeat, args.simulate)
            rec["labelled"] = n
            used += rec.get("provider_requests", 0)
            sink.write(json.dumps(rec) + "\n")
            sink.flush()
            os.fsync(sink.fileno())
            print(key, "labelled", n, "verified", rec.get("verified"), "requests", rec.get("provider_requests"),
                  "DISRUPTED" if rec["provider_disruption"] else "", rec.get("not_accepted") or rec.get("assessment_error") or "", flush=True)
            disrupted_run = disrupted_run + 1 if rec["provider_disruption"] else 0
            if not args.simulate and disrupted_run >= args.stop_after_disrupted:
                stop = f"{disrupted_run} consecutive photos were disrupted by provider quota/outage"
                break
    records = list(load_done(jsonl).values())
    summary = {"mode": mode_name, "meaning": ("SIMULATED providers: pipeline wiring only, no scientific meaning" if args.simulate
                                                else "LIVE providers: coverage, not accuracy; weights are unvalidated visual estimates"),
               "stopped_early": stop, "live_requests_this_run": used, **summarise(records)}
    json.dump(summary, open(os.path.join(args.out_dir, f"coverage_{mode_name}_summary.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps(summary, indent=1)[:3500])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
