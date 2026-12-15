"""Scan photographs in history: the thumbnail is the scan's own photo, only its owner can open it, a missing file degrades
to "no photo" instead of an error, deleting a scan removes its files (but never one another record still uses), and the
durable copy is used when the local disk lost the file. Real routers and SQL (in-memory SQLite), real image files in a
temporary folder; only the caller's identity and the Cloudinary calls are replaced."""
import io

import pytest
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import models.activity_log, models.ai_prediction, models.chicken_image, models.detected_chicken, models.farm  # noqa: F401,E401
import models.journal_entry, models.notification, models.research_sample, models.scan_photo, models.user  # noqa: F401,E401
from database.base import Base
from database.database import get_db
from middleware.auth_middleware import get_current_user_id
from models.chicken_image import ChickenImage
from models.detected_chicken import DetectedChicken
from models.farm import Farm
from models.scan_photo import ScanPhoto
from models.scan_session import ScanSession, ScanType
from models.scan_summary import ScanSummary
from routes import scan_photo_route, scan_session_route, scan_summary_route
from utils import photo_storage

ME = {"X-Test-User": "1"}
OTHER = {"X-Test-User": "2"}


def jpeg(width=1600, height=900, color=(200, 120, 40)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (width, height), color).save(buffer, format="JPEG")
    return buffer.getvalue()


@pytest.fixture()
def env(tmp_path, monkeypatch):
    photos = tmp_path / "chicken_images"
    photos.mkdir()
    monkeypatch.setattr(photo_storage, "_UPLOAD_ROOT", str(photos.resolve()))
    monkeypatch.setattr(photo_storage, "THUMB_DIR", str(tmp_path / "thumbs"))
    monkeypatch.setattr(photo_storage, "durable_enabled", lambda: False)

    (photos / "group.jpg").write_bytes(jpeg())
    (photos / "single.jpg").write_bytes(jpeg(800, 600, (30, 90, 160)))
    (photos / "theirs.jpg").write_bytes(jpeg(640, 480, (10, 10, 10)))
    (photos / "crop.jpg").write_bytes(jpeg(300, 300, (5, 200, 5)))

    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    Local = sessionmaker(bind=engine)
    with Local() as s:
        s.add_all([
            Farm(id=1, user_id=1, farm_name="Mine", location="x", capacity=10, image_url="https://cdn.example/farm.jpg"),
            Farm(id=2, user_id=2, farm_name="Theirs", location="x", capacity=10),
            ScanSession(id=1, farm_id=1, scan_type=ScanType.WEBCAM),     # group photo with two detections + a crop
            ScanSession(id=2, farm_id=1, scan_type=ScanType.UPLOAD),     # photo row but the file is gone
            ScanSession(id=3, farm_id=1, scan_type=ScanType.UPLOAD),     # no photo at all
            ScanSession(id=4, farm_id=2, scan_type=ScanType.UPLOAD),     # someone else's
            ScanSummary(id=1, scan_session_id=1, total_detected=2), ScanSummary(id=2, scan_session_id=2, total_detected=1),
            ScanSummary(id=3, scan_session_id=3, total_detected=1), ScanSummary(id=4, scan_session_id=4, total_detected=1),
            ScanPhoto(id=11, scan_session_id=1, angle="FRONT", image_url="/static/uploads/chicken_images/group.jpg"),
            ScanPhoto(id=12, scan_session_id=2, angle="FRONT", image_url="/static/uploads/chicken_images/gone.jpg"),
            ScanPhoto(id=14, scan_session_id=4, angle="FRONT", image_url="/static/uploads/chicken_images/theirs.jpg"),
            DetectedChicken(id=21, scan_session_id=1, scan_photo_id=11, tracking_id=1, confidence=0.9,
                            bounding_box_x=400, bounding_box_y=450, bounding_box_width=200, bounding_box_height=300),
            DetectedChicken(id=22, scan_session_id=1, scan_photo_id=11, tracking_id=2, confidence=0.8,
                            bounding_box_x=1000, bounding_box_y=450, bounding_box_width=240, bounding_box_height=320),
            DetectedChicken(id=24, scan_session_id=4),
            ChickenImage(id=31, detected_chicken_id=21, image_type="FRONT", image_url="/static/uploads/chicken_images/crop.jpg"),
        ])
        s.commit()

    app = FastAPI()
    for module in (scan_photo_route, scan_session_route, scan_summary_route):
        app.include_router(module.router)

    def db():
        with Local() as session:
            yield session

    app.dependency_overrides[get_db] = db
    app.dependency_overrides[get_current_user_id] = lambda request=None: 1
    def caller(request: Request) -> int:
        return int(request.headers.get("X-Test-User", "1"))
    app.dependency_overrides[get_current_user_id] = caller
    return TestClient(app, raise_server_exceptions=False), Local, photos


