"""
Where scan photographs live and how they are read back.

Every photograph the app saves (the source photo of a scan and each chicken crop) is written once by
``utils.image_storage.save_compressed_image`` under ``static/uploads/chicken_images``. That folder is the working copy:
the analysis reads it again later to crop each bird. On a host with an ephemeral disk it disappears at every redeploy,
so when Cloudinary (already used for farm images) is configured a private copy is also uploaded there and the local file
is restored from it on demand. Nothing in this module re-analyses a photograph.

* Names are random, never taken from the user, and only the base name of a stored URL is ever used to build a path.
* Cloudinary copies use delivery type ``authenticated``: they cannot be opened without a signed URL made by the server.
* Thumbnails are derived data (a smaller JPEG of the stored file) cached outside ``static/`` and rebuilt when missing.
"""
from __future__ import annotations

import io
import logging
import os
import threading

from PIL import Image, ImageOps

from utils.image_storage import UPLOAD_DIR

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
THUMB_SIZES = {"thumb": 240, "medium": 960}
THUMB_QUALITY = 78
THUMB_DIR = os.path.join("storage", "scan_thumbs")
CLOUD_FOLDER = "poultrascan/scan-photos"

_UPLOAD_ROOT = os.path.realpath(UPLOAD_DIR)


# ── locating files ───────────────────────────────────────────────────────────────────────────────────────────────────
def local_path(image_url: str | None) -> str | None:
    """Disk path of a stored photo, or None when the value could point anywhere else.
    ``/static/uploads/chicken_images/ab12.jpg`` -> ``<upload dir>/ab12.jpg``. Folders in the stored value are ignored."""
    if not image_url:
        return None
    name = os.path.basename(str(image_url).replace("\\", "/"))
    if not name or name.startswith(".") or os.path.splitext(name)[1].lower() not in ALLOWED_EXTENSIONS:
        return None
    path = os.path.realpath(os.path.join(_UPLOAD_ROOT, name))
    return path if os.path.dirname(path) == _UPLOAD_ROOT else None


def _stem(image_url: str) -> str:
    return os.path.splitext(os.path.basename(str(image_url).replace("\\", "/")))[0]


def exists_locally(image_url: str | None) -> bool:
    path = local_path(image_url)
    return bool(path and os.path.isfile(path))


# ── durable copy (Cloudinary) ────────────────────────────────────────────────────────────────────────────────────────
def durable_enabled() -> bool:
    if os.getenv("SCAN_PHOTO_DURABLE_STORAGE", "true").strip().lower() in ("0", "false", "no", "off"):
        return False
    return all(os.getenv(key) for key in ("CLOUDINARY_CLOUD_NAME", "CLOUDINARY_API_KEY", "CLOUDINARY_API_SECRET"))


def _cloudinary():
    import cloudinary  # noqa: F401
    import utils.cloudinary_upload  # noqa: F401  (configures the client from the environment)
    return cloudinary


def _public_id(image_url: str) -> str:
    return f"{CLOUD_FOLDER}/{_stem(image_url)}"


def mirror(image_url: str) -> bool:
    """Upload the stored file as a private asset. Safe to call twice (same name, no overwrite). Never raises."""
    path = local_path(image_url)
    if not durable_enabled() or not path or not os.path.isfile(path):
        return False
    try:
        _cloudinary()
        import cloudinary.uploader
        cloudinary.uploader.upload(
            path, public_id=_public_id(image_url), type="authenticated", resource_type="image",
            overwrite=False, unique_filename=False, use_filename=False,
        )
        return True
    except Exception:  # the local copy is still good; the audit script can mirror it later
        logger.warning("could not copy %s to durable storage", os.path.basename(path), exc_info=True)
        return False


def mirror_in_background(image_url: str) -> None:
    """Keeps the upload off the request path: a scan must not wait for a second network hop."""
    if durable_enabled():
        threading.Thread(target=mirror, args=(image_url,), daemon=True, name="photo-mirror").start()


