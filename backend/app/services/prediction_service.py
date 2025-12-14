from datetime import datetime
from typing import Dict, List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models_ai import AIModel, ModelPrediction
from app.db.models_network import Intersection
from app.schemas_ai import PredictionRequest, PredictionResponse
from app.services.model_service import ModelService


class PredictionService:
    """Service for handling traffic predictions using AI models."""

    @classmethod
    def make_prediction(
        cls, request: PredictionRequest, db: Session
    ) -> Optional[PredictionResponse]:
        """Make a traffic prediction using the active prediction model."""
        
        # Validate intersection exists
        intersection = db.query(Intersection).filter(
            Intersection.intersection_id == request.intersection_id
        ).first()
        if not intersection:
            raise ValueError("Intersection not found")

        # Get active prediction model
        model_record = ModelService.get_active_model("prediction", db)
        if not model_record:
            raise ValueError("No active prediction model available")

        # Load the model
        model = ModelService.load_model(model_record.model_id, db)
        if not model:
            raise ValueError("Failed to load prediction model")

        # Get historical data for prediction
        historical_data = ModelService.get_historical_data_for_prediction(
            request.intersection_id, hours_back=24, db=db
        )

        # Make prediction based on type
        if request.prediction_type == "traffic_flow":
            result = model.predict_traffic_flow(
                historical_data, request.prediction_horizon_minutes
            )
        elif request.prediction_type == "congestion":
            result = model.predict_congestion(
                historical_data, request.prediction_horizon_minutes
            )
        elif request.prediction_type == "delay":
            result = model.predict_delay(
                historical_data, request.prediction_horizon_minutes
            )
        else:
            raise ValueError(f"Unsupported prediction type: {request.prediction_type}")

        # Store prediction in database
        prediction_record = ModelPrediction(
            model_id=model_record.model_id,
            intersection_id=request.intersection_id,
            prediction_type=request.prediction_type,
            input_data={
                "historical_data_points": len(historical_data),
                "prediction_horizon_minutes": request.prediction_horizon_minutes,
                "input_features": request.input_features or {}
            },
            prediction_value=result.get("prediction_value"),
            prediction_category=result.get("prediction_category"),
            confidence_score=result.get("confidence_score"),
            prediction_horizon_minutes=request.prediction_horizon_minutes
        )

        db.add(prediction_record)
        db.commit()
        db.refresh(prediction_record)

        return PredictionResponse(
            prediction_id=prediction_record.prediction_id,
            model_id=model_record.model_id,
            intersection_id=request.intersection_id,
            prediction_type=request.prediction_type,
            prediction_value=result.get("prediction_value"),
            prediction_category=result.get("prediction_category"),
            confidence_score=result.get("confidence_score"),
            prediction_horizon_minutes=request.prediction_horizon_minutes,
            created_at=prediction_record.created_at
        )

    @classmethod
    def get_predictions_for_intersection(
        cls, intersection_id: UUID, limit: int, db: Session
    ) -> List[ModelPrediction]:
        """Get recent predictions for an intersection."""
        return (
            db.query(ModelPrediction)
            .filter(ModelPrediction.intersection_id == intersection_id)
            .order_by(ModelPrediction.created_at.desc())
            .limit(limit)
            .all()
        )

    @classmethod
    def get_prediction_accuracy(
        cls, model_id: UUID, prediction_type: str, db: Session
    ) -> Dict[str, float]:
        """Calculate prediction accuracy metrics for a model."""
        predictions = (
            db.query(ModelPrediction)
            .filter(
                ModelPrediction.model_id == model_id,
                ModelPrediction.prediction_type == prediction_type,
                ModelPrediction.actual_value.isnot(None)
            )
            .all()
        )

        if not predictions:
            return {"accuracy": 0.0, "mae": 0.0, "rmse": 0.0, "sample_size": 0}

        # Calculate metrics for numerical predictions
        if prediction_type in ["traffic_flow", "delay"]:
            errors = []
            for pred in predictions:
                if pred.prediction_value is not None and pred.actual_value is not None:
                    error = abs(pred.prediction_value - pred.actual_value)
                    errors.append(error)

            if errors:
                mae = sum(errors) / len(errors)
                rmse = (sum(e**2 for e in errors) / len(errors)) ** 0.5
                # Simple accuracy: percentage of predictions within 20% of actual
                accurate_predictions = sum(
                    1 for i, pred in enumerate(predictions)
                    if pred.prediction_value and pred.actual_value and
                    abs(pred.prediction_value - pred.actual_value) / max(pred.actual_value, 1) <= 0.2
                )
                accuracy = accurate_predictions / len(predictions)
            else:
                mae = rmse = accuracy = 0.0
        else:
            # Categorical accuracy for congestion predictions
            correct_predictions = sum(
                1 for pred in predictions
                if pred.prediction_category == pred.actual_value
            )
            accuracy = correct_predictions / len(predictions) if predictions else 0.0
            mae = rmse = 0.0

        return {
            "accuracy": round(accuracy, 3),
            "mae": round(mae, 2),
            "rmse": round(rmse, 2),
            "sample_size": len(predictions)
        }

    @classmethod
    def batch_predict_all_intersections(
        cls, prediction_type: str, horizon_minutes: int, db: Session
    ) -> List[PredictionResponse]:
        """Make predictions for all active intersections."""
        intersections = db.query(Intersection).filter(
            Intersection.status == "Online"
        ).all()

        predictions = []
        for intersection in intersections:
            try:
                request = PredictionRequest(
                    intersection_id=intersection.intersection_id,
                    prediction_type=prediction_type,
                    prediction_horizon_minutes=horizon_minutes
                )
                prediction = cls.make_prediction(request, db)
                if prediction:
                    predictions.append(prediction)
            except Exception as e:
                print(f"Failed to predict for intersection {intersection.intersection_id}: {e}")
                continue

        return predictions
