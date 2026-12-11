"""Add per-detection validation, calibration and weight-provenance columns.

All columns are nullable, so existing scans are untouched (NULL validation
status means "not validated", i.e. a legacy record).
"""
from alembic import op
import sqlalchemy as sa

revision = "b4c8e1f6a2d9"
down_revision = "a9e2c4b7d1f3"
branch_labels = None
depends_on = None

COLUMNS = [
    ("validation_status", sa.String(32)),
    ("validation_message", sa.String(255)),
    ("weight_eligibility", sa.String(32)),
    ("scan_mode", sa.String(16)),
    ("scale_px_per_cm", sa.Float()),
    ("body_length_cm", sa.Float()),
    ("body_width_cm", sa.Float()),
    ("calibrated_weight_kg", sa.DECIMAL(6, 3)),
    ("weight_method", sa.String(32)),
    ("weight_model_version", sa.String(50)),
]


def upgrade():
    existing = {c["name"] for c in sa.inspect(op.get_bind()).get_columns("detected_chickens")}
    for name, type_ in COLUMNS:
        if name not in existing:
            op.add_column("detected_chickens", sa.Column(name, type_, nullable=True))


def downgrade():
    for name, _ in reversed(COLUMNS):
        op.drop_column("detected_chickens", name)
