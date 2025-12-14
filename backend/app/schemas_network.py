from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class TrafficLightControllerBase(BaseModel):
    model: Optional[str] = None
    firmware_version: Optional[str] = None
    communication_protocol: Optional[str] = None


class TrafficLightControllerCreate(TrafficLightControllerBase):
    pass


class TrafficLightControllerRead(TrafficLightControllerBase):
    controller_id: UUID

    class Config:
        from_attributes = True


class IntersectionBase(BaseModel):
    name: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class IntersectionCreate(IntersectionBase):
    traffic_light_controller_id: Optional[UUID] = None


class IntersectionRead(IntersectionBase):
    intersection_id: UUID
    status: str

    class Config:
        from_attributes = True


class CameraBase(BaseModel):
    intersection_id: UUID
    location_description: Optional[str] = None
    ip_address: Optional[str] = None
    resolution: Optional[str] = None


class CameraCreate(CameraBase):
    pass


class CameraRead(CameraBase):
    camera_id: UUID
    status: str
    stream_url: Optional[str] = None

    class Config:
        from_attributes = True


class SensorBase(BaseModel):
    intersection_id: UUID
    type: str


class SensorCreate(SensorBase):
    installation_date: Optional[datetime] = None


class SensorRead(SensorBase):
    sensor_id: UUID
    status: str
    installation_date: Optional[datetime] = None
    last_calibration: Optional[datetime] = None

    class Config:
        from_attributes = True


class TrafficDataAggregatedCreate(BaseModel):
    intersection_id: UUID
    vehicle_count_inbound: Optional[int] = None
    vehicle_count_outbound: Optional[int] = None
    avg_speed_inbound: Optional[float] = None
    avg_speed_outbound: Optional[float] = None
    congestion_level: Optional[str] = None
    current_signal_phase: Optional[str] = None
    predicted_congestion_15min: Optional[str] = None
    predicted_delay_min: Optional[float] = None
    data_source: Optional[str] = "Simulation"


class TrafficDataPointRead(BaseModel):
    data_point_id: UUID
    timestamp: datetime
    intersection_id: UUID
    vehicle_count_inbound: Optional[int] = None
    vehicle_count_outbound: Optional[int] = None
    avg_speed_inbound: Optional[float] = None
    avg_speed_outbound: Optional[float] = None
    congestion_level: Optional[str] = None
    predicted_congestion_15min: Optional[str] = None
    predicted_delay_min: Optional[float] = None

    class Config:
        from_attributes = True
