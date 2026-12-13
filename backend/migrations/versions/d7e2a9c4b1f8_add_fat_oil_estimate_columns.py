"""ai_predictions: estimated collected fat (g) + a JSON provenance record of the fat/oil estimate.

Additive, nullable and reversible; no existing row or column is changed, so older scans keep their original
(possibly assumption-based) oil values and provenance. fat_oil_estimate stores model versions, density, weight source
and status so history reopens exactly as it was produced.
"""
import sqlalchemy as sa
from alembic import op

revision = "d7e2a9c4b1f8"
down_revision = "c5d8e1f3a7b2"
branch_labels = None
depends_on = None

COLUMNS = [("estimated_fat_g", sa.DECIMAL(8, 1)), ("fat_oil_estimate", sa.Text())]


def upgrade():
    inspector = sa.inspect(op.get_bind())
    existing = {c["name"] for c in inspector.get_columns("ai_predictions")}
    for name, type_ in COLUMNS:
        if name not in existing:
            op.add_column("ai_predictions", sa.Column(name, type_, nullable=True))


def downgrade():
    inspector = sa.inspect(op.get_bind())
    existing = {c["name"] for c in inspector.get_columns("ai_predictions")}
    for name, _ in reversed(COLUMNS):
        if name in existing:
            op.drop_column("ai_predictions", name)
