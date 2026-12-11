"""Read-only inventory of the Mendeley "Broiler weights of Cobb Avian" download.

Lists every RAR archive's entries with 7-Zip (nothing is extracted, nothing in the dataset folder is
touched) and writes one CSV row per photo to research_local/ (git-ignored). Capture timestamps are
parsed from the phone's file names (IMG_YYYYMMDD_HHMMSS, written in Arabic-Indic digits).

Usage (from backend/):
    python scripts/inventory_cobb_dataset.py "<dataset folder containing the .rar files>"
"""
from __future__ import annotations

import csv
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime

SEVEN_ZIP = os.getenv("SEVEN_ZIP", r"C:\Program Files\7-Zip\7z.exe")
ARABIC_INDIC = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
STAMP = re.compile(r"(\d{8})_(\d{6})")


def parse_stamp(name: str):
    m = STAMP.search(name.translate(ARABIC_INDIC))
    if not m:
        return None
    try:
        return datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S")
    except ValueError:
        return None


def list_archive(path: str) -> list[dict]:
    out = subprocess.run([SEVEN_ZIP, "l", "-slt", "-sccUTF-8", path], capture_output=True, text=True,
                         encoding="utf-8", errors="replace", check=True).stdout
    entries, cur = [], {}
    for line in out.splitlines():
        if not line.strip():
            if cur.get("Path") and "Folder" in cur:
                entries.append(cur)
            cur = {}
            continue
        if " = " in line:
            key, _, value = line.partition(" = ")
            cur[key] = value
    if cur.get("Path") and "Folder" in cur:
        entries.append(cur)
    return [e for e in entries if e.get("Folder") == "-"]          # files only


def main(argv=None) -> int:
    root = (argv or sys.argv[1:])[0]
    rows = []
    for name in sorted(os.listdir(root)):
        if not name.lower().endswith(".rar"):
            continue
        for e in list_archive(os.path.join(root, name)):
            parts = e["Path"].replace("\\", "/").split("/")
            stamp = parse_stamp(parts[-1])
            rows.append({
                "archive": name, "top_folder": parts[0], "sub_folders": "/".join(parts[1:-1]),
                "file": parts[-1], "size_bytes": int(e.get("Size") or 0),
                "captured": stamp.isoformat() if stamp else "", "ext": os.path.splitext(parts[-1])[1].lower(),
            })
    os.makedirs("research_local", exist_ok=True)
    with open("research_local/cobb_inventory.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    per = defaultdict(list)
    for r in rows:
        per[r["archive"]].append(r)
    print(f"archives={len(per)} files={len(rows)} extensions={dict(Counter(r['ext'] for r in rows))}")
    print("files per archive:", dict(Counter(len(v) for v in per.values()).most_common(12)))
    print("sub-folder names:", dict(Counter(r["sub_folders"] for r in rows).most_common(10)))
    stamps = sorted(r["captured"] for r in rows if r["captured"])
    print("capture range:", stamps[0] if stamps else None, "->", stamps[-1] if stamps else None,
          "| without timestamp:", sum(not r["captured"] for r in rows))
    spans = []
    for v in per.values():
        s = sorted(r["captured"] for r in v if r["captured"])
        if len(s) > 1:
            spans.append((datetime.fromisoformat(s[-1]) - datetime.fromisoformat(s[0])).total_seconds() / 3600)
    if spans:
        spans.sort()
        print(f"hours between first and last photo inside an archive: min={spans[0]:.2f} median={spans[len(spans)//2]:.2f} max={spans[-1]:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
