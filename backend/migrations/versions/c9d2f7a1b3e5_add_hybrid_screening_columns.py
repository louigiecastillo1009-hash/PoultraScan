"""Add health-screening, oil-method and oil-measurement columns (all nullable).

Existing scan history is untouched: old rows simply have NULL screening data.
"""
from alembic import op
import sqlalchemy as sa

revision = "c9d2f7a1b3e5"
down_revision = "b4c8e1f6a2d9"
branch_labels = None
depends_on = None

AI_COLUMNS = [
    ("screening_status", sa.String(40)),
    ("health_screening", sa.Text()),
    ("knowledge_version", sa.String(40)),
    ("estimated_oil_g", sa.DECIMAL(8, 1)),
    ("oil_method", sa.String(24)),
]
CHICKEN_COLUMNS = [
    ("measured_fat_weight_g", sa.DECIMAL(10, 3)),
    ("measured_oil_weight_g", sa.DECIMAL(10, 3)),
]


def _add(table, columns):
    existing = {c["name"] for c in sa.inspect(op.get_bind()).get_columns(table)}
    for name, type_ in columns:
        if name not in existing:
            op.add_column(table, sa.Column(name, type_, nullable=True))


def upgrade():
    _add("ai_predictions", AI_COLUMNS)
    _add("detected_chickens", CHICKEN_COLUMNS)


def downgrade():
    for name, _ in reversed(CHICKEN_COLUMNS):
        op.drop_column("detected_chickens", name)
    for name, _ in reversed(AI_COLUMNS):
        op.drop_column("ai_predictions", name)
