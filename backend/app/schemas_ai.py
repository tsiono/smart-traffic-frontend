from datetime import datetime
from typing import Any, Dict, Optional
from uuid import UUID

from pydantic import BaseModel


class AIModelBase(BaseModel):
    name: str
    model_type: str
    version: str
    description: Optional[str] = None
    file_path: Optional[str] = None
    config: Optional[Dict[str, Any]] = None
    performance_metrics: Optional[Dict[str, Any]] = None


class AIModelCreate(AIModelBase):
    created_by: Optional[UUID] = None


class AIModelUpdate(BaseModel):
    status: Optional[str] = None
    performance_metrics: Optional[Dict[str, Any]] = None
    last_used_at: Optional[datetime] = None


class AIModelRead(AIModelBase):
    model_id: UUID
    status: str
    created_at: datetime
    trained_at: Optional[datetime] = None
    last_used_at: Optional[datetime] = None
    created_by: Optional[UUID] = None

    class Config:
        from_attributes = True


class PredictionRequest(BaseModel):
    intersection_id: UUID
    prediction_type: str  # "traffic_flow", "congestion", "delay"
    prediction_horizon_minutes: int = 15
    input_features: Optional[Dict[str, Any]] = None


class PredictionResponse(BaseModel):
    prediction_id: UUID
    model_id: UUID
    intersection_id: UUID
    prediction_type: str
    prediction_value: Optional[float] = None
    prediction_category: Optional[str] = None
    confidence_score: Optional[float] = None
    prediction_horizon_minutes: int
    created_at: datetime


class RLStateRequest(BaseModel):
    intersection_id: UUID
    current_phase: str
    vehicle_counts: Dict[str, int]  # {"inbound": 120, "outbound": 95}
    queue_lengths: Optional[Dict[str, int]] = None
    waiting_times: Optional[Dict[str, float]] = None


class RLActionResponse(BaseModel):
    action_id: UUID
    model_id: UUID
    intersection_id: UUID
    recommended_action: str
    action_value: Optional[float] = None
    confidence_score: Optional[float] = None
    reasoning: Optional[str] = None
    created_at: datetime


class CVProcessingRequest(BaseModel):
    camera_id: UUID
    intersection_id: UUID
    image_data: Optional[str] = None  # Base64 encoded image or URL
    timestamp: Optional[datetime] = None


class CVProcessingResponse(BaseModel):
    processing_id: UUID
    camera_id: UUID
    intersection_id: UUID
    detected_vehicles: int
    vehicle_types: Dict[str, int]  # {"car": 15, "truck": 3, "motorcycle": 2}
    congestion_level: str
    confidence_scores: Dict[str, float]
    processing_time_ms: float
    timestamp: datetime
