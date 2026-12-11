"""Download a small, licence-tracked evaluation set from Wikimedia Commons for chicken recognition.

Used only to MEASURE the detector (never for training). Files and the manifest go to a local,
git-ignored folder; each image's author/licence is recorded in manifest.json. The category of each
image comes from the search query, so labels are NOT trusted: review the contact sheets and write
labels by eye (see scripts/evaluate_recognition.py).

Usage (from backend/):  python scripts/fetch_recognition_eval_set.py --out research_local/recognition_eval
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API = "https://commons.wikimedia.org/w/api.php"
UA = "PoultryScanResearch/1.0 (detector evaluation; contact via repository owner)"

# category -> (is a chicken expected?, search queries)
QUERIES = {
    "broiler_white": (True, ["broiler chickens", "white broiler chicken farm"]),
    "native_free_range": (True, ["native chicken village", "free range chicken backyard", "ayam kampung"]),
    "black_chicken": (True, ["black chicken", "Ayam Cemani"]),
    "brown_red_hen": (True, ["brown hen", "red junglefowl hen", "Rhode Island Red hen"]),
    "rooster": (True, ["rooster standing", "cockerel"]),
    "layer_hens": (True, ["laying hens", "hens in henhouse"]),
    "chicks_young": (True, ["chicks young chickens", "pullet chicken"]),
    "sitting_resting": (True, ["hen sitting", "broody hen", "chicken resting"]),
    "unusual_feathers": (True, ["silkie chicken", "polish chicken crest", "frizzle chicken", "naked neck chicken"]),
    "flock_multiple": (True, ["flock of chickens", "chickens in a yard"]),
    "sick_or_damaged": (True, ["sick chicken", "chicken missing feathers molting"]),
    "other_birds": (False, ["duck", "pigeon", "turkey bird", "goose", "quail", "peacock", "guineafowl", "pheasant"]),
    "humans": (False, ["farmer working", "person portrait outdoors"]),
    "equipment_objects": (False, ["poultry feeder", "tractor farm", "egg tray", "wire fence", "wheelbarrow"]),
    "empty_scenes": (False, ["empty poultry house", "grass field", "farm yard no animals", "wooden shed interior"]),
    "other_animals": (False, ["goat", "cat", "dog", "rabbit"]),
}
PER_QUERY = 4


def get(url: str, timeout: int = 30) -> bytes:
    """GET with polite pacing and backoff: Commons answers 429 to fast clients."""
    for attempt in range(6):
        time.sleep(1.0)
        request = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            if exc.code != 429 or attempt == 5:
                raise
            time.sleep(8 * (attempt + 1))
    raise RuntimeError("unreachable")


def search(query: str, limit: int) -> list[dict]:
    params = {
        "action": "query", "format": "json", "generator": "search", "gsrsearch": f"{query} filetype:bitmap",
        "gsrnamespace": 6, "gsrlimit": limit + 4, "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime",
        "iiurlwidth": 900,
    }
    data = json.loads(get(API + "?" + urllib.parse.urlencode(params)))
    pages = sorted((data.get("query", {}).get("pages", {})).values(), key=lambda p: p.get("index", 0))
    out = []
    for page in pages:
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {})
        licence = (meta.get("LicenseShortName") or {}).get("value", "")
        if info.get("mime") not in ("image/jpeg", "image/png") or not info.get("thumburl"):
            continue
        if not re.search(r"CC|Public domain|PD|GFDL", licence, re.I):
            continue
        out.append({
            "title": page["title"], "url": info["thumburl"], "licence": licence,
            "artist": re.sub(r"<[^>]+>", "", (meta.get("Artist") or {}).get("value", ""))[:120],
            "source": info.get("descriptionurl", ""),
        })
    return out[:limit]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="research_local/recognition_eval")
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)

    jobs, manifest, seen = [], [], set()
    for category, (chicken, queries) in QUERIES.items():
        folder = os.path.join(args.out, category)
        os.makedirs(folder, exist_ok=True)
        for query in queries:
            try:
                results = search(query, PER_QUERY)
            except Exception as exc:  # noqa: BLE001
                print(f"search failed for {query!r}: {exc}", file=sys.stderr)
                continue
            for item in results:
                if item["title"] in seen:
                    continue
                seen.add(item["title"])
                name = f"{len([j for j in jobs if j[0] == category]) + 1:02d}.jpg"
                jobs.append((category, name, item))
                manifest.append({"category": category, "file": f"{category}/{name}", "query": query,
                                 "expect_chicken_by_query": chicken, **{k: item[k] for k in ("title", "licence", "artist", "source")}})

    def download(job):
        category, name, item = job
        path = os.path.join(args.out, category, name)
        try:
            with open(path, "wb") as handle:
                handle.write(get(item["url"]))
            return True
        except Exception as exc:  # noqa: BLE001
            print(f"download failed {item['title']}: {exc}", file=sys.stderr)
            return False

    with ThreadPoolExecutor(max_workers=2) as pool:
        ok = list(pool.map(download, jobs))
    manifest = [m for m, success in zip(manifest, ok) if success]
    with open(os.path.join(args.out, "manifest.json"), "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=1)
    print(f"downloaded {len(manifest)} images into {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
