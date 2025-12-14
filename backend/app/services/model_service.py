import json
import pickle
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from uuid import UUID

import numpy as np
from sqlalchemy.orm import Session

from app.db.models_ai import AIModel, ModelPrediction, RLAction
from app.db.models_network import TrafficDataAggregated
from app.schemas_ai import AIModelCreate, PredictionRequest, RLStateRequest


class ModelService:
    """Service for managing AI models and their lifecycle."""

    _loaded_models: Dict[str, Any] = {}  # Cache for loaded models

    @classmethod
    def create_model(cls, model_data: AIModelCreate, db: Session) -> AIModel:
        """Create a new AI model record."""
        model = AIModel(**model_data.model_dump())
        db.add(model)
        db.commit()
        db.refresh(model)
        return model

    @classmethod
    def get_active_model(cls, model_type: str, db: Session) -> Optional[AIModel]:
        """Get the active model for a specific type."""
        return (
            db.query(AIModel)
            .filter(AIModel.model_type == model_type, AIModel.status == "Active")
            .order_by(AIModel.created_at.desc())
            .first()
        )

    @classmethod
    def load_model(cls, model_id: UUID, db: Session) -> Optional[Any]:
        """Load a model into memory (mock implementation)."""
        model_key = str(model_id)
        
        if model_key in cls._loaded_models:
            return cls._loaded_models[model_key]

        model_record = db.query(AIModel).filter(AIModel.model_id == model_id).first()
        if not model_record:
            return None

        # Mock model loading - in production, this would load actual model files
        if model_record.model_type == "prediction":
            mock_model = MockPredictionModel(model_record.config or {})
        elif model_record.model_type == "rl":
            mock_model = MockRLModel(model_record.config or {})
        elif model_record.model_type == "cv":
            mock_model = MockCVModel(model_record.config or {})
        else:
            return None

        cls._loaded_models[model_key] = mock_model
        
        # Update last used timestamp
        model_record.last_used_at = datetime.utcnow()
        db.commit()
        
        return mock_model

    @classmethod
    def get_historical_data_for_prediction(
        cls, intersection_id: UUID, hours_back: int, db: Session
    ) -> List[Dict[str, Any]]:
        """Get historical traffic data for prediction input."""
        cutoff_time = datetime.utcnow() - timedelta(hours=hours_back)
        
        data_points = (
            db.query(TrafficDataAggregated)
            .filter(
                TrafficDataAggregated.intersection_id == intersection_id,
                TrafficDataAggregated.timestamp >= cutoff_time
            )
            .order_by(TrafficDataAggregated.timestamp.desc())
            .limit(100)
            .all()
        )

        return [
            {
                "timestamp": point.timestamp.isoformat(),
                "vehicle_count_inbound": point.vehicle_count_inbound or 0,
                "vehicle_count_outbound": point.vehicle_count_outbound or 0,
                "avg_speed_inbound": point.avg_speed_inbound or 0,
                "avg_speed_outbound": point.avg_speed_outbound or 0,
                "congestion_level": point.congestion_level or "Low",
                "predicted_delay_min": point.predicted_delay_min or 0,
            }
            for point in data_points
        ]


