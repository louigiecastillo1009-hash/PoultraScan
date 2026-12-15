from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.database import get_db
from controllers.notification_controller import NotificationController
from schemas.notification_schema import CreateNotificationSchema, UpdateNotificationSchema
from middleware.auth_middleware import get_current_user_id
from models.notification import Notification

router = APIRouter(
    prefix="/api/notifications",
    tags=["Notifications"]
)


def _own_notification(db: Session, notification_id: int, user_id: int) -> None:
    """404 for another user's notification, exactly like a missing one."""
    owned = db.query(Notification.id).filter(Notification.id == notification_id, Notification.user_id == user_id).first()
    if owned is None:
        raise HTTPException(404, "Notification not found")


@router.post("/")
def create_notification(
    data: CreateNotificationSchema,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    if data.user_id != current_user_id:
        raise HTTPException(403, "You can only create notifications for yourself")
    return NotificationController.create(data, db)


@router.get("/{notification_id}")
def get_notification_by_id(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    _own_notification(db, notification_id, current_user_id)
    return NotificationController.get_by_id(notification_id, db)


@router.get("/user/{user_id}")
def get_notifications_by_user(
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    if user_id != current_user_id:
        raise HTTPException(403, "You can only view your own notifications")
    return NotificationController.get_by_user_id(user_id, skip, limit, db)


@router.get("/")
def get_all_notifications(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    return NotificationController.get_by_user_id(current_user_id, skip, limit, db)   # never other users' notifications


@router.put("/{notification_id}/read")
def mark_notification_as_read(
    notification_id: int,
    data: UpdateNotificationSchema,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    _own_notification(db, notification_id, current_user_id)
    return NotificationController.mark_as_read(notification_id, data, db)


@router.delete("/{notification_id}")
def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id)
):
    _own_notification(db, notification_id, current_user_id)
    return NotificationController.delete(notification_id, db)