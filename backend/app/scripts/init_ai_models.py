"""
Script to initialize default AI models for the Smart Traffic Management System.
Run this after database migration to set up baseline models.
"""

from datetime import datetime

from sqlalchemy.orm import Session

from app.db.models_ai import AIModel
from app.db.session import SessionLocal


def create_default_models():
    """Create default AI models for prediction, RL, and CV."""
    db: Session = SessionLocal()
    
    try:
        # Check if models already exist
        existing_models = db.query(AIModel).count()
        if existing_models > 0:
            print(f"Found {existing_models} existing models. Skipping initialization.")
            return

        # Create default prediction model
        prediction_model = AIModel(
            name="Traffic Flow Predictor v1.0",
            model_type="prediction",
            version="1.0.0",
            description="Baseline traffic flow prediction model using historical data trends",
            config={
                "algorithm": "trend_analysis",
                "lookback_hours": 24,
                "prediction_types": ["traffic_flow", "congestion", "delay"],
                "confidence_threshold": 0.6
            },
            performance_metrics={
                "accuracy": 0.75,
                "mae": 15.2,
                "rmse": 22.8,
                "training_samples": 10000
            },
            status="Active",
            created_at=datetime.utcnow()
        )
        db.add(prediction_model)

        # Create default RL model
        rl_model = AIModel(
            name="Traffic Signal Controller v1.0",
            model_type="rl",
            version="1.0.0",
            description="Rule-based traffic signal control agent (RL skeleton)",
            config={
                "algorithm": "rule_based",
                "action_space": ["NS_Green", "NS_Yellow", "EW_Green", "EW_Yellow", "All_Red"],
                "state_features": ["vehicle_counts", "queue_lengths", "waiting_times"],
                "reward_function": "traffic_flow_optimization"
            },
            performance_metrics={
                "average_reward": 0.65,
                "success_rate": 0.72,
                "actions_taken": 0,
                "applied_actions": 0
            },
            status="Active",
            created_at=datetime.utcnow()
        )
        db.add(rl_model)

        # Create default CV model
        cv_model = AIModel(
            name="Vehicle Detection System v1.0",
            model_type="cv",
            version="1.0.0",
            description="Mock computer vision model for vehicle detection and classification",
            config={
                "algorithm": "mock_detection",
                "detection_classes": ["car", "truck", "motorcycle"],
                "confidence_threshold": 0.8,
                "processing_resolution": "1920x1080"
            },
            performance_metrics={
                "detection_accuracy": 0.89,
                "classification_accuracy": 0.84,
                "processing_time_ms": 125,
                "fps": 8
            },
            status="Active",
            created_at=datetime.utcnow()
        )
        db.add(cv_model)

        db.commit()
        
        print("✅ Successfully created default AI models:")
        print(f"  - Prediction Model: {prediction_model.model_id}")
        print(f"  - RL Model: {rl_model.model_id}")
        print(f"  - CV Model: {cv_model.model_id}")
        
    except Exception as e:
        print(f"❌ Error creating default models: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    create_default_models()
