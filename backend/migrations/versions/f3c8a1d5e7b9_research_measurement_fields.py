"""Optional research fields on a detected chicken (camera distance, breed, age, notes).

Additive and nullable: existing rows and the existing API keep working. Reversible.
"""
import sqlalchemy as sa
from alembic import op

revision = "f3c8a1d5e7b9"
down_revision = "e1a7c4d9b6f2"
branch_labels = None
depends_on = None

_COLUMNS = [
    ("camera_distance_cm", sa.Float()),
    ("bird_tag", sa.String(64)),
    ("breed", sa.String(64)),
    ("age_days", sa.Integer()),
    ("research_notes", sa.String(500)),
]


def upgrade():
    existing = {c["name"] for c in sa.inspect(op.get_bind()).get_columns("detected_chickens")}
    for name, kind in _COLUMNS:
        if name not in existing:
            op.add_column("detected_chickens", sa.Column(name, kind, nullable=True))


def downgrade():
    existing = {c["name"] for c in sa.inspect(op.get_bind()).get_columns("detected_chickens")}
    for name, _ in _COLUMNS:
        if name in existing:
            op.drop_column("detected_chickens", name)
