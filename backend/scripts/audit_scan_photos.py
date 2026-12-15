"""Check which saved scans still have a readable photograph, and optionally copy the surviving files to durable storage.

    python scripts/audit_scan_photos.py              # read-only report
    python scripts/audit_scan_photos.py --mirror     # also upload local photos that have no durable copy yet
    python scripts/audit_scan_photos.py --restore    # also bring missing local files back from the durable copy

A photograph is only ever matched to a scan through the scan_photos / chicken_images row that already names it, so nothing
is guessed, reused for another scan or invented. Records are never changed or deleted and no analysis is run. Files that
are gone everywhere simply stay "missing": the history page shows a neutral placeholder for them.
Run it from the backend folder with the same environment variables the server uses (database and, for --mirror/--restore,
Cloudinary).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv  # noqa: E402

load_dotenv()

from database.database import SessionLocal  # noqa: E402
from models.chicken_image import ChickenImage  # noqa: E402
from models.scan_photo import ScanPhoto  # noqa: E402
from utils import photo_storage  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mirror", action="store_true", help="upload local photos to durable storage")
    parser.add_argument("--restore", action="store_true", help="restore missing local photos from durable storage")
    args = parser.parse_args()
    if (args.mirror or args.restore) and not photo_storage.durable_enabled():
        print("Durable storage is not configured (CLOUDINARY_* variables), so --mirror/--restore cannot run.")
        return 2

    with SessionLocal() as db:
        rows = [("scan photo", r.scan_session_id, r.image_url) for r in db.query(ScanPhoto).all()]
        rows += [("chicken crop", r.detected_chicken_id, r.image_url) for r in db.query(ChickenImage).all()]

    present = missing = invalid = mirrored = restored = 0
    for kind, owner, url in rows:
        if not photo_storage.local_path(url):
            invalid += 1
            print(f"unusable path   {kind} of {owner}: {url!r}")
            continue
        if photo_storage.exists_locally(url):
            present += 1
            if args.mirror and photo_storage.mirror(url):
                mirrored += 1
        elif args.restore and photo_storage.restore(url):
            restored += 1
        else:
            missing += 1
            print(f"missing         {kind} of {owner}: {os.path.basename(url)}")

    print(f"\n{len(rows)} stored images: {present} on disk, {missing} missing, {invalid} unusable paths"
          + (f", {mirrored} copied to durable storage" if args.mirror else "")
          + (f", {restored} restored" if args.restore else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
