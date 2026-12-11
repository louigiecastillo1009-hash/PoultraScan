"""Instance-mask features of a detected chicken (JSON text) and the capture view of its photo.

Additive and nullable: existing rows and the existing API keep working. Reversible.
"""
import sqlalchemy as sa
from alembic import op

revision = "b4e7d2a9c1f6"
down_revision = "f3c8a1d5e7b9"
branch_labels = None
depends_on = None


def upgrade():
    existing = {c["name"] for c in sa.inspect(op.get_bind()).get_columns("detected_chickens")}
    if "mask_features" not in existing:
        op.add_column("detected_chickens", sa.Column("mask_features", sa.Text(), nullable=True))


def downgrade():
    existing = {c["name"] for c in sa.inspect(op.get_bind()).get_columns("detected_chickens")}
    if "mask_features" in existing:
        op.drop_column("detected_chickens", "mask_features")
