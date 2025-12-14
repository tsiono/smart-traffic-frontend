from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.v1.routes.auth import get_current_admin, get_current_user
from app.db.models_ai import AIModel
from app.db.models_user import User
from app.db.session import get_db
from app.schemas_ai import AIModelCreate, AIModelRead, AIModelUpdate
from app.services.model_service import ModelService
from app.services.prediction_service import PredictionService

router = APIRouter()


@router.post("/", response_model=AIModelRead, status_code=status.HTTP_201_CREATED)
def create_ai_model(
    model_data: AIModelCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    """Create a new AI model (Admin only)."""
    model_data.created_by = current_user.user_id
    model = ModelService.create_model(model_data, db)
    return model


@router.get("/", response_model=List[AIModelRead])
def list_ai_models(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    model_type: Optional[str] = Query(None, description="Filter by model type"),
    status: Optional[str] = Query(None, description="Filter by status"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """List AI models with optional filtering."""
    query = db.query(AIModel)
    
    if model_type:
        query = query.filter(AIModel.model_type == model_type)
    if status:
        query = query.filter(AIModel.status == status)
    
    models = (
        query.order_by(AIModel.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    
    return models


@router.get("/{model_id}", response_model=AIModelRead)
def get_ai_model(
    model_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get a specific AI model by ID."""
    model = db.query(AIModel).filter(AIModel.model_id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="AI model not found")
    return model


@router.patch("/{model_id}", response_model=AIModelRead)
def update_ai_model(
    model_id: UUID,
    model_update: AIModelUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Update an AI model (Admin only)."""
    model = db.query(AIModel).filter(AIModel.model_id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="AI model not found")
    
    update_data = model_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(model, field, value)
    
    db.commit()
    db.refresh(model)
    return model


@router.delete("/{model_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ai_model(
    model_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """Delete an AI model (Admin only)."""
    model = db.query(AIModel).filter(AIModel.model_id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="AI model not found")
    
    db.delete(model)
    db.commit()


@router.get("/type/{model_type}/active", response_model=AIModelRead)
def get_active_model_by_type(
    model_type: str,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get the active model for a specific type."""
    model = ModelService.get_active_model(model_type, db)
    if not model:
        raise HTTPException(
            status_code=404, 
            detail=f"No active model found for type: {model_type}"
        )
    return model


@router.get("/{model_id}/performance")
def get_model_performance(
    model_id: UUID,
    prediction_type: Optional[str] = Query(None, description="Prediction type for accuracy metrics"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get performance metrics for an AI model."""
    model = db.query(AIModel).filter(AIModel.model_id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="AI model not found")
    
    if model.model_type == "prediction" and prediction_type:
        accuracy_metrics = PredictionService.get_prediction_accuracy(
            model_id, prediction_type, db
        )
        return {
            "model_id": str(model_id),
            "model_type": model.model_type,
            "prediction_type": prediction_type,
            "performance_metrics": model.performance_metrics or {},
            "accuracy_metrics": accuracy_metrics
        }
    elif model.model_type == "rl":
        from app.services.rl_service import RLService
        rl_stats = RLService.get_model_performance_stats(model_id, db)
        return {
            "model_id": str(model_id),
            "model_type": model.model_type,
            "performance_metrics": model.performance_metrics or {},
            "rl_statistics": rl_stats
        }
    else:
        return {
            "model_id": str(model_id),
            "model_type": model.model_type,
            "performance_metrics": model.performance_metrics or {}
        }
