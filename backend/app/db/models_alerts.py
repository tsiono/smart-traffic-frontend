from datetime import datetime
from uuid import uuid4

from sqlalchemy import Column, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class Alert(Base):
    __tablename__ = "alerts"

    alert_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    intersection_id = Column(
        UUID(as_uuid=True), 
        ForeignKey("intersections.intersection_id", ondelete="CASCADE"), 
        nullable=False
    )
    alert_type = Column(String(50), nullable=False)  # "High_Congestion", "System_Error", "Maintenance_Required"
    severity = Column(String(20), nullable=False)  # "Low", "Medium", "High", "Critical"
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    threshold_value = Column(Float, nullable=True)  # The threshold that was exceeded
    actual_value = Column(Float, nullable=True)  # The actual value that triggered the alert
    status = Column(String(20), nullable=False, default="Active")  # "Active", "Acknowledged", "Resolved"
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    acknowledged_at = Column(DateTime, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    acknowledged_by = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=True)
    resolved_by = Column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=True)

    # Relationships
    intersection = relationship("Intersection", back_populates="alerts")
    acknowledged_by_user = relationship("User", foreign_keys=[acknowledged_by])
    resolved_by_user = relationship("User", foreign_keys=[resolved_by])
