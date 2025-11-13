from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from datetime import datetime

from utils.database import get_db, MetricLog
from core.monitor import ModelMonitor
from utils.logger import log_event

router = APIRouter(prefix="/api/metrics", tags=["metrics"])


class MetricResponse(BaseModel):
    id: int
    model_id: int
    model_version: str
    accuracy: float
    latency: float
    drift_score: float
    timestamp: datetime
    
    class Config:
        from_attributes = True


class MetricCreate(BaseModel):
    model_id: int
    model_version: str
    accuracy: float
    latency: float
    drift_score: float = 0.0


@router.get("/{model_id}", response_model=List[MetricResponse])
def get_model_metrics(
    model_id: int,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get recent metrics for a specific model
    """
    metrics = ModelMonitor.get_recent_metrics(db, model_id, limit)
    return metrics


@router.get("/latest/{model_id}", response_model=MetricResponse)
def get_latest_metric(model_id: int, db: Session = Depends(get_db)):
    """
    Get the most recent metric for a model
    """
    metric = db.query(MetricLog).filter(
        MetricLog.model_id == model_id
    ).order_by(MetricLog.timestamp.desc()).first()
    
    if not metric:
        raise HTTPException(status_code=404, detail="No metrics found for this model")
    
    return metric


@router.post("/", response_model=MetricResponse)
def log_metric(metric: MetricCreate, db: Session = Depends(get_db)):
    """
    Manually log a metric entry
    """
    monitor = ModelMonitor(metric.model_id, metric.model_version)
    
    metric_entry = monitor.log_metrics(
        db=db,
        accuracy=metric.accuracy,
        latency=metric.latency,
        drift_score=metric.drift_score
    )
    
    return metric_entry


@router.get("/summary/{model_id}")
def get_metrics_summary(model_id: int, db: Session = Depends(get_db)):
    """
    Get aggregated metrics summary for a model
    """
    metrics = db.query(MetricLog).filter(
        MetricLog.model_id == model_id
    ).order_by(MetricLog.timestamp.desc()).limit(100).all()
    
    if not metrics:
        raise HTTPException(status_code=404, detail="No metrics found")
    
    accuracies = [m.accuracy for m in metrics]
    latencies = [m.latency for m in metrics]
    drift_scores = [m.drift_score for m in metrics]
    
    summary = {
        "model_id": model_id,
        "total_evaluations": len(metrics),
        "avg_accuracy": sum(accuracies) / len(accuracies),
        "min_accuracy": min(accuracies),
        "max_accuracy": max(accuracies),
        "avg_latency": sum(latencies) / len(latencies),
        "avg_drift": sum(drift_scores) / len(drift_scores),
        "latest_accuracy": metrics[0].accuracy,
        "latest_drift": metrics[0].drift_score,
        "current_status": ModelMonitor.check_health_thresholds(
            metrics[0].accuracy,
            metrics[0].drift_score
        )
    }
    
    return summary
