from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, DECIMAL, ForeignKey
from sqlalchemy.sql import func
from database.base import Base


class AIPrediction(Base):
    __tablename__ = "ai_predictions"

    id = Column(Integer, primary_key=True, index=True)

    detected_chicken_id = Column(
        Integer,
        ForeignKey("detected_chickens.id"),
        nullable=False
    )

    disease = Column(String(100), nullable=False)

    disease_confidence = Column(DECIMAL(5,2))

    estimated_weight = Column(DECIMAL(5,2))

    estimated_oil_ml = Column(DECIMAL(6,2))

    market_ready = Column(Boolean)

    care_tips = Column(Text)  # Gemini-generated advice text

    breed = Column(String(100))  # NEW — OpenAI-guessed chicken breed

    recommendation = Column(Text)  # NEW — OpenAI treatment/next-step recommendation

    prevention_tips = Column(Text)  # NEW — OpenAI prevention advice

    severity = Column(String(20))  # NEW — OpenAI severity rating: LOW / MEDIUM / HIGH

    # How confident the vision AI is in its own weight ESTIMATE (0-100).
    # Weight is estimated from a photo — never a measured value — so the
    # confidence is shown next to the weight on result cards. Nullable:
    # older rows simply have no weight confidence.
    weight_confidence = Column(DECIMAL(5,2))

    # Rule-based health screening (see services/health_engine.py). The raw JSON
    # keeps observations, matched references and missing information for history.
    screening_status = Column(String(40))
    health_screening = Column(Text)
    knowledge_version = Column(String(40))
    # Regression oil prediction (grams); legacy assumption keeps using estimated_oil_ml.
    estimated_oil_g = Column(DECIMAL(8, 1))
    oil_method = Column(String(24))
    # Experimental research-regression fat estimate (g) + JSON provenance (model versions, density, weight source,
    # status). Older rows are NULL and keep their original oil provenance.
    estimated_fat_g = Column(DECIMAL(8, 1))
    fat_oil_estimate = Column(Text)

    model_name = Column(String(100))

    model_version = Column(String(50))

    processing_time_ms = Column(Integer)

    created_at = Column(DateTime(timezone=True), server_default=func.now())