"""
Converts any supported image format (PNG, JPG, JPEG) into JPEG bytes.
Kept separate from compression so conversion and compression can be
reused independently elsewhere in the project if needed.
"""

from PIL import Image, ImageOps
import io

# Decoded-pixel ceiling, checked from the file HEADER before any pixel is decoded. A small file can still describe an enormous
# picture (a few KB of PNG can decode to gigabytes), so the byte limit alone does not bound memory. One constant, shared by every
# upload path (scan validation, detection, prediction).
MAX_PIXELS = 60_000_000
# Formats that cannot be decoded at a reduced size (PNG, WebP, BMP...) are decoded in full, ~4 bytes/pixel plus working copies. Measured on
# this stack: a 60 MP JPEG decoded in full costs ~340-460 MB of RAM, more than a small Render instance has. JPEG is therefore decoded at
# reduced scale (see open_bounded) and may be larger; everything else stays at a size a small server can hold.
MAX_PIXELS_FULL_DECODE = 25_000_000


class ImageDimensionsError(ValueError):
    """The image's declared dimensions exceed the decoded-pixel budget for its format."""


def check_pixel_budget(image: "Image.Image") -> None:
    limit = MAX_PIXELS if image.format == "JPEG" else MAX_PIXELS_FULL_DECODE
    if image.width * image.height > limit:
        raise ImageDimensionsError("Image dimensions are too large.")


def open_bounded(contents: bytes, max_side: int | None = None) -> "Image.Image":
    """Open ``contents`` with the pixel budget enforced from the HEADER (nothing decoded yet), then, for JPEG, ask the decoder for the
    smallest reduced-scale decode (1/2, 1/4, 1/8) that still has at least ``max_side`` on the long side. The returned image is lazy
    and ready to load; EXIF rotation and RGB conversion are the caller's. Raises ImageDimensionsError, UnidentifiedImageError or OSError."""
    try:
        image = Image.open(io.BytesIO(contents))      # lazy: reads the header only (Pillow itself refuses > ~179 MP here)
    except Image.DecompressionBombError as exc:
        raise ImageDimensionsError("Image dimensions are too large.") from exc
    check_pixel_budget(image)
    if image.format == "JPEG" and max_side:
        image.draft("RGB", (max_side, max_side))       # DCT-domain downscale: cuts decode memory and time, no quality tricks
    return image


def check_decodable(contents: bytes) -> None:
    """Cheap admission check for an upload: recognised format, within the pixel budget, structurally intact. Decodes NOTHING and
    re-encodes NOTHING, so a photo is lossy-encoded exactly once, by prepare_image. Raises ImageDimensionsError / UnidentifiedImageError /
    OSError like Image.open."""
    image = open_bounded(contents)
    image.verify()


def convert_to_jpeg(contents: bytes) -> bytes:
    image = open_bounded(contents)
    image = ImageOps.exif_transpose(image)  # honour phone rotation so boxes match the pixels
    image = image.convert("RGB")  # JPEG has no alpha channel, PNG transparency gets flattened

    output_buffer = io.BytesIO()
    image.save(output_buffer, format="JPEG")

    return output_buffer.getvalue()