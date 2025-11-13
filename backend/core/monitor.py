import time
import numpy as np
from datetime import datetime
from typing import Dict, Any
from sqlalchemy.orm import Session
from sklearn.metrics import accuracy_score
from utils.database import MetricLog
from utils.logger import log_event


class ModelMonitor:
    """
    Monitors model performance metrics in real-time
    """
    
    def __init__(self, model_id: int, model_version: str):
        self.model_id = model_id
        self.model_version = model_version
    
    def evaluate_model(self, model, X_test, y_test) -> Dict[str, float]:
        """
        Evaluate model and measure latency
        """
        start_time = time.time()
        predictions = model.predict(X_test)
        latency = (time.time() - start_time) * 1000
        
        accuracy = accuracy_score(y_test, predictions)
        
        return {
            'accuracy': accuracy,
            'latency': latency,
            'predictions': predictions
        }
    
    def log_metrics(
        self,
        db: Session,
        accuracy: float,
        latency: float,
        drift_score: float = 0.0
    ) -> MetricLog:
        """
        Store metrics in database
        """
        metric_entry = MetricLog(
            model_id=self.model_id,
            model_version=self.model_version,
            accuracy=accuracy,
            latency=latency,
            drift_score=drift_score,
            timestamp=datetime.utcnow()
        )
        
        db.add(metric_entry)
        db.commit()
        db.refresh(metric_entry)
        
        log_event(
            "METRICS_LOGGED",
            f"Model {self.model_version}: Accuracy={accuracy:.4f}, Latency={latency:.2f}ms, Drift={drift_score:.2f}%"
        )
        
        return metric_entry
    
    @staticmethod
    def get_recent_metrics(db: Session, model_id: int, limit: int = 50):
        """
        Retrieve recent metrics for a model
        """
        return db.query(MetricLog).filter(
            MetricLog.model_id == model_id
        ).order_by(MetricLog.timestamp.desc()).limit(limit).all()
    
    @staticmethod
    def check_health_thresholds(accuracy: float, drift_score: float) -> str:
        """
        Determine model health status based on thresholds
        Returns: 'healthy', 'warning', or 'broken'
        """
        if accuracy < 0.7 or drift_score > 30:
            return 'broken'
        elif accuracy < 0.8 or drift_score > 20:
            return 'warning'
        else:
            return 'healthy'
    
    @staticmethod
    def should_trigger_retrain(accuracy: float, drift_score: float) -> tuple[bool, str]:
        """
        Decide if automatic retraining should be triggered
        Returns: (should_retrain, reason)
        """
        if accuracy < 0.7:
            return True, f"Low accuracy: {accuracy:.2%}"
        elif drift_score > 25:
            return True, f"High drift: {drift_score:.2f}%"
        else:
            return False, "Model performing within acceptable range"
