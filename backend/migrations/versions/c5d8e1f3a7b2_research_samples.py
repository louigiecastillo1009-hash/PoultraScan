"""research_samples + research_sample_events: human-validated regression dataset (numbers only, no photos).

Additive and reversible; existing tables are untouched.
"""
import sqlalchemy as sa
from alembic import op

revision = "c5d8e1f3a7b2"
down_revision = "b4e7d2a9c1f6"
branch_labels = None
depends_on = None


def upgrade():
    inspector = sa.inspect(op.get_bind())
    if not inspector.has_table("research_samples"):
        op.create_table(
            "research_samples",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("detected_chicken_id", sa.Integer(), sa.ForeignKey("detected_chickens.id"), nullable=False),
            sa.Column("scan_session_id", sa.Integer()),
            sa.Column("farm_id", sa.Integer()),
            sa.Column("user_id", sa.Integer(), nullable=False),
            sa.Column("group_id", sa.String(80)),
            sa.Column("label_kg", sa.DECIMAL(6, 3)),
            sa.Column("label_source", sa.String(24)),
            sa.Column("label_verification", sa.String(24)),
            sa.Column("ai_estimate_kg", sa.DECIMAL(6, 3)),
            sa.Column("features", sa.Text()),
            sa.Column("eligibility_status", sa.String(16), nullable=False, server_default="INELIGIBLE"),
            sa.Column("eligibility_reasons", sa.String(255)),
            sa.Column("review_status", sa.String(16), nullable=False, server_default="PENDING"),
            sa.Column("reviewed_by", sa.Integer()),
            sa.Column("reviewed_at", sa.DateTime(timezone=True)),
            sa.Column("reject_reason", sa.String(120)),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
            sa.UniqueConstraint("detected_chicken_id", name="uq_research_sample_chicken"),
        )
        op.create_index("ix_research_samples_user_id", "research_samples", ["user_id"])
        op.create_index("ix_research_samples_scan_session_id", "research_samples", ["scan_session_id"])
    if not inspector.has_table("research_sample_events"):
        op.create_table(
            "research_sample_events",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("sample_id", sa.Integer(), sa.ForeignKey("research_samples.id"), nullable=False),
            sa.Column("reviewer_id", sa.Integer(), nullable=False),
            sa.Column("from_status", sa.String(16)),
            sa.Column("to_status", sa.String(16), nullable=False),
            sa.Column("reason", sa.String(120)),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        )
        op.create_index("ix_research_sample_events_sample_id", "research_sample_events", ["sample_id"])


def downgrade():
    inspector = sa.inspect(op.get_bind())
    for table in ("research_sample_events", "research_samples"):
        if inspector.has_table(table):
            op.drop_table(table)
