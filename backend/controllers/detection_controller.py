"""
Thin controller — validates the incoming request shape, delegates all
business logic to DetectionService, and translates exceptions into
proper HTTP responses. No Gemini logic and no direct DB writes here.
"""

import os
import uuid
from fastapi import UploadFile, HTTPException, status
from sqlalchemy.orm import Session
from PIL import UnidentifiedImageError

from services.detection_service import DetectionService
from utils.gemini_image_counter import GeminiCountingError, ImageQualityError
from utils.image_converter import ImageDimensionsError, check_decodable
from utils.user_messages import ERRORS

import logging

logger = logging.getLogger("poultry.detection")

MAX_FILE_SIZE_MB = 10

# Developer-only: keep a copy of each converted upload. OFF by default because /static is publicly served and the
# photos are users' private farm images. Enable with SCAN_DEBUG_SAVE_UPLOADS=true on a local machine only.
DEBUG_DIR = os.path.join("static", "debug_uploads")
SAVE_DEBUG_UPLOADS = os.getenv("SCAN_DEBUG_SAVE_UPLOADS", "false").strip().lower() in {"1", "true", "yes"}


class DetectionController:

    @staticmethod
    def _validate_and_convert_image(file: UploadFile, contents: bytes) -> bytes:
        """
        Validates the upload and converts it to JPEG bytes using the
        existing image_converter util. This means any Pillow-supported
        format (jpg, jpeg, png, webp, bmp, etc.) is accepted — instead
        of hard-rejecting based on file extension alone.
        """
        if not file or not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No image file was provided."
            )

        if not contents:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded image file is empty."
            )

        size_mb = len(contents) / (1024 * 1024)
        if size_mb > MAX_FILE_SIZE_MB:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ERRORS["image_too_large"].format(mb=MAX_FILE_SIZE_MB)
            )

        # Try to convert — this is the real validation. If Pillow can't
        # open it, it's not a real/supported image, regardless of extension.
        try:
            check_decodable(contents)     # admission only: the ONE lossy encode happens later, in prepare_image
            jpeg_bytes = contents
        except ImageDimensionsError:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=ERRORS["image_dimensions"])
        except UnidentifiedImageError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ERRORS["invalid_image"]
            )
        except Exception:
            logger.exception("image conversion failed")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ERRORS["invalid_image"]
            )

        if SAVE_DEBUG_UPLOADS:
            os.makedirs(DEBUG_DIR, exist_ok=True)
            with open(os.path.join(DEBUG_DIR, f"debug_{uuid.uuid4().hex}.jpg"), "wb") as f:
                f.write(jpeg_bytes)

        return jpeg_bytes

    @staticmethod
    def count_chickens(db: Session, scan_session_id: int, file: UploadFile, angle: str = "FRONT",
                       mode: str = "multiple", same_chicken: bool | None = None):
        contents = file.file.read()

        # Validate + convert to JPEG before sending to Gemini.
        jpeg_bytes = DetectionController._validate_and_convert_image(file, contents)

        try:
            result = DetectionService.detect_and_count(
                db=db,
                scan_session_id=scan_session_id,
                image_bytes=jpeg_bytes,
                angle=angle,
                mode=mode,
                same_chicken=same_chicken,
            )
            return result

        except HTTPException:
            db.rollback()
            raise

        except ImageQualityError as e:
            # User-fixable issue (blurry photo / no chicken in frame) —
            # 400 so the frontend shows it as an actionable message rather
            # than a generic "something went wrong on our end" error.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )

        except GeminiCountingError:
            logger.exception("chicken counting failed")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=ERRORS["detection_failed"]
            )

        except Exception:
            db.rollback()
            logger.exception("unexpected error during chicken detection")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=ERRORS["scan_failed"]
            )