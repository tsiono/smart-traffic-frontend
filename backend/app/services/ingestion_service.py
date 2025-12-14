import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, ValidationError
from sqlalchemy.orm import Session

from app.db.models_network import Intersection, TrafficDataAggregated
from app.schemas_network import TrafficDataAggregatedCreate
from app.services.alert_service import AlertService


class SensorReading(BaseModel):
    """Mock sensor data structure."""
    sensor_id: UUID
    intersection_id: UUID
    timestamp: datetime
    vehicle_count: int
    avg_speed: float
    direction: str  # "inbound" or "outbound"


class CameraReading(BaseModel):
    """Mock camera data structure."""
    camera_id: UUID
    intersection_id: UUID
    timestamp: datetime
    detected_vehicles: int
    congestion_level: str
    signal_phase: str


class IngestionService:
    """Service for ingesting and processing traffic data from sensors and cameras."""

    @classmethod
    def process_sensor_data(
        cls, sensor_readings: List[SensorReading], db: Session
    ) -> List[TrafficDataAggregated]:
        """Process raw sensor data and create aggregated traffic data."""
        processed_data = []
        
        # Group readings by intersection and timestamp (within 1-minute window)
        grouped_readings = cls._group_readings_by_intersection_time(sensor_readings)
        
        for (intersection_id, time_window), readings in grouped_readings.items():
            try:
                # Validate intersection exists
                intersection = db.query(Intersection).filter(
                    Intersection.intersection_id == intersection_id
                ).first()
                
                if not intersection:
                    continue
                
                # Aggregate sensor data
                aggregated_data = cls._aggregate_sensor_readings(readings, intersection_id, time_window)
                
                # Validate and create traffic data record
                traffic_data = TrafficDataAggregated(**aggregated_data)
                db.add(traffic_data)
                
                # Generate alerts based on the data
                AlertService.generate_alerts_for_traffic_data(traffic_data, db)
                
                processed_data.append(traffic_data)
                
            except ValidationError as e:
                print(f"Validation error processing sensor data: {e}")
                continue
            except Exception as e:
                print(f"Error processing sensor data: {e}")
                continue
        
        if processed_data:
            db.commit()
            for data in processed_data:
                db.refresh(data)
        
        return processed_data

    @classmethod
    def process_camera_data(
        cls, camera_readings: List[CameraReading], db: Session
    ) -> List[TrafficDataAggregated]:
        """Process camera data and update/create aggregated traffic data."""
        processed_data = []
        
        for reading in camera_readings:
            try:
                # Validate intersection exists
                intersection = db.query(Intersection).filter(
                    Intersection.intersection_id == reading.intersection_id
                ).first()
                
                if not intersection:
                    continue
                
                # Check if we have recent traffic data to update
                recent_data = db.query(TrafficDataAggregated).filter(
                    TrafficDataAggregated.intersection_id == reading.intersection_id,
                    TrafficDataAggregated.timestamp >= reading.timestamp - timedelta(minutes=2),
                    TrafficDataAggregated.timestamp <= reading.timestamp + timedelta(minutes=2)
                ).first()
                
                if recent_data:
                    # Update existing record with camera data
                    recent_data.congestion_level = reading.congestion_level
                    recent_data.current_signal_phase = reading.signal_phase
                    # Update vehicle counts if camera provides better data
                    if recent_data.vehicle_count_inbound is None:
                        recent_data.vehicle_count_inbound = reading.detected_vehicles // 2
                    if recent_data.vehicle_count_outbound is None:
                        recent_data.vehicle_count_outbound = reading.detected_vehicles // 2
                    
                    processed_data.append(recent_data)
                else:
                    # Create new record from camera data
                    traffic_data = TrafficDataAggregated(
                        timestamp=reading.timestamp,
                        intersection_id=reading.intersection_id,
                        vehicle_count_inbound=reading.detected_vehicles // 2,
                        vehicle_count_outbound=reading.detected_vehicles // 2,
                        congestion_level=reading.congestion_level,
                        current_signal_phase=reading.signal_phase,
                        data_source="Camera"
                    )
                    db.add(traffic_data)
                    processed_data.append(traffic_data)
                
                # Generate alerts for the latest data
                if processed_data:
                    AlertService.generate_alerts_for_traffic_data(processed_data[-1], db)
                    
            except Exception as e:
                print(f"Error processing camera data: {e}")
                continue
        
        if processed_data:
            db.commit()
            for data in processed_data:
                db.refresh(data)
        
        return processed_data

    @classmethod
    def generate_mock_sensor_data(
        cls, intersection_id: UUID, duration_minutes: int = 60
    ) -> List[SensorReading]:
        """Generate mock sensor data for testing."""
        readings = []
        start_time = datetime.utcnow() - timedelta(minutes=duration_minutes)
        
        # Generate readings every 30 seconds
        current_time = start_time
        end_time = datetime.utcnow()
        
        while current_time <= end_time:
            # Generate inbound sensor reading
            inbound_reading = SensorReading(
                sensor_id=UUID("12345678-1234-5678-9012-123456789001"),
                intersection_id=intersection_id,
                timestamp=current_time,
                vehicle_count=random.randint(5, 25),
                avg_speed=random.uniform(20.0, 60.0),
                direction="inbound"
            )
            readings.append(inbound_reading)
            
            # Generate outbound sensor reading
            outbound_reading = SensorReading(
                sensor_id=UUID("12345678-1234-5678-9012-123456789002"),
                intersection_id=intersection_id,
                timestamp=current_time,
                vehicle_count=random.randint(5, 20),
                avg_speed=random.uniform(25.0, 55.0),
                direction="outbound"
            )
            readings.append(outbound_reading)
            
            current_time += timedelta(seconds=30)
        
        return readings

    @classmethod
    def generate_mock_camera_data(
        cls, intersection_id: UUID, duration_minutes: int = 60
    ) -> List[CameraReading]:
        """Generate mock camera data for testing."""
        readings = []
        start_time = datetime.utcnow() - timedelta(minutes=duration_minutes)
        
        # Generate readings every 2 minutes
        current_time = start_time
        end_time = datetime.utcnow()
        
        signal_phases = ["NS_Green", "NS_Yellow", "NS_Red", "EW_Green", "EW_Yellow", "EW_Red"]
        congestion_levels = ["Low", "Moderate", "High", "Severe"]
        
        while current_time <= end_time:
            reading = CameraReading(
                camera_id=UUID("87654321-4321-8765-2109-876543210001"),
                intersection_id=intersection_id,
                timestamp=current_time,
                detected_vehicles=random.randint(10, 50),
                congestion_level=random.choice(congestion_levels),
                signal_phase=random.choice(signal_phases)
            )
            readings.append(reading)
            
            current_time += timedelta(minutes=2)
        
        return readings

    @classmethod
    def _group_readings_by_intersection_time(
        cls, readings: List[SensorReading]
    ) -> Dict[tuple, List[SensorReading]]:
        """Group sensor readings by intersection and time window."""
        grouped = {}
        
        for reading in readings:
            # Round timestamp to nearest minute for grouping
            time_window = reading.timestamp.replace(second=0, microsecond=0)
            key = (reading.intersection_id, time_window)
            
            if key not in grouped:
                grouped[key] = []
            grouped[key].append(reading)
        
        return grouped

    @classmethod
    def _aggregate_sensor_readings(
        cls, readings: List[SensorReading], intersection_id: UUID, timestamp: datetime
    ) -> dict:
        """Aggregate multiple sensor readings into traffic data."""
        inbound_readings = [r for r in readings if r.direction == "inbound"]
        outbound_readings = [r for r in readings if r.direction == "outbound"]
        
        # Calculate aggregated values
        vehicle_count_inbound = sum(r.vehicle_count for r in inbound_readings) if inbound_readings else None
        vehicle_count_outbound = sum(r.vehicle_count for r in outbound_readings) if outbound_readings else None
        
        avg_speed_inbound = (
            sum(r.avg_speed for r in inbound_readings) / len(inbound_readings)
            if inbound_readings else None
        )
        avg_speed_outbound = (
            sum(r.avg_speed for r in outbound_readings) / len(outbound_readings)
            if outbound_readings else None
        )
        
        # Determine congestion level based on total vehicles
        total_vehicles = (vehicle_count_inbound or 0) + (vehicle_count_outbound or 0)
        if total_vehicles < 80:
            congestion_level = "Low"
        elif total_vehicles < 150:
            congestion_level = "Moderate"
        elif total_vehicles < 220:
            congestion_level = "High"
        else:
            congestion_level = "Severe"
        
        # Simple delay prediction
        predicted_delay = max(0, (total_vehicles - 100) * 0.05)
        
        return {
            "timestamp": timestamp,
            "intersection_id": intersection_id,
            "vehicle_count_inbound": vehicle_count_inbound,
            "vehicle_count_outbound": vehicle_count_outbound,
            "avg_speed_inbound": round(avg_speed_inbound, 1) if avg_speed_inbound else None,
            "avg_speed_outbound": round(avg_speed_outbound, 1) if avg_speed_outbound else None,
            "congestion_level": congestion_level,
            "predicted_delay_min": round(predicted_delay, 1),
            "data_source": "Sensor Aggregation"
        }
