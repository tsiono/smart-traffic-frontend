import random
from datetime import datetime, timedelta
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.api.v1.routes.auth import get_current_admin, get_current_user
from app.db.models_network import Intersection, TrafficDataAggregated
from app.db.session import get_db
from app.schemas_network import TrafficDataAggregatedCreate, TrafficDataPointRead

router = APIRouter()


@router.get("/current", response_model=List[TrafficDataPointRead])
def get_current_traffic(
    db: Session = Depends(get_db),
    _: "User" = Depends(get_current_user),  # type: ignore[name-defined]
):
    """Return the latest TrafficDataAggregated per intersection."""
    latest_points: list[TrafficDataAggregated] = []

    intersections = db.query(Intersection).all()
    for intersection in intersections:
        latest = (
            db.query(TrafficDataAggregated)
            .filter(TrafficDataAggregated.intersection_id == intersection.intersection_id)
            .order_by(desc(TrafficDataAggregated.timestamp))
            .first()
        )
        if latest:
            latest_points.append(latest)

    return latest_points


@router.post("/data", response_model=TrafficDataPointRead, status_code=status.HTTP_201_CREATED)
def create_traffic_data(
    traffic_data: TrafficDataAggregatedCreate,
    db: Session = Depends(get_db),
    _: "User" = Depends(get_current_admin),  # type: ignore[name-defined]
):
    """Insert a single test traffic data point."""
    # Verify intersection exists
    intersection = db.query(Intersection).filter(
        Intersection.intersection_id == traffic_data.intersection_id
    ).first()
    if not intersection:
        raise HTTPException(status_code=404, detail="Intersection not found")

    data_point = TrafficDataAggregated(**traffic_data.model_dump())
    db.add(data_point)
    db.commit()
    db.refresh(data_point)
    return data_point


@router.post("/data/bulk/{intersection_id}", response_model=List[TrafficDataPointRead])
def generate_bulk_test_data(
    intersection_id: UUID,
    hours: int = 24,
    interval_minutes: int = 5,
    db: Session = Depends(get_db),
    _: "User" = Depends(get_current_admin),  # type: ignore[name-defined]
):
    """Generate bulk test traffic data for an intersection over a time period."""
    # Verify intersection exists
    intersection = db.query(Intersection).filter(
        Intersection.intersection_id == intersection_id
    ).first()
    if not intersection:
        raise HTTPException(status_code=404, detail="Intersection not found")

    if hours > 168:  # Limit to 1 week
        raise HTTPException(status_code=400, detail="Maximum 168 hours (1 week) allowed")

    data_points = []
    start_time = datetime.utcnow() - timedelta(hours=hours)
    
    # Generate data points at specified intervals
    current_time = start_time
    end_time = datetime.utcnow()
    
    while current_time <= end_time:
        # Generate realistic traffic patterns (higher during rush hours)
        hour = current_time.hour
        is_rush_hour = (7 <= hour <= 9) or (17 <= hour <= 19)
        is_weekend = current_time.weekday() >= 5
        
        # Base traffic levels
        base_inbound = 50 if is_weekend else 80
        base_outbound = 45 if is_weekend else 75
        
        # Rush hour multipliers
        if is_rush_hour and not is_weekend:
            base_inbound *= random.uniform(1.5, 2.5)
            base_outbound *= random.uniform(1.5, 2.5)
        
        # Add some randomness
        vehicle_count_inbound = int(base_inbound * random.uniform(0.7, 1.3))
        vehicle_count_outbound = int(base_outbound * random.uniform(0.7, 1.3))
        
        # Speed inversely related to traffic count
        avg_speed_inbound = max(15, 50 - (vehicle_count_inbound * 0.2) + random.uniform(-5, 5))
        avg_speed_outbound = max(15, 50 - (vehicle_count_outbound * 0.2) + random.uniform(-5, 5))
        
        # Determine congestion level
        total_vehicles = vehicle_count_inbound + vehicle_count_outbound
        if total_vehicles < 80:
            congestion_level = "Low"
        elif total_vehicles < 150:
            congestion_level = "Moderate"
        elif total_vehicles < 220:
            congestion_level = "High"
        else:
            congestion_level = "Severe"
        
        # Predict future congestion (simple logic)
        predicted_congestion = congestion_level
        if is_rush_hour and congestion_level in ["Low", "Moderate"]:
            predicted_congestion = "High"
        
        # Calculate predicted delay
        predicted_delay = max(0, (total_vehicles - 100) * 0.05 + random.uniform(-1, 2))
        
        # Random signal phase
        signal_phases = ["NS_Green", "NS_Yellow", "NS_Red", "EW_Green", "EW_Yellow", "EW_Red"]
        current_signal_phase = random.choice(signal_phases)
        
        data_point = TrafficDataAggregated(
            timestamp=current_time,
            intersection_id=intersection_id,
            vehicle_count_inbound=vehicle_count_inbound,
            vehicle_count_outbound=vehicle_count_outbound,
            avg_speed_inbound=round(avg_speed_inbound, 1),
            avg_speed_outbound=round(avg_speed_outbound, 1),
            congestion_level=congestion_level,
            current_signal_phase=current_signal_phase,
            predicted_congestion_15min=predicted_congestion,
            predicted_delay_min=round(predicted_delay, 1),
            data_source="Bulk Simulation"
        )
        
        data_points.append(data_point)
        current_time += timedelta(minutes=interval_minutes)
    
    # Batch insert
    db.add_all(data_points)
    db.commit()
    
    return data_points
