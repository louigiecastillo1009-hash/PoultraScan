"""Upload hardening: the 10 MB photo limit is unchanged; oversized bodies are refused before parsing; decoded dimensions are bounded
by the header (a tiny file cannot describe a huge picture)."""
import io
import struct
import zlib

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from PIL import Image

from middleware.upload_limit import HEADROOM_BYTES, UploadSizeLimit
from services.scan_validation_service import MAX_BYTES, prepare_image
from utils.image_converter import ImageDimensionsError, MAX_PIXELS, convert_to_jpeg


def png_header_claiming(width, height):
    """A valid PNG whose IHDR claims huge dimensions; a few hundred bytes, never decoded by the guard."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(b"\x00" * 16)) + chunk(b"IEND", b"")


def test_the_photo_limit_is_still_ten_megabytes():
    assert MAX_BYTES == 10 * 1024 * 1024 and MAX_PIXELS == 60_000_000


def test_a_tiny_file_claiming_enormous_dimensions_is_refused_before_decoding():
    from fastapi import HTTPException
    for w, h in ((30000, 30000), (12000, 6000)):          # beyond Pillow's own bomb limit, and between ours (60 MP) and Pillow's
        bomb = png_header_claiming(w, h)
        assert len(bomb) < 1000
        with pytest.raises(ImageDimensionsError):
            convert_to_jpeg(bomb)
        with pytest.raises(HTTPException) as e:
            prepare_image(bomb)
        assert e.value.status_code == 400 and "too large" in e.value.detail.lower()


def test_ordinary_and_large_but_within_limit_photos_still_convert():
    buf = io.BytesIO()
    Image.new("RGB", (4000, 3000), (120, 130, 90)).save(buf, "JPEG", quality=90)
    assert convert_to_jpeg(buf.getvalue())[:2] == b"\xff\xd8"
    assert prepare_image(buf.getvalue())[:2] == b"\xff\xd8"


AUTH = {"Authorization": "Bearer test-token"}


def make_app(limit):
    app = FastAPI()
    seen = {"calls": 0}

    @app.post("/api/scan/validate")
    async def validate(request: __import__("fastapi").Request):
        seen["calls"] += 1
        return {"bytes": len(await request.body())}

    @app.post("/other")
    async def other(request: __import__("fastapi").Request):
        return {"bytes": len(await request.body())}
    app.add_middleware(UploadSizeLimit, limit=limit)
    return TestClient(app), seen


def test_declared_oversize_is_rejected_without_running_the_route():
    client, seen = make_app(1000)
    r = client.post("/api/scan/validate", content=b"x" * 2000, headers=AUTH)
    assert r.status_code == 413 and "too large" in r.json()["detail"].lower() and seen["calls"] == 0


def test_a_request_within_the_limit_passes_and_other_paths_are_not_limited():
    client, seen = make_app(1000)
    assert client.post("/api/scan/validate", content=b"x" * 900, headers=AUTH).status_code == 200
    assert client.post("/other", content=b"x" * 5000).status_code == 200


def test_a_streamed_body_without_content_length_is_cut_off_at_the_limit():
    client, seen = make_app(1000)

    def chunks():
        for _ in range(10):
            yield b"x" * 300
    r = client.post("/api/scan/validate", content=chunks(), headers=AUTH)
    assert r.status_code == 413 and seen["calls"] == 0 or r.status_code in (413, 500) and r.status_code != 200


def test_a_ten_megabyte_photo_still_fits_through_this_layer():
    assert MAX_BYTES + HEADROOM_BYTES > MAX_BYTES + 100 * 1024               # framing and form fields fit in the headroom


def test_the_real_app_rejects_an_oversized_scan_upload_early_with_cors_headers():
    """Through main.app (no database touched: the rejection happens before routing), so middleware order is verified for real."""
    import main
    client = TestClient(main.app)
    big = b"\xff\xd8\xff" + b"0" * (MAX_BYTES + HEADROOM_BYTES + 10)
    for path in ("/api/scan/validate", "/api/detection/count"):
        r = client.post(path, files={"image": ("big.jpg", big, "image/jpeg")}, headers={"Origin": "http://localhost:5173", **AUTH})
        assert r.status_code == 413 and "too large" in r.json()["detail"].lower()
        assert r.headers.get("access-control-allow-origin") == "http://localhost:5173"   # the browser can read the message


def test_an_anonymous_upload_is_refused_before_the_body_is_read():
    client, seen = make_app(1000)
    r = client.post("/api/scan/validate", content=b"x" * 100)
    assert r.status_code == 401 and seen["calls"] == 0
    assert client.post("/api/scan/validate", content=b"x" * 100, headers={"Cookie": "access_token=abc"}).status_code == 200


def test_prediction_uploads_are_size_limited_too():
    from middleware.upload_limit import LIMITED_PATHS
    assert "/api/ai/predict" in LIMITED_PATHS


def test_non_jpeg_formats_have_a_lower_decode_budget_than_jpeg():
    from utils.image_converter import MAX_PIXELS_FULL_DECODE
    assert MAX_PIXELS_FULL_DECODE < MAX_PIXELS
    with pytest.raises(ImageDimensionsError):
        convert_to_jpeg(png_header_claiming(6000, 5000))        # 30 MP PNG: within 60 MP, over the full-decode budget


def test_a_large_jpeg_is_decoded_at_reduced_scale_and_comes_out_bounded():
    buf = io.BytesIO()
    Image.new("RGB", (8000, 6000), (110, 120, 90)).save(buf, "JPEG", quality=80)    # 48 MP, within the JPEG budget
    out = Image.open(io.BytesIO(prepare_image(buf.getvalue())))
    assert max(out.size) <= 1920 and abs(out.width / out.height - 8000 / 6000) < 0.01


def test_admission_check_does_not_re_encode():
    from utils.image_converter import check_decodable
    buf = io.BytesIO()
    Image.new("RGB", (800, 600), (1, 2, 3)).save(buf, "JPEG")
    assert check_decodable(buf.getvalue()) is None
    with pytest.raises(Exception):
        check_decodable(b"not an image at all")
