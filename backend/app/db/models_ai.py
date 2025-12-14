from datetime import datetime
from uuid import uuid4

from sqlalchemy import Column, DateTime, Float, Integer, String, Text, JSON
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class AIModel(Base):
    __tablename__ = "ai_models"

    model_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(100), nullable=False)
    model_type = Column(String(50), nullable=False)  # "prediction", "cv", "rl"
    version = Column(String(20), nullable=False)
    description = Column(Text, nullable=True)
    file_path = Column(String(500), nullable=True)  # Path to model file
    config = Column(JSON, nullable=True)  # Model configuration
    performance_metrics = Column(JSON, nullable=True)  # Accuracy, loss, etc.
    status = Column(String(20), nullable=False, default="Training")  # "Training", "Active", "Deprecated"
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    trained_at = Column(DateTime, nullable=True)
    last_used_at = Column(DateTime, nullable=True)
    created_by = Column(UUID(as_uuid=True), nullable=True)


class ModelPrediction(Base):
    __tablename__ = "model_predictions"

    prediction_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    model_id = Column(UUID(as_uuid=True), nullable=False)
    intersection_id = Column(UUID(as_uuid=True), nullable=False)
    prediction_type = Column(String(50), nullable=False)  # "traffic_flow", "congestion", "delay"
    input_data = Column(JSON, nullable=False)  # Input features used
    prediction_value = Column(Float, nullable=True)  # Numeric prediction
    prediction_category = Column(String(50), nullable=True)  # Categorical prediction
    confidence_score = Column(Float, nullable=True)  # Model confidence (0-1)
    prediction_horizon_minutes = Column(Integer, nullable=False)  # How far ahead
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    actual_value = Column(Float, nullable=True)  # For evaluation later
    accuracy_score = Column(Float, nullable=True)  # Calculated accuracy


class RLAction(Base):
    __tablename__ = "rl_actions"

    action_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    model_id = Column(UUID(as_uuid=True), nullable=False)
    intersection_id = Column(UUID(as_uuid=True), nullable=False)
    state_data = Column(JSON, nullable=False)  # Current traffic state
    recommended_action = Column(String(100), nullable=False)  # Signal phase recommendation
    action_value = Column(Float, nullable=True)  # Q-value or action score
    confidence_score = Column(Float, nullable=True)
    applied = Column(String(20), nullable=False, default="Recommended")  # "Recommended", "Applied", "Rejected"
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    applied_at = Column(DateTime, nullable=True)
    reward = Column(Float, nullable=True)  # Reward received for this action
    next_state_data = Column(JSON, nullable=True)  # State after action
