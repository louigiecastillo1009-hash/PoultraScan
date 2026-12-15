from sqlalchemy.orm import Session
from fastapi import status
from fastapi.responses import JSONResponse

from services.scan_session_service import ScanSessionService
from schemas.scan_session_schema import (
    CreateScanSessionSchema,
    UpdateScanSessionStatusSchema,
    ScanSessionResponseSchema
)


class ScanSessionController:

    @staticmethod
    def create(data: CreateScanSessionSchema, db: Session, user_id: int):
        session, created = ScanSessionService.create(db, data, user_id)
        return JSONResponse(
            status_code=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
            content={
                "message": "Scan session created successfully" if created else "Scan session already exists",
                "session": ScanSessionResponseSchema.model_validate(session).model_dump(mode="json")
            }
        )

    @staticmethod
    def get_by_id(session_id: int, db: Session, user_id: int):
        session = ScanSessionService.find_by_id(db, session_id, user_id)
        return ScanSessionResponseSchema.model_validate(session)

    @staticmethod
    def get_by_farm_id(farm_id: int, db: Session, user_id: int):
        sessions = ScanSessionService.find_by_farm_id(db, farm_id, user_id)
        return [ScanSessionResponseSchema.model_validate(s) for s in sessions]

    @staticmethod
    def get_all(skip: int, limit: int, db: Session, user_id: int):
        sessions = ScanSessionService.get_all(db, user_id, skip, limit)
        return [ScanSessionResponseSchema.model_validate(s) for s in sessions]

    @staticmethod
    def update_status(session_id: int, data: UpdateScanSessionStatusSchema, db: Session, user_id: int):
        session = ScanSessionService.update_status(db, session_id, data, user_id)
        return ScanSessionResponseSchema.model_validate(session)

    @staticmethod
    def delete(session_id: int, db: Session, user_id: int):
        ScanSessionService.delete(db, session_id, user_id)
        return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=None)