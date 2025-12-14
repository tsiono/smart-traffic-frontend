from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.v1.routes.auth import get_current_admin, get_current_user
from app.db.models_ai import ModelPrediction
from app.db.models_user import User
from app.db.session import get_db
from app.schemas_ai import PredictionRequest, PredictionResponse
from app.services.prediction_service import PredictionService

router = APIRouter()


@router.post("/", response_model=PredictionResponse)
def make_prediction(
    request: PredictionRequest,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Make a traffic prediction for an intersection."""
    try:
        prediction = PredictionService.make_prediction(request, db)
        if not prediction:
            raise HTTPException(status_code=500, detail="Failed to generate prediction")
        return prediction
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@router.get("/intersection/{intersection_id}", response_model=List[PredictionResponse])
def get_intersection_predictions(
    intersection_id: UUID,
    limit: int = Query(50, ge=1, le=500),
    prediction_type: Optional[str] = Query(None, description="Filter by prediction type"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get recent predictions for a specific intersection."""
    query = db.query(ModelPrediction).filter(
        ModelPrediction.intersection_id == intersection_id
    )
    
    if prediction_type:
        query = query.filter(ModelPrediction.prediction_type == prediction_type)
    
    predictions = (
        query.order_by(ModelPrediction.created_at.desc())
        .limit(limit)
        .all()
    )
    
    return [
        PredictionResponse(
            prediction_id=pred.prediction_id,
            model_id=pred.model_id,
            intersection_id=pred.intersection_id,
            prediction_type=pred.prediction_type,
            prediction_value=pred.prediction_value,
            prediction_category=pred.prediction_category,
            confidence_score=pred.confidence_score,
            prediction_horizon_minutes=pred.prediction_horizon_minutes,
            created_at=pred.created_at
        )
        for pred in predictions
    ]


@router.get("/{prediction_id}", response_model=PredictionResponse)
def get_prediction(
    prediction_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get a specific prediction by ID."""
    prediction = db.query(ModelPrediction).filter(
        ModelPrediction.prediction_id == prediction_id
    ).first()
    
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")
    
    return PredictionResponse(
        prediction_id=prediction.prediction_id,
        model_id=prediction.model_id,
        intersection_id=prediction.intersection_id,
        prediction_type=prediction.prediction_type,
        prediction_value=prediction.prediction_value,
        prediction_category=prediction.prediction_category,
        confidence_score=prediction.confidence_score,
        prediction_horizon_minutes=prediction.prediction_horizon_minutes,
        created_at=prediction.created_at
    )


@router.post("/batch", response_model=List[PredictionResponse])
def batch_predict_all_intersections(
    prediction_type: str = Query(..., description="Type of prediction to make"),
    horizon_minutes: int = Query(15, ge=5, le=120, description="Prediction horizon in minutes"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Make predictions for all active intersections (Admin only)."""
    try:
        predictions = PredictionService.batch_predict_all_intersections(
            prediction_type, horizon_minutes, db
        )
        return predictions
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch prediction error: {str(e)}")


@router.get("/", response_model=List[PredictionResponse])
def list_predictions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    prediction_type: Optional[str] = Query(None, description="Filter by prediction type"),
    model_id: Optional[UUID] = Query(None, description="Filter by model ID"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """List predictions with optional filtering."""
    query = db.query(ModelPrediction)
    
    if prediction_type:
        query = query.filter(ModelPrediction.prediction_type == prediction_type)
    if model_id:
        query = query.filter(ModelPrediction.model_id == model_id)
    
    predictions = (
        query.order_by(ModelPrediction.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    
    return [
        PredictionResponse(
            prediction_id=pred.prediction_id,
            model_id=pred.model_id,
            intersection_id=pred.intersection_id,
            prediction_type=pred.prediction_type,
            prediction_value=pred.prediction_value,
            prediction_category=pred.prediction_category,
            confidence_score=pred.confidence_score,
            prediction_horizon_minutes=pred.prediction_horizon_minutes,
            created_at=pred.created_at
        )
        for pred in predictions
    ]


@router.patch("/{prediction_id}/actual-value")
def update_prediction_actual_value(
    prediction_id: UUID,
    actual_value: float,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Update the actual value for a prediction (for accuracy evaluation)."""
    prediction = db.query(ModelPrediction).filter(
        ModelPrediction.prediction_id == prediction_id
    ).first()
    
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")
    
    prediction.actual_value = actual_value
    
    # Calculate accuracy score if we have both predicted and actual values
    if prediction.prediction_value is not None:
        if prediction.prediction_type in ["traffic_flow", "delay"]:
            # Numerical accuracy (percentage error)
            error_percentage = abs(prediction.prediction_value - actual_value) / max(actual_value, 1)
            accuracy = max(0, 1 - error_percentage)
        else:
            # Categorical accuracy (exact match)
            accuracy = 1.0 if str(prediction.prediction_category) == str(actual_value) else 0.0
        
        prediction.accuracy_score = round(accuracy, 3)
    
    db.commit()
    db.refresh(prediction)
    
    return {
        "prediction_id": str(prediction_id),
        "actual_value": actual_value,
        "accuracy_score": prediction.accuracy_score,
        "message": "Actual value updated successfully"
    }