def history(client, headers=ME):
    return {item["scan_session_id"]: item for item in client.get("/api/scan-summaries/history/me", headers=headers).json()}


# ------------------------------------------------------------------------------------------------ the root cause
def test_history_thumbnail_is_the_scans_own_photo_never_the_farm_picture(env):
    client, _, _ = env
    rows = history(client)
    assert rows[1]["thumbnail_url"] == "/api/scan-sessions/1/photos/11/file?size=thumb"
    assert rows[1]["photo_url"] == "/api/scan-sessions/1/photos/11/file?size=full"
    assert all("cdn.example" not in (row["thumbnail_url"] or "") for row in rows.values())


def test_a_scan_without_a_readable_photo_has_no_thumbnail_instead_of_a_broken_one(env):
    client, _, _ = env
    rows = history(client)
    assert rows[2]["thumbnail_url"] is None       # row exists, file is gone
    assert rows[3]["thumbnail_url"] is None       # never had a photo
    assert rows[2]["total_detected"] == 1         # the rest of the record is untouched


# ------------------------------------------------------------------------------------------------ serving
def test_thumbnail_is_small_and_full_is_the_untouched_original(env):
    client, _, photos = env
    thumb = client.get("/api/scan-sessions/1/photos/11/file?size=thumb", headers=ME)
    assert thumb.status_code == 200 and thumb.headers["content-type"] == "image/jpeg"
    assert thumb.headers["cache-control"].startswith("private")
    assert max(Image.open(io.BytesIO(thumb.content)).size) <= 240
    full = client.get("/api/scan-sessions/1/photos/11/file?size=full", headers=ME)
    assert full.content == (photos / "group.jpg").read_bytes()             # bit-for-bit, never re-encoded


def test_every_chicken_crop_is_served_to_its_owner(env):
    client, _, _ = env
    assert client.get("/api/chicken-images/31/file", headers=ME).status_code == 200


def test_another_farmer_cannot_open_photos_or_crops(env):
    client, _, _ = env
    assert client.get("/api/scan-sessions/1/photos/11/file", headers=OTHER).status_code == 404
    assert client.get("/api/scan-sessions/1/photos", headers=OTHER).status_code == 404
    assert client.get("/api/chicken-images/31/file", headers=OTHER).status_code == 404
    assert client.get("/api/scan-sessions/4/photos/14/file", headers=ME).status_code == 404
    assert 4 not in history(client)


def test_a_photo_id_from_a_different_scan_is_refused(env):
    client, _, _ = env
    assert client.get("/api/scan-sessions/1/photos/14/file", headers=ME).status_code == 404   # exists, but not in scan 1
    assert client.get("/api/scan-sessions/3/photos/11/file", headers=ME).status_code == 404


def test_a_stored_path_can_never_point_outside_the_photo_folder(env, tmp_path):
    client, Local, _ = env
    (tmp_path / "secret.jpg").write_bytes(jpeg(100, 100))
    with Local() as s:
        s.get(ScanPhoto, 12).image_url = "../../secret.jpg"
        s.commit()
    assert client.get("/api/scan-sessions/2/photos/12/file", headers=ME).status_code == 404
    assert photo_storage.local_path("/static/uploads/chicken_images/../../secret.jpg").endswith("secret.jpg")
    assert photo_storage.local_path("/static/uploads/chicken_images/../../secret.jpg").startswith(photo_storage._UPLOAD_ROOT)
    assert photo_storage.local_path("/x/.hidden.jpg") is None
    assert photo_storage.local_path("/x/notes.txt") is None


def test_unknown_size_is_rejected(env):
    client, _, _ = env
    assert client.get("/api/scan-sessions/1/photos/11/file?size=huge", headers=ME).status_code == 422


# ------------------------------------------------------------------------------------------------ preview data
def test_photo_list_carries_size_and_the_stored_detections_only(env):
    client, _, _ = env
    body = client.get("/api/scan-sessions/1/photos", headers=ME).json()
    assert len(body) == 1
    photo = body[0]
    assert (photo["width"], photo["height"], photo["available"]) == (1600, 900, True)
    assert [d["tracking_id"] for d in photo["detections"]] == [1, 2]
    assert photo["detections"][0]["bounding_box"] == {"x": 400.0, "y": 450.0, "width": 200.0, "height": 300.0}
    assert client.get("/api/scan-sessions/2/photos", headers=ME).json()[0]["available"] is False
    assert client.get("/api/scan-sessions/3/photos", headers=ME).json() == []


