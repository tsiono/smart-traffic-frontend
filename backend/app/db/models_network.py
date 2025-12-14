from datetime import datetime
from uuid import uuid4

from sqlalchemy import Column, DateTime, Enum, Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class TrafficLightController(Base):
    __tablename__ = "traffic_light_controllers"

    controller_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    model = Column(String(50), nullable=True)
    firmware_version = Column(String(20), nullable=True)
    last_maintenance_date = Column(DateTime, nullable=True)
    installation_date = Column(DateTime, nullable=True)
    communication_protocol = Column(String(50), nullable=True)

    intersections = relationship("Intersection", back_populates="controller")


class Intersection(Base):
    __tablename__ = "intersections"

    intersection_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String(100), nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    traffic_light_controller_id = Column(
        UUID(as_uuid=True), ForeignKey("traffic_light_controllers.controller_id"), nullable=True
    )
    status = Column(
        Enum("Online", "Offline", "Error", name="intersection_status"), nullable=False, default="Online"
    )

    controller = relationship("TrafficLightController", back_populates="intersections")
    cameras = relationship("Camera", back_populates="intersection")
    sensors = relationship("Sensor", back_populates="intersection")
    traffic_data_points = relationship("TrafficDataAggregated", back_populates="intersection")
    alerts = relationship("Alert", back_populates="intersection")


class Camera(Base):
    __tablename__ = "cameras"

    camera_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    intersection_id = Column(UUID(as_uuid=True), ForeignKey("intersections.intersection_id"), nullable=False)
    location_description = Column(String(255), nullable=True)
    ip_address = Column(String(64), nullable=True)
    resolution = Column(String(20), nullable=True)
    status = Column(
        Enum("Active", "Inactive", "Faulty", name="camera_status"), nullable=False, default="Active"
    )
    stream_url = Column(String(255), nullable=True)

    intersection = relationship("Intersection", back_populates="cameras")


class Sensor(Base):
    __tablename__ = "sensors"

    sensor_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    intersection_id = Column(UUID(as_uuid=True), ForeignKey("intersections.intersection_id"), nullable=False)
    type = Column(
        Enum("Loop Detector", "Radar", "Lidar", "Acoustic", name="sensor_type"), nullable=False
    )
    status = Column(
        Enum("Active", "Inactive", "Faulty", name="sensor_status"), nullable=False, default="Active"
    )
    installation_date = Column(DateTime, nullable=True)
    last_calibration = Column(DateTime, nullable=True)

    intersection = relationship("Intersection", back_populates="sensors")


class TrafficDataAggregated(Base):
    __tablename__ = "traffic_data_aggregated"

    data_point_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    intersection_id = Column(UUID(as_uuid=True), ForeignKey("intersections.intersection_id"), nullable=False)
    vehicle_count_inbound = Column(Integer, nullable=True)
    vehicle_count_outbound = Column(Integer, nullable=True)
    avg_speed_inbound = Column(Float, nullable=True)
    avg_speed_outbound = Column(Float, nullable=True)
    congestion_level = Column(
        Enum("Low", "Moderate", "High", "Severe", name="congestion_level"), nullable=True
    )
    current_signal_phase = Column(String(50), nullable=True)
    predicted_congestion_15min = Column(
        Enum("Low", "Moderate", "High", "Severe", name="predicted_congestion_level"), nullable=True
    )
    predicted_delay_min = Column(Float, nullable=True)
    data_source = Column(String(50), nullable=True)

    intersection = relationship("Intersection", back_populates="traffic_data_points")
