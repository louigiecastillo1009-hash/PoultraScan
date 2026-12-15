"""Count audit, batch sessions, idempotent session creation and soft removal of a detection.

Additive and reversible; no existing column or row is changed or removed (historical records stay intact).
  scan_photos.detection_audit        JSON text: original / recovered / verified / user-confirmed / analysed counts
  scan_sessions.batch_id             groups several scans of one scanning session (observations, not unique birds)
  scan_sessions.client_request_id    de-duplicates retried "start scan" requests (unique per farm)
  detected_chickens.user_removed     a detection the farmer removed; kept for audit, excluded from results and totals
"""
import sqlalchemy as sa
from alembic import op

revision = "f5a2b7c9d1e3"
down_revision = "d7e2a9c4b1f8"
branch_labels = None
depends_on = None


def _has_column(inspector, table, column):
    return any(c["name"] == column for c in inspector.get_columns(table))


def upgrade():
    inspector = sa.inspect(op.get_bind())
    if not _has_column(inspector, "scan_photos", "detection_audit"):
        op.add_column("scan_photos", sa.Column("detection_audit", sa.Text(), nullable=True))
    if not _has_column(inspector, "scan_sessions", "batch_id"):
        op.add_column("scan_sessions", sa.Column("batch_id", sa.String(40), nullable=True))
        op.create_index("ix_scan_sessions_batch_id", "scan_sessions", ["batch_id"])
    if not _has_column(inspector, "scan_sessions", "client_request_id"):
        op.add_column("scan_sessions", sa.Column("client_request_id", sa.String(64), nullable=True))
        op.create_index("uq_scan_sessions_farm_request", "scan_sessions", ["farm_id", "client_request_id"], unique=True)
    if not _has_column(inspector, "detected_chickens", "user_removed"):
        op.add_column("detected_chickens", sa.Column("user_removed", sa.Boolean(), nullable=False, server_default=sa.false()))


def downgrade():
    inspector = sa.inspect(op.get_bind())
    for table, column in (("detected_chickens", "user_removed"),):
        if _has_column(inspector, table, column):
            op.drop_column(table, column)
    if _has_column(inspector, "scan_sessions", "client_request_id"):
        op.drop_index("uq_scan_sessions_farm_request", table_name="scan_sessions")
        op.drop_column("scan_sessions", "client_request_id")
    if _has_column(inspector, "scan_sessions", "batch_id"):
        op.drop_index("ix_scan_sessions_batch_id", table_name="scan_sessions")
        op.drop_column("scan_sessions", "batch_id")
    if _has_column(inspector, "scan_photos", "detection_audit"):
        op.drop_column("scan_photos", "detection_audit")
