from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.v1.routes.auth import get_current_admin, get_current_user
from app.db.models_network import Intersection
from app.db.models_user import User
from app.db.session import get_db
from app.schemas_network import TrafficDataPointRead
from app.services.ingestion_service import CameraReading, IngestionService, SensorReading

router = APIRouter()


@router.post("/sensor-data", response_model=List[TrafficDataPointRead])
def ingest_sensor_data(
    sensor_readings: List[SensorReading],
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Ingest raw sensor data and process into aggregated traffic data."""
    try:
        processed_data = IngestionService.process_sensor_data(sensor_readings, db)
        return processed_data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing sensor data: {str(e)}"
        )


@router.post("/camera-data", response_model=List[TrafficDataPointRead])
def ingest_camera_data(
    camera_readings: List[CameraReading],
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Ingest camera data and process into aggregated traffic data."""
    try:
        processed_data = IngestionService.process_camera_data(camera_readings, db)
        return processed_data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing camera data: {str(e)}"
        )


@router.post("/simulate/sensor/{intersection_id}", response_model=List[TrafficDataPointRead])
def simulate_sensor_data(
    intersection_id: UUID,
    duration_minutes: int = 60,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Generate and process mock sensor data for testing (Admin only)."""
    # Verify intersection exists
    intersection = db.query(Intersection).filter(
        Intersection.intersection_id == intersection_id
    ).first()
    if not intersection:
        raise HTTPException(status_code=404, detail="Intersection not found")
    
    if duration_minutes > 1440:  # Limit to 24 hours
        raise HTTPException(status_code=400, detail="Maximum 1440 minutes (24 hours) allowed")
    
    try:
        # Generate mock sensor data
        mock_readings = IngestionService.generate_mock_sensor_data(
            intersection_id, duration_minutes
        )
        
        # Process the mock data
        processed_data = IngestionService.process_sensor_data(mock_readings, db)
        return processed_data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error simulating sensor data: {str(e)}"
        )


@router.post("/simulate/camera/{intersection_id}", response_model=List[TrafficDataPointRead])
def simulate_camera_data(
    intersection_id: UUID,
    duration_minutes: int = 60,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Generate and process mock camera data for testing (Admin only)."""
    # Verify intersection exists
    intersection = db.query(Intersection).filter(
        Intersection.intersection_id == intersection_id
    ).first()
    if not intersection:
        raise HTTPException(status_code=404, detail="Intersection not found")
    
    if duration_minutes > 1440:  # Limit to 24 hours
        raise HTTPException(status_code=400, detail="Maximum 1440 minutes (24 hours) allowed")
    
    try:
        # Generate mock camera data
        mock_readings = IngestionService.generate_mock_camera_data(
            intersection_id, duration_minutes
        )
        
        # Process the mock data
        processed_data = IngestionService.process_camera_data(mock_readings, db)
        return processed_data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error simulating camera data: {str(e)}"
        )


@router.post("/simulate/full/{intersection_id}", response_model=dict)
def simulate_full_data_flow(
    intersection_id: UUID,
    duration_minutes: int = 120,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Simulate complete data flow with both sensor and camera data (Admin only)."""
    # Verify intersection exists
    intersection = db.query(Intersection).filter(
        Intersection.intersection_id == intersection_id
    ).first()
    if not intersection:
        raise HTTPException(status_code=404, detail="Intersection not found")
    
    if duration_minutes > 1440:  # Limit to 24 hours
        raise HTTPException(status_code=400, detail="Maximum 1440 minutes (24 hours) allowed")
    
    try:
        # Generate and process sensor data
        sensor_readings = IngestionService.generate_mock_sensor_data(
            intersection_id, duration_minutes
        )
        sensor_data = IngestionService.process_sensor_data(sensor_readings, db)
        
        # Generate and process camera data
        camera_readings = IngestionService.generate_mock_camera_data(
            intersection_id, duration_minutes
        )
        camera_data = IngestionService.process_camera_data(camera_readings, db)
        
        return {
            "intersection_id": str(intersection_id),
            "duration_minutes": duration_minutes,
            "sensor_data_points": len(sensor_data),
            "camera_data_points": len(camera_data),
            "total_data_points": len(sensor_data) + len(camera_data),
            "message": "Full data simulation completed successfully"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error in full simulation: {str(e)}"
        )
