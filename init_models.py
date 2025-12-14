import sys
sys.path.append('/app')

from app.db.models_ai import AIModel
from app.db.session import SessionLocal
from datetime import datetime

db = SessionLocal()

try:
    # Create prediction model
    prediction_model = AIModel(
        name='Traffic Flow Predictor v1.0',
        model_type='prediction',
        version='1.0.0',
        description='Baseline traffic flow prediction model',
        status='Active',
        created_at=datetime.utcnow()
    )
    db.add(prediction_model)

    # Create RL model
    rl_model = AIModel(
        name='Traffic Signal Controller v1.0',
        model_type='rl',
        version='1.0.0',
        description='Rule-based traffic signal control agent',
        status='Active',
        created_at=datetime.utcnow()
    )
    db.add(rl_model)

    # Create CV model
    cv_model = AIModel(
        name='Vehicle Detection System v1.0',
        model_type='cv',
        version='1.0.0',
        description='Mock computer vision model',
        status='Active',
        created_at=datetime.utcnow()
    )
    db.add(cv_model)

    db.commit()
    print('✅ Default AI models created successfully')
    print(f'Prediction Model ID: {prediction_model.model_id}')
    print(f'RL Model ID: {rl_model.model_id}')
    print(f'CV Model ID: {cv_model.model_id}')
except Exception as e:
    print(f'Error: {e}')
    db.rollback()
finally:
    db.close()
