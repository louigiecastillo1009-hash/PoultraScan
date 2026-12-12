from sqlalchemy import Column, DateTime, DECIMAL, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.sql import func

from database.base import Base


class ResearchSample(Base):
    """A chicken offered for future regression training. The database is the permanent source of truth.

    Two INDEPENDENT states: ``eligibility_status`` (decided by the system from objective evidence) and ``review_status``
    (decided by the owner). A sample trains only when review is ACCEPTED *and* eligibility is ELIGIBLE.
    Holds numbers only: no photograph is copied. ``label_kg`` comes from a scale reading or a typed weight, never from
    an AI estimate; the AI estimate is kept separately in ``ai_estimate_kg`` purely for accuracy comparison.
    The unique constraint on ``detected_chicken_id`` makes collection idempotent.
    """
    __tablename__ = "research_samples"
    __table_args__ = (UniqueConstraint("detected_chicken_id", name="uq_research_sample_chicken"),)

    id = Column(Integer, primary_key=True, index=True)
    detected_chicken_id = Column(Integer, ForeignKey("detected_chickens.id"), nullable=False)
    scan_session_id = Column(Integer, index=True)
    farm_id = Column(Integer)
    user_id = Column(Integer, index=True, nullable=False)
    group_id = Column(String(80))                                        # same animal => same group (validation never splits it)
    label_kg = Column(DECIMAL(6, 3))                                     # NULL when ineligible
    label_source = Column(String(24))                                    # scale | user
    label_verification = Column(String(24))                             # price_and_dual | dual | price | single_read | user
    ai_estimate_kg = Column(DECIMAL(6, 3))                               # comparison only; never a label
    features = Column(Text)                                              # JSON, chicken-only features
    eligibility_status = Column(String(16), nullable=False, default="INELIGIBLE")   # ELIGIBLE | INELIGIBLE
    eligibility_reasons = Column(String(255))
    review_status = Column(String(16), nullable=False, default="PENDING")           # PENDING | ACCEPTED | REJECTED
    reviewed_by = Column(Integer)
    reviewed_at = Column(DateTime(timezone=True))
    reject_reason = Column(String(120))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class ResearchSampleEvent(Base):
    """Append-only review history (who changed what, when). Never edited or deleted."""
    __tablename__ = "research_sample_events"

    id = Column(Integer, primary_key=True)
    sample_id = Column(Integer, ForeignKey("research_samples.id"), nullable=False, index=True)
    reviewer_id = Column(Integer, nullable=False)
    from_status = Column(String(16))
    to_status = Column(String(16), nullable=False)
    reason = Column(String(120))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
