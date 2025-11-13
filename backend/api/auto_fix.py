from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from datetime import datetime
import pandas as pd
import numpy as np

from utils.database import get_db, RetrainLog
from core.retrain import ModelRetrainer
from core.registry import ModelRegistryManager
from core.monitor import ModelMonitor
from core.drift_detector import DriftDetector
from utils.logger import log_event

router = APIRouter(prefix="/api/auto-fix", tags=["auto-fix"])


class RetrainRequest(BaseModel):
    model_id: int
    trigger_reason: str = "Manual trigger"


class RetrainResponse(BaseModel):
    id: int
    model_id: int
    old_version: str
    new_version: str
    trigger_reason: str
    old_accuracy: float
    new_accuracy: float
    status: str
    timestamp: datetime
    details: str = None
    
    class Config:
        from_attributes = True


class DriftCheckRequest(BaseModel):
    model_id: int
    simulate_drift: bool = False


def perform_retrain(db: Session, model_id: int, trigger_reason: str):
    """
    Background task for model retraining
    """
    model = ModelRegistryManager.get_model(db, model_id)
    if not model:
        log_event("RETRAIN_ERROR", f"Model {model_id} not found", "error")
        return
    
    training_data = generate_sample_data()
    
    retrainer = ModelRetrainer(model.name)
    success, details = retrainer.retrain_model(
        db=db,
        training_data=training_data,
        target_column='target',
        trigger_reason=trigger_reason,
        old_model_id=model_id
    )
    
    if success:
        ModelRegistryManager.update_model_status(db, details['model_id'], 'healthy')


def generate_sample_data(n_samples: int = 500, add_drift: bool = False) -> pd.DataFrame:
    """
    Generate synthetic training data (Iris-like dataset)
    """
    np.random.seed(42 if not add_drift else None)
    
    n_features = 4
    n_classes = 3
    
    data = []
    for class_idx in range(n_classes):
        class_mean = np.random.randn(n_features) * 2 + class_idx * 3
        
        if add_drift:
            class_mean += np.random.randn(n_features) * 1.5
        
        class_cov = np.eye(n_features) * (0.5 + np.random.rand())
        samples = np.random.multivariate_normal(
            class_mean,
            class_cov,
            n_samples // n_classes
        )
        
        class_data = pd.DataFrame(
            samples,
            columns=[f'feature_{i}' for i in range(n_features)]
        )
        class_data['target'] = class_idx
        data.append(class_data)
    
    return pd.concat(data, ignore_index=True)


@router.post("/retrain")
def trigger_retrain(
    request: RetrainRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Manually trigger model retraining
    """
    model = ModelRegistryManager.get_model(db, request.model_id)
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    background_tasks.add_task(perform_retrain, db, request.model_id, request.trigger_reason)
    
    log_event("RETRAIN_TRIGGERED", f"Retraining triggered for model {model.name}: {request.trigger_reason}")
    
    return {
        "success": True,
        "message": f"Retraining started for {model.name}",
        "model_id": request.model_id
    }


@router.post("/check-drift")
def check_drift(request: DriftCheckRequest, db: Session = Depends(get_db)):
    """
    Check for data drift and trigger auto-healing if needed
    """
    model = ModelRegistryManager.get_model(db, request.model_id)
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    reference_data = generate_sample_data(n_samples=300, add_drift=False)
    current_data = generate_sample_data(
        n_samples=200,
        add_drift=request.simulate_drift
    )
    
    detector = DriftDetector(reference_data.drop(columns=['target']))
    drift_detected, drift_score, drift_details = detector.detect_drift(
        current_data.drop(columns=['target'])
    )
    
    monitor = ModelMonitor(model.id, model.version)
    
    should_retrain, reason = ModelMonitor.should_trigger_retrain(
        accuracy=model.accuracy,
        drift_score=drift_score
    )
    
    new_status = ModelMonitor.check_health_thresholds(model.accuracy, drift_score)
    ModelRegistryManager.update_model_status(db, model.id, new_status)
    
    response = {
        "model_id": model.id,
        "drift_detected": drift_detected,
        "drift_score": drift_score,
        "drift_details": drift_details,
        "current_status": new_status,
        "should_retrain": should_retrain,
        "reason": reason
    }
    
    if should_retrain and request.simulate_drift:
        log_event("AUTO_HEAL", f"Auto-healing triggered for {model.name}: {reason}")
        response["auto_heal_triggered"] = True
    
    return response


@router.get("/retrain-history", response_model=List[RetrainResponse])
def get_retrain_history(limit: int = 20, db: Session = Depends(get_db)):
    """
    Get history of retraining events
    """
    history = ModelRetrainer.get_retrain_history(db, limit)
    return history


@router.post("/simulate-failure/{model_id}")
def simulate_failure(
    model_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Simulate model failure and trigger auto-fix
    """
    model = ModelRegistryManager.get_model(db, model_id)
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    ModelRegistryManager.update_model_status(db, model_id, "broken")
    
    log_event("SIMULATION", f"Simulated failure for model {model.name}")
    
    background_tasks.add_task(
        perform_retrain,
        db,
        model_id,
        "Simulated failure - auto-healing triggered"
    )
    
    return {
        "success": True,
        "message": "Failure simulated, auto-healing initiated",
        "model_id": model_id
    }
