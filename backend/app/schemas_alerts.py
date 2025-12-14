from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class AlertBase(BaseModel):
    alert_type: str
    severity: str
    title: str
    description: Optional[str] = None
    threshold_value: Optional[float] = None
    actual_value: Optional[float] = None


class AlertCreate(AlertBase):
    intersection_id: UUID


class AlertUpdate(BaseModel):
    status: Optional[str] = None
    acknowledged_by: Optional[UUID] = None
    resolved_by: Optional[UUID] = None


class AlertRead(AlertBase):
    alert_id: UUID
    intersection_id: UUID
    status: str
    created_at: datetime
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    acknowledged_by: Optional[UUID] = None
    resolved_by: Optional[UUID] = None

    class Config:
        from_attributes = True


class AlertSummary(BaseModel):
    total_alerts: int
    active_alerts: int
    critical_alerts: int
    high_alerts: int
    medium_alerts: int
    low_alerts: int