# ------------------------------------------------------------------------------------------------ deletion
def test_deleting_a_scan_removes_its_files_but_not_ones_another_record_uses(env):
    client, Local, photos = env
    with Local() as s:   # the crop file is also referenced by a second scan's record
        s.add(ChickenImage(id=32, detected_chicken_id=22, image_type="FRONT", image_url="/static/uploads/chicken_images/single.jpg"))
        s.add(ScanPhoto(id=15, scan_session_id=3, angle="FRONT", image_url="/static/uploads/chicken_images/single.jpg"))
        s.commit()
    client.get("/api/scan-sessions/1/photos/11/file?size=thumb", headers=ME)          # builds a cached thumbnail
    assert client.delete("/api/scan-sessions/1", headers=ME).status_code == 204
    assert not (photos / "group.jpg").exists()                  # the scan's own photo is gone
    assert not (photos / "crop.jpg").exists()                   # and its crop
    assert (photos / "single.jpg").exists()                     # still used by scan 3: kept
    assert (photos / "theirs.jpg").exists()                     # somebody else's: untouched
    assert not list((photos.parent / "thumbs").glob("group_*"))


def test_a_failed_storage_cleanup_never_undoes_the_deletion(env, monkeypatch):
    client, Local, _ = env
    monkeypatch.setattr(photo_storage, "purge", lambda urls: (_ for _ in ()).throw(RuntimeError("disk error")))
    assert client.delete("/api/scan-sessions/1", headers=ME).status_code == 204
    with Local() as s:
        assert s.get(ScanSession, 1) is None


# ------------------------------------------------------------------------------------------------ durable copy
def test_a_photo_missing_from_disk_is_restored_from_the_durable_copy(env, monkeypatch):
    client, _, photos = env
    original = jpeg(1280, 720, (1, 2, 3))
    monkeypatch.setattr(photo_storage, "durable_enabled", lambda: True)
    monkeypatch.setattr(photo_storage, "_download", lambda url: original if "gone" in url else None)
    assert history(client)[2]["thumbnail_url"] is not None      # expected to exist durably, so it is offered
    r = client.get("/api/scan-sessions/2/photos/12/file?size=full", headers=ME)
    assert r.status_code == 200 and r.content == original
    assert (photos / "gone.jpg").read_bytes() == original       # back on disk for the analysis and later requests


def test_a_corrupt_durable_copy_is_not_written_to_disk(env, monkeypatch):
    client, _, photos = env
    monkeypatch.setattr(photo_storage, "durable_enabled", lambda: True)
    monkeypatch.setattr(photo_storage, "_download", lambda url: b"<html>not an image</html>")
    assert client.get("/api/scan-sessions/2/photos/12/file?size=full", headers=ME).status_code == 404
    assert not (photos / "gone.jpg").exists()


def test_saving_a_photo_makes_a_background_copy(tmp_path, monkeypatch):
    from utils import image_storage
    monkeypatch.setattr(image_storage, "UPLOAD_DIR", str(tmp_path))
    copied = []
    monkeypatch.setattr(photo_storage, "mirror_in_background", copied.append)
    url = image_storage.save_compressed_image(jpeg(400, 300), preserve_pixels=True)
    assert copied == [url] and (tmp_path / url.rsplit("/", 1)[1]).exists()


def test_durable_storage_is_off_without_credentials(monkeypatch):
    monkeypatch.undo()
    for key in ("CLOUDINARY_CLOUD_NAME", "CLOUDINARY_API_KEY", "CLOUDINARY_API_SECRET"):
        monkeypatch.delenv(key, raising=False)
    assert photo_storage.durable_enabled() is False
    assert photo_storage.mirror("/static/uploads/chicken_images/group.jpg") is False


# ------------------------------------------------------------------------------------------------ public static files
def test_private_photo_folders_are_not_served_as_public_static_files(tmp_path):
    import main
    (tmp_path / "uploads" / "chicken_images").mkdir(parents=True)
    (tmp_path / "uploads" / "chicken_images" / "a.jpg").write_bytes(jpeg(10, 10))
    (tmp_path / "debug_uploads").mkdir()
    (tmp_path / "debug_uploads" / "d.jpg").write_bytes(jpeg(10, 10))
    (tmp_path / "farm-images").mkdir()
    (tmp_path / "farm-images" / "f.jpg").write_bytes(jpeg(10, 10))
    app = FastAPI()
    app.mount("/static", main.PublicStaticFiles(directory=str(tmp_path)), name="static")
    client = TestClient(app)
    assert client.get("/static/uploads/chicken_images/a.jpg").status_code == 404
    assert client.get("/static/debug_uploads/d.jpg").status_code == 404
    assert client.get("/static/farm-images/f.jpg").status_code == 200
    assert StaticFiles  # (plain StaticFiles would have served the first two)
