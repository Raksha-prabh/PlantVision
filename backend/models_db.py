"""
backend/models_db.py
Database models. This matches the "User Table" data dictionary entry
already documented in the SRS (Chapter 3, Section 3.8 in the first SRS version).
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Index, Text, Float
from sqlalchemy.sql import func
from backend.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    phone_or_email = Column(String(150), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    preferred_language = Column(String(10), default="en")   # en, kn, hi
    state = Column(String(100), nullable=True)
    district = Column(String(100), nullable=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Farm(Base):
    """
    A farmer's individual farm. Every farm-history record is linked to a Farm,
    and every Farm is linked to the authenticated User who owns it.
    """

    __tablename__ = "farms"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    farm_name = Column(String(150), nullable=False)
    location = Column(String(255), nullable=True)
    crop_type = Column(String(100), nullable=True)
    farm_size = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    __table_args__ = (Index("ix_farms_user_name", "user_id", "farm_name"),)


class FarmObservation(Base):
    """
    Farmer, sensor, weather-API, or AI observations that do not fit the numeric
    environment table (for example pruning, irrigation, or a visible symptom).
    """

    __tablename__ = "farm_observations"

    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id"), index=True, nullable=False)
    observation_type = Column(String(50), nullable=False)
    observation_value = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    observed_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    source = Column(String(20), default="farmer")

    __table_args__ = (Index("ix_farm_observations_farm_time", "farm_id", "observed_at"),)


class EnvironmentHistory(Base):
    """Numeric environment readings associated with one farm and timestamp."""

    __tablename__ = "environment_history"

    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id"), index=True, nullable=False)
    temperature = Column(Float, nullable=True)
    humidity = Column(Float, nullable=True)
    rainfall = Column(Float, nullable=True)
    soil_ph = Column(Float, nullable=True)
    soil_moisture = Column(Float, nullable=True)
    recorded_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    source = Column(String(20), default="farmer")

    __table_args__ = (Index("ix_environment_history_farm_time", "farm_id", "recorded_at"),)


class ChatMessage(Base):
    """
    One turn of the multilingual chatbot conversation. Kept per user so the
    assistant can be personalised and so there is an interaction log to analyse
    for the project report.
    """

    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    role = Column(String(10), nullable=False)          # user | assistant
    content = Column(Text, nullable=False)
    language = Column(String(10), default="en")        # en, kn, hi
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class PredictionRecord(Base):
    """
    One persisted prediction belonging to a farmer: either a leaf disease scan or
    a yield estimate. The Farmer Assistant reads the most recent rows of this
    table to answer questions about the farmer's own plants, which is the
    "drawing on the farmer's own disease and yield history" behaviour required by
    the SRS. `details` holds a small JSON blob so the advice layer can format the
    record in any of the three supported languages without a schema change.
    """

    __tablename__ = "prediction_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    farm_id = Column(Integer, ForeignKey("farms.id"), index=True, nullable=True)
    kind = Column(String(20), nullable=False)
    summary = Column(String(255), nullable=False)
    details = Column(Text, nullable=True)              # JSON encoded payload
    prediction_type = Column(String(32), nullable=True)
    predicted_result = Column(String(255), nullable=True)
    confidence_score = Column(Float, nullable=True)
    model_version = Column(String(50), nullable=True)
    prediction_date = Column(DateTime(timezone=True), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("ix_prediction_records_farm_type_date", "farm_id", "prediction_type", "prediction_date"),
    )


class ActualHarvest(Base):
    """Farmer-reported harvest used for historical comparison, not model training."""

    __tablename__ = "actual_harvests"

    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id"), index=True, nullable=False)
    harvest_quantity = Column(Float, nullable=False)
    harvest_unit = Column(String(10), nullable=False)
    harvest_scope = Column(String(30), default="per_plant_week")
    harvest_date = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    farmer_notes = Column(Text, nullable=True)

    __table_args__ = (Index("ix_actual_harvests_farm_date", "farm_id", "harvest_date"),)


class LiveLeafCapture(Base):
    __tablename__ = "live_leaf_captures"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    farm_id = Column(Integer, ForeignKey("farms.id"), index=True, nullable=True)
    prediction_id = Column(Integer, ForeignKey("prediction_records.id"), index=True, nullable=True)
    image_path = Column(String(500), nullable=False)
    predicted_label = Column(String(32), nullable=False)
    confidence = Column(Float, nullable=True)
    verified_label = Column(String(32), nullable=True)
    verification_status = Column(String(20), default="pending", index=True)
    source = Column(String(20), default="upload")
    model_version = Column(String(50), nullable=True)
    captured_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index("ix_live_leaf_captures_user_status_time", "user_id", "verification_status", "captured_at"),
    )


class FarmerFeedback(Base):
    """
    Farmer-AI collaboration record. Feedback is kept separate from the model
    prediction and is only used for evaluation after explicit verification.
    """

    __tablename__ = "farmer_feedback"

    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id"), index=True, nullable=False)
    prediction_id = Column(Integer, ForeignKey("prediction_records.id"), index=True, nullable=True)
    feedback_type = Column(String(20), nullable=False)
    farmer_comment = Column(Text, nullable=True)
    corrected_result = Column(String(100), nullable=True)
    verification_status = Column(String(20), default="pending", index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    __table_args__ = (Index("ix_farmer_feedback_farm_time", "farm_id", "created_at"),)