class MockPredictionModel:
    """Mock prediction model for demonstration."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model_type = "prediction"

    def predict_traffic_flow(self, historical_data: List[Dict], horizon_minutes: int) -> Dict[str, Any]:
        """Predict future traffic flow based on historical data."""
        if not historical_data:
            return {
                "prediction_value": 100.0,
                "confidence_score": 0.5,
                "prediction_category": "Moderate"
            }

        # Simple trend-based prediction
        recent_counts = [
            (point.get("vehicle_count_inbound", 0) + point.get("vehicle_count_outbound", 0))
            for point in historical_data[:10]
        ]
        
        if recent_counts:
            avg_recent = sum(recent_counts) / len(recent_counts)
            # Add some trend analysis
            if len(recent_counts) >= 3:
                trend = (recent_counts[0] - recent_counts[-1]) / len(recent_counts)
                predicted_value = avg_recent + (trend * horizon_minutes / 15)
            else:
                predicted_value = avg_recent
        else:
            predicted_value = 100.0

        # Determine category
        if predicted_value < 80:
            category = "Low"
        elif predicted_value < 150:
            category = "Moderate"
        elif predicted_value < 220:
            category = "High"
        else:
            category = "Severe"

        # Mock confidence based on data availability
        confidence = min(0.9, 0.5 + (len(historical_data) * 0.02))

        return {
            "prediction_value": round(predicted_value, 1),
            "confidence_score": round(confidence, 2),
            "prediction_category": category
        }

    def predict_congestion(self, historical_data: List[Dict], horizon_minutes: int) -> Dict[str, Any]:
        """Predict congestion level."""
        if not historical_data:
            return {
                "prediction_category": "Moderate",
                "confidence_score": 0.5
            }

        # Analyze recent congestion patterns
        recent_congestion = [point.get("congestion_level", "Low") for point in historical_data[:5]]
        congestion_scores = {"Low": 1, "Moderate": 2, "High": 3, "Severe": 4}
        
        avg_score = sum(congestion_scores.get(level, 1) for level in recent_congestion) / len(recent_congestion)
        
        # Predict slight increase during peak hours
        current_hour = datetime.utcnow().hour
        if 7 <= current_hour <= 9 or 17 <= current_hour <= 19:
            avg_score += 0.5

        # Convert back to category
        if avg_score < 1.5:
            predicted_category = "Low"
        elif avg_score < 2.5:
            predicted_category = "Moderate"
        elif avg_score < 3.5:
            predicted_category = "High"
        else:
            predicted_category = "Severe"

        return {
            "prediction_category": predicted_category,
            "confidence_score": round(min(0.9, 0.6 + (len(historical_data) * 0.02)), 2)
        }

    def predict_delay(self, historical_data: List[Dict], horizon_minutes: int) -> Dict[str, Any]:
        """Predict traffic delay."""
        if not historical_data:
            return {
                "prediction_value": 5.0,
                "confidence_score": 0.5
            }

        recent_delays = [point.get("predicted_delay_min", 0) for point in historical_data[:8]]
        avg_delay = sum(recent_delays) / len(recent_delays) if recent_delays else 5.0
        
        # Factor in time of day
        current_hour = datetime.utcnow().hour
        if 7 <= current_hour <= 9 or 17 <= current_hour <= 19:
            avg_delay *= 1.3

        return {
            "prediction_value": round(max(0, avg_delay), 1),
            "confidence_score": round(min(0.85, 0.6 + (len(historical_data) * 0.015)), 2)
        }


class MockRLModel:
    """Mock RL model for traffic signal control."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model_type = "rl"
        self.action_space = ["NS_Green", "NS_Yellow", "EW_Green", "EW_Yellow", "All_Red"]

    def get_recommended_action(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Get recommended traffic signal action based on current state."""
        current_phase = state.get("current_phase", "NS_Green")
        inbound_count = state.get("vehicle_counts", {}).get("inbound", 0)
        outbound_count = state.get("vehicle_counts", {}).get("outbound", 0)
        
        # Simple rule-based logic (placeholder for actual RL)
        total_vehicles = inbound_count + outbound_count
        
        # Determine best action based on traffic load
        if total_vehicles > 200:  # High traffic
            if "NS" in current_phase:
                recommended_action = "EW_Green"  # Switch to reduce congestion
                action_value = 0.8
            else:
                recommended_action = "NS_Green"
                action_value = 0.8
        elif total_vehicles < 50:  # Low traffic
            # Keep current phase longer
            if "Yellow" in current_phase:
                recommended_action = current_phase.replace("Yellow", "Green")
            else:
                recommended_action = current_phase
            action_value = 0.6
        else:  # Moderate traffic
            # Standard cycling
            if current_phase == "NS_Green":
                recommended_action = "NS_Yellow"
            elif current_phase == "NS_Yellow":
                recommended_action = "EW_Green"
            elif current_phase == "EW_Green":
                recommended_action = "EW_Yellow"
            else:
                recommended_action = "NS_Green"
            action_value = 0.7

        confidence = min(0.9, 0.5 + (total_vehicles / 500))

        return {
            "recommended_action": recommended_action,
            "action_value": round(action_value, 2),
            "confidence_score": round(confidence, 2),
            "reasoning": f"Based on {total_vehicles} total vehicles and current phase {current_phase}"
        }


class MockCVModel:
    """Mock Computer Vision model for vehicle detection."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model_type = "cv"

    def process_image(self, image_data: Optional[str] = None) -> Dict[str, Any]:
        """Process camera image to detect vehicles (mock implementation)."""
        # Mock vehicle detection results
        import random
        
        detected_vehicles = random.randint(5, 35)
        
        # Mock vehicle type distribution
        car_ratio = random.uniform(0.7, 0.9)
        truck_ratio = random.uniform(0.05, 0.2)
        motorcycle_ratio = 1 - car_ratio - truck_ratio
        
        vehicle_types = {
            "car": int(detected_vehicles * car_ratio),
            "truck": int(detected_vehicles * truck_ratio),
            "motorcycle": int(detected_vehicles * motorcycle_ratio)
        }
        
        # Determine congestion based on vehicle count
        if detected_vehicles < 10:
            congestion_level = "Low"
        elif detected_vehicles < 20:
            congestion_level = "Moderate"
        elif detected_vehicles < 30:
            congestion_level = "High"
        else:
            congestion_level = "Severe"
        
        confidence_scores = {
            "vehicle_detection": random.uniform(0.85, 0.98),
            "type_classification": random.uniform(0.75, 0.92),
            "congestion_assessment": random.uniform(0.80, 0.95)
        }
        
        return {
            "detected_vehicles": detected_vehicles,
            "vehicle_types": vehicle_types,
            "congestion_level": congestion_level,
            "confidence_scores": confidence_scores,
            "processing_time_ms": random.uniform(50, 200)
        }