def _download(image_url: str) -> bytes | None:
    import httpx
    _cloudinary()
    from cloudinary.utils import cloudinary_url
    url, _ = cloudinary_url(_public_id(image_url), type="authenticated", sign_url=True, secure=True,
                            format=os.path.splitext(str(image_url))[1].lstrip(".").lower() or "jpg")
    response = httpx.get(url, timeout=20)
    if response.status_code != 200 or not response.content:
        return None
    return response.content


def restore(image_url: str) -> bool:
    """Bring a photo back to disk from the durable copy. Only real images are written."""
    path = local_path(image_url)
    if not durable_enabled() or not path:
        return False
    try:
        data = _download(image_url)
        if not data:
            return False
        with Image.open(io.BytesIO(data)) as probe:
            probe.verify()
        os.makedirs(_UPLOAD_ROOT, exist_ok=True)
        tmp = f"{path}.{threading.get_ident()}.part"
        with open(tmp, "wb") as handle:
            handle.write(data)
        os.replace(tmp, path)
        return True
    except Exception:
        logger.warning("could not restore %s from durable storage", os.path.basename(str(image_url)), exc_info=True)
        return False


def resolve(image_url: str | None) -> str | None:
    """Path of a readable stored photo (restoring it first when only the durable copy is left), else None."""
    path = local_path(image_url)
    if not path:
        return None
    if os.path.isfile(path) or restore(image_url):
        return path if os.path.isfile(path) else None
    return None


def probably_available(image_url: str | None) -> bool:
    """Cheap check used by list endpoints: on disk, or a durable copy is expected to exist."""
    return bool(local_path(image_url)) and (exists_locally(image_url) or durable_enabled())


# ── derived files ────────────────────────────────────────────────────────────────────────────────────────────────────
def dimensions(path: str) -> tuple[int, int] | None:
    """Pixel size of the stored file, read from the header only."""
    try:
        with Image.open(path) as image:
            return image.size
    except Exception:
        return None


def derived_jpeg(path: str, size_key: str) -> bytes:
    """A smaller JPEG of the stored photo, cached on disk. The stored file itself is never modified."""
    longest = THUMB_SIZES[size_key]
    os.makedirs(THUMB_DIR, exist_ok=True)
    cached = os.path.join(THUMB_DIR, f"{os.path.splitext(os.path.basename(path))[0]}_{longest}.jpg")
    if os.path.isfile(cached):
        with open(cached, "rb") as handle:
            return handle.read()
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
        image.thumbnail((longest, longest), Image.LANCZOS)
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=THUMB_QUALITY, optimize=True)
    data = buffer.getvalue()
    tmp = f"{cached}.{threading.get_ident()}.part"
    with open(tmp, "wb") as handle:
        handle.write(data)
    os.replace(tmp, cached)
    return data


# ── removal ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def purge(image_urls: list[str]) -> int:
    """Remove files that no record refers to any more: working copy, cached thumbnails, durable copy. Never raises.
    The caller decides which URLs are unreferenced; only files inside the photo folder can be removed here."""
    removed = 0
    for url in dict.fromkeys(u for u in image_urls if u):
        path = local_path(url)
        if not path:
            continue
        try:
            if os.path.isfile(path):
                os.remove(path)
                removed += 1
            stem = os.path.splitext(os.path.basename(path))[0]
            for longest in THUMB_SIZES.values():
                cached = os.path.join(THUMB_DIR, f"{stem}_{longest}.jpg")
                if os.path.isfile(cached):
                    os.remove(cached)
            if durable_enabled():
                _cloudinary()
                import cloudinary.uploader
                cloudinary.uploader.destroy(_public_id(url), type="authenticated", resource_type="image")
        except Exception:
            logger.warning("could not fully remove %s", os.path.basename(path), exc_info=True)
    return removed
