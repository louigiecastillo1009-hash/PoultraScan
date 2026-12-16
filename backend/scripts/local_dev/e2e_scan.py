"""End-to-end check through the REAL running local backend (default http://127.0.0.1:8000), using the normal endpoints a browser uses:
register/login -> farm -> scan session -> POST /api/detection/count -> POST /api/ai/predict -> measurements -> history.

Refuses to run against anything but a loopback host, and requires the backend to report an isolated local database.
The test account lives only in the isolated local MySQL; its generated password is written to
research_local/local_test_account.txt (git-ignored) and is never printed.

    python scripts/local_dev/e2e_scan.py PHOTO [--base URL] [--expect-count N] [--mode multiple]
"""
from __future__ import annotations

import argparse
import json
import os
import secrets
import sys
import urllib.parse

import pymysql
import requests

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ACCOUNT_FILE = os.path.join(BACKEND, "research_local", "local_test_account.txt")
EMAIL = "local.tester@poultryscan.dev"
checks: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    checks.append((name, bool(ok), detail))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f" - {detail}" if detail else ""), flush=True)


def account() -> tuple[str, str]:
    if os.path.exists(ACCOUNT_FILE):
        d = dict(line.split("=", 1) for line in open(ACCOUNT_FILE, encoding="utf-8").read().splitlines() if "=" in line)
        return d["email"], d["password"]
    pw = "Aa1!" + secrets.token_urlsafe(12)
    os.makedirs(os.path.dirname(ACCOUNT_FILE), exist_ok=True)
    open(ACCOUNT_FILE, "w", encoding="utf-8").write(f"email={EMAIL}\npassword={pw}\nnote=local isolated database only\n")
    return EMAIL, pw


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("photo")
    ap.add_argument("--base", default="http://127.0.0.1:8000")
    ap.add_argument("--expect-count", type=int, default=None)
    ap.add_argument("--mode", default="multiple")
    ap.add_argument("--dump", default="")
    a = ap.parse_args()
    host = urllib.parse.urlparse(a.base).hostname
    if host not in ("127.0.0.1", "localhost"):
        print("refusing: this script only talks to a loopback backend")
        return 2
    s = requests.Session()
    rt = s.get(a.base + "/local-dev/runtime", timeout=10).json()
    print("runtime:", {k: rt[k] for k in ("mode", "git_head", "weak_verification_enabled", "has_verify_weak", "providers")})
    check("backend is the isolated local database", rt["database"]["isolated_local"])
    check("backend contains weak-detection recovery and it is enabled", rt["has_verify_weak"] and rt["weak_verification_enabled"])

    email, pw = account()
    r = s.post(a.base + "/api/auth/register", json={"fullname": "Local Tester", "username": "localtester", "email": email, "password": pw})
    if r.status_code in (200, 201):
        db = pymysql.connect(host="127.0.0.1", port=3307, user="root", password="", database="poultryscan_local")
        with db.cursor() as c:
            c.execute("UPDATE users SET email_verified_at = NOW() WHERE email=%s", (email,))
        db.commit(); db.close()
    r = s.post(a.base + "/api/auth/login", json={"email": email, "password": pw})
    check("login", r.status_code == 200, f"{r.status_code}")
    if r.status_code != 200:
        print(r.text[:300]); return 1
    token = r.json().get("access_token")
    s.headers["Authorization"] = f"Bearer {token}"
    farms = s.get(a.base + "/api/farms/me").json()
    farm = farms[0] if isinstance(farms, list) and farms else s.post(a.base + "/api/farms/", data={"farm_name": "Local Test Farm", "location": "local", "capacity": 100}).json()["farm"]
    sess = s.post(a.base + "/api/scan-sessions/", json={"farm_id": farm["id"], "scan_type": "UPLOAD", "client_request_id": "e2e-" + secrets.token_hex(6)}).json()
    sid = (sess.get("session") or sess)["id"]
    with open(a.photo, "rb") as f:
        det = s.post(a.base + "/api/detection/count", data={"scan_session_id": sid, "angle": "FRONT", "mode": a.mode},
                     files={"image": (os.path.basename(a.photo), f, "image/jpeg")}, timeout=300)
    check("detection endpoint", det.status_code == 200, f"{det.status_code}")
    if det.status_code != 200:
        print(det.text[:600]); return 1
    d = det.json()
    dets = d.get("detections") or []
    print("detection keys:", sorted(d.keys()))
    n = d.get("total_chickens")
    check("verified count", a.expect_count is None or n == a.expect_count, f"total_chickens={n} (expected {a.expect_count})")
    check("every verified chicken is READY (nothing removed by framing/eligibility)", all(x.get("validation_status") == "READY" for x in dets),
          str([x.get("validation_status") for x in dets]))
    W, H = d.get("image_width"), d.get("image_height")
    inside = all(x["bounding_box"]["x"] >= 0 and x["bounding_box"]["y"] >= 0 and x["bounding_box"]["x"] + x["bounding_box"]["width"] <= W + 1
                 and x["bounding_box"]["y"] + x["bounding_box"]["height"] <= H + 1 for x in dets)
    check("bounding boxes lie inside the analysed image", inside, f"{W}x{H}")
    wv = (d.get("count_audit") or {}).get("weak_verification") or {}
    print(f"  info: weak verification examined={wv.get('examined')} verified={wv.get('verified')} not_verified={wv.get('not_verified')}")
    pred = s.post(a.base + "/api/ai/predict", data={"scan_session_id": sid, "image_type": "FRONT"}, timeout=600)
    check("assessment endpoint", pred.status_code == 200, f"{pred.status_code}")
    if pred.status_code != 200:
        print(pred.text[:800]); return 1
    p = pred.json()
    sp = s.get(a.base + "/api/ai/session/" + str(sid)).json()
    summ = s.get(a.base + "/api/scan-summaries/session/" + str(sid))
    hist = s.get(a.base + "/api/scan-summaries/history/me")
    chickens = p["chickens"]
    ids = [c["detected_chicken_id"] for c in chickens]
    check("one independent result per verified chicken", len(chickens) == n and len(set(ids)) == n, f"results={len(chickens)} unique_ids={len(set(ids))}")
    check("result tracking ids match the drawn boxes", sorted(c["tracking_id"] for c in chickens) == sorted(x["tracking_id"] for x in dets))
    check("totals are consistent", p["total_chickens"] == n == p["total_detected"] == p["verified_count"] and not p["skipped_chickens"],
          f"total={p['total_chickens']} detected={p['total_detected']} verified={p['verified_count']} skipped={len(p['skipped_chickens'])}")
    check("no unnecessary rescan requests", p["needs_rescan_count"] == 0, f"needs_rescan_count={p['needs_rescan_count']}")
    check("providers did not report an outage", p["quota_exhausted"] is False, str(p.get("quota_message"))[:80])
    weighed = [c for c in chickens if c.get("effective_weight") is not None]
    check("weighed_count matches the chickens that have a weight", p["weighed_count"] == len(weighed), f"{p['weighed_count']} vs {len(weighed)}")
    fat_ok = all((c["fat_oil"] or {}).get("estimated_fat_g") is not None and (c["fat_oil"] or {}).get("estimated_oil_ml") is not None for c in weighed)
    check("every valid weight automatically has fat and oil estimates", fat_ok, f"{len(weighed)} weighed" + ("  (VACUOUS: nothing was weighed)" if not weighed else ""))
    unweighed_explained = all(c.get("weight_status", {}).get("reasons") and (c["fat_oil"] or {}).get("status") == "WEIGHT_UNAVAILABLE"
                              for c in chickens if c.get("effective_weight") is None)
    check("a chicken without a weight says why and shows no invented fat/oil", unweighed_explained)
    check("group weight equals the sum of the individual weights",
          abs(p["total_weight"] - round(sum(c["effective_weight"] or 0 for c in chickens), 2)) < 0.011, f"{p['total_weight']}")
    check("group oil equals the sum of the individual oil",
          abs(p["total_oil_ml"] - round(sum(c["effective_oil_ml"] or 0 for c in chickens), 2)) < 0.011, f"{p['total_oil_ml']}")
    check("reloaded session results match the live results", [c["detected_chicken_id"] for c in sp] == ids and
          [c["effective_weight"] for c in sp] == [c["effective_weight"] for c in chickens])
    check("scan summary row matches", summ.status_code == 200 and summ.json().get("total_detected") == n, str(summ.json().get("total_detected") if summ.status_code == 200 else summ.status_code))
    mine = [h for h in (hist.json() if hist.status_code == 200 else []) if h.get("scan_session_id") == sid]
    check("scan history entry matches and is not failed", len(mine) == 1 and mine[0].get("total_detected") == n and mine[0].get("status") != "FAILED",
          str({k: mine[0].get(k) for k in ("total_detected", "status")} if mine else "missing"))
    weak = [c for c in chickens if c.get("detection_basis") == "weak_detector_verified"]
    check("the recovered chicken is present in the results and marked", len(weak) == (wv.get("verified") or 0), f"{len(weak)} marked")
    print("  per chicken:")
    for c in chickens:
        fo = c.get("fat_oil") or {}
        print(f"    #{c['tracking_id']} {c['validation_status']} weight={c['effective_weight']} method={c.get('weight_method')} "
              f"fat_g={fo.get('estimated_fat_g')} oil_ml={fo.get('estimated_oil_ml')} basis={c.get('detection_basis')} "
              f"visibility={(c.get('visibility') or {}).get('level')} trace={'yes' if c.get('weight_trace') else 'no'}")
    out = {"runtime": rt, "detection": d, "prediction": p, "session_predictions": sp,
           "summary": summ.json() if summ.status_code == 200 else summ.text, "history": hist.json() if hist.status_code == 200 else hist.text}
    if a.dump:
        json.dump(out, open(a.dump, "w", encoding="utf-8"), indent=1, default=str)
    bad = [c for c in checks if not c[1]]
    print(f"\n{len(checks) - len(bad)}/{len(checks)} checks passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
