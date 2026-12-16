# Local end-to-end testing (weak-detection recovery)

Nothing here changes `backend/.env` or `frontend/.env`. The local setup is an override:

- `frontend/.env.local` (git-ignored) sets `VITE_BACKEND_URL=http://localhost:8000`. Delete it to return to the deployed backend.
- `scripts/local_dev/local_server.py` overrides the database (isolated local MySQL on 127.0.0.1:3307, database `poultryscan_local`),
  CORS, and `SCAN_WEAK_VERIFICATION=true` for that process only. The remote database in `backend/.env` is never contacted.

## Commands (three terminals)

```powershell
# 1. isolated local MySQL (keep open)
cd "C:\Users\user\Documents\Poultry Scanner\backend"
powershell -ExecutionPolicy Bypass -File scripts\local_dev\start_local_mysql.ps1

# 2. backend: pick ONE
venv\Scripts\python.exe scripts\local_dev\local_server.py --mode mock    # no network, canned provider answers, spends nothing
venv\Scripts\python.exe scripts\local_dev\local_server.py --mode live    # YOUR providers from backend/.env, spends quota

# 3. frontend
cd "C:\Users\user\Documents\Poultry Scanner\frontend"
npm run dev -- --host localhost --port 5173 --strictPort
```

URLs: app `http://localhost:5173` (use `localhost`, not `127.0.0.1`), API `http://localhost:8000`,
what is actually running `http://localhost:8000/local-dev/runtime` (check `has_verify_weak: true`, `weak_verification_enabled: true`,
`database.isolated_local: true`).

## Logging in

Use the pre-created local account in `backend/research_local/local_test_account.txt` (git-ignored; it exists only in the local
database). Do not register a new account in live mode: that sends a real verification email through Brevo. Google sign-in is not
set up for localhost.

## What was verified (mock mode, real endpoints, three-chicken photo)

`scripts/local_dev/e2e_scan.py PHOTO --expect-count 3` passes 22 of 22: 3 verified chickens (the third recovered at detector score
0.39), all READY, boxes inside the image, 3 independent results with matching tracking ids, group totals equal the sum of the
individual values, session reload, summary and history agree (history status COMPLETED), no rescan requests.

## Limits of that test

- Mock answers are not measurements. Default mock mode returns **no weight**, so no fat/oil appears (a scale-less photo has no
  marker, so only a provider's visual guess can supply a weight). `--mock-weights` gives fixed test weights (1.7/2.0/2.3 kg) only to
  prove each weight automatically gets fat and oil; they say nothing about the chickens.
- The six-chicken and five top-down photos are refused in mock mode ("Unable to verify all chickens"): the feeder and other objects
  need the live vision provider. Test them in live mode.
- Browser UI was not driven (the Chrome extension was not connected). Verified instead: the dev server embeds the local backend URL,
  CORS preflight from `http://localhost:5173` succeeds, and the home page renders.

## Bug found by the end-to-end run and fixed

`visibility`, `weight_trace`, `detection_basis` (and `verified_count`, detection `weak_verified`/`visibility`) were built correctly
but dropped by the response schemas, so the browser never received them. They are now declared in `schemas/ai_prediction_schema.py`
and `schemas/detection_schema.py` (2 tests). **Anything deployed before this change does not return these fields.**

## What to look for in the browser (live)

Three chickens boxed and listed; the third card shows "Detection: The detector was unsure about this chicken, so it was confirmed
with a separate chicken check"; weights and fat/oil on every chicken that has a weight; group totals equal the card sums; the
scan appears once in history with 3.
