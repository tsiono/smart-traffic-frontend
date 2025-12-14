from typing import Dict
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.v1.routes.auth import get_current_admin, get_current_user
from app.db.models_user import User
from app.db.session import get_db
from app.schemas_ai import CVProcessingRequest, CVProcessingResponse
from app.services.cv_service import CVService

router = APIRouter()


@router.post("/process", response_model=CVProcessingResponse)
def process_camera_image(
    request: CVProcessingRequest,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Process a camera image to detect vehicles and assess traffic conditions."""
    try:
        result = CVService.process_camera_feed(request, db)
        if not result:
            raise HTTPException(status_code=500, detail="Failed to process camera image")
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"CV processing error: {str(e)}")


@router.get("/intersection/{intersection_id}/cameras")
def process_intersection_cameras(
    intersection_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Process all camera feeds for an intersection."""
    try:
        results = CVService.batch_process_intersection_cameras(intersection_id, db)
        return {
            "intersection_id": str(intersection_id),
            "cameras_processed": len(results),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch processing error: {str(e)}")


@router.get("/intersection/{intersection_id}/aggregated")
def get_aggregated_cv_data(
    intersection_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get aggregated computer vision data for all cameras at an intersection."""
    try:
        aggregated_data = CVService.get_aggregated_intersection_data(intersection_id, db)
        return aggregated_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Aggregation error: {str(e)}")


@router.post("/intersection/{intersection_id}/simulate")
def simulate_cv_processing(
    intersection_id: UUID,
    duration_minutes: int = Query(30, ge=1, le=1440, description="Simulation duration in minutes"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Simulate real-time CV processing for testing purposes (Admin only)."""
    try:
        simulation_results = CVService.simulate_real_time_processing(
            intersection_id, duration_minutes, db
        )
        return simulation_results
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation error: {str(e)}")


@router.get("/intersection/{intersection_id}/live-feed")
def get_live_cv_feed(
    intersection_id: UUID,
    refresh_interval_seconds: int = Query(5, ge=1, le=60, description="Data refresh interval"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get live computer vision feed data for an intersection (mock real-time data)."""
    try:
        # This would typically connect to actual camera streams
        # For now, we'll simulate real-time processing
        live_data = CVService.get_aggregated_intersection_data(intersection_id, db)
        
        return {
            "intersection_id": str(intersection_id),
            "refresh_interval_seconds": refresh_interval_seconds,
            "live_data": live_data,
            "status": "active",
            "message": "Live CV feed data (simulated)"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Live feed error: {str(e)}")


@router.get("/health")
def cv_system_health(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get computer vision system health status."""
    try:
        from app.db.models_network import Camera
        from app.services.model_service import ModelService
        
        # Check active cameras
        active_cameras = db.query(Camera).filter(Camera.status == "Active").count()
        total_cameras = db.query(Camera).count()
        
        # Check CV model availability
        cv_model = ModelService.get_active_model("cv", db)
        model_status = "Available" if cv_model else "Not Available"
        
        return {
            "system_status": "Operational" if cv_model and active_cameras > 0 else "Limited",
            "active_cameras": active_cameras,
            "total_cameras": total_cameras,
            "cv_model_status": model_status,
            "cv_model_id": str(cv_model.model_id) if cv_model else None,
            "capabilities": {
                "vehicle_detection": True,
                "vehicle_classification": True,
                "congestion_assessment": True,
                "real_time_processing": True
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check error: {str(e)}")


@router.post("/batch-process")
def batch_process_multiple_intersections(
    intersection_ids: list[UUID],
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Process camera feeds for multiple intersections (Admin only)."""
    if len(intersection_ids) > 10:
        raise HTTPException(status_code=400, detail="Maximum 10 intersections allowed per batch")
    
    results = {}
    errors = {}
    
    for intersection_id in intersection_ids:
        try:
            result = CVService.get_aggregated_intersection_data(intersection_id, db)
            results[str(intersection_id)] = result
        except Exception as e:
            errors[str(intersection_id)] = str(e)
    
    return {
        "processed_intersections": len(results),
        "failed_intersections": len(errors),
        "results": results,
        "errors": errors if errors else None
    }
