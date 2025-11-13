import pandas as pd
import numpy as np
from datetime import datetime
from typing import Optional, Tuple
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from sqlalchemy.orm import Session
from utils.database import RetrainLog
from utils.logger import log_event
from core.registry import ModelRegistryManager


class ModelRetrainer:
    """
    Handles automatic model retraining and versioning
    """
    
    def __init__(self, model_name: str):
        self.model_name = model_name
    
    def retrain_model(
        self,
        db: Session,
        training_data: pd.DataFrame,
        target_column: str,
        trigger_reason: str,
        old_model_id: Optional[int] = None
    ) -> Tuple[bool, dict]:
        """
        Retrain model with new data and register new version
        Returns: (success, details_dict)
        """
        try:
            log_event("RETRAIN_START", f"Starting retraining for {self.model_name}: {trigger_reason}")
            
            X = training_data.drop(columns=[target_column])
            y = training_data[target_column]
            
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            new_model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1
            )
            
            new_model.fit(X_train, y_train)
            
            predictions = new_model.predict(X_test)
            new_accuracy = accuracy_score(y_test, predictions)
            
            old_accuracy = None
            old_version = None
            
            if old_model_id:
                old_model = ModelRegistryManager.get_model(db, old_model_id)
                if old_model:
                    old_accuracy = old_model.accuracy
                    old_version = old_model.version
            
            new_model_entry = ModelRegistryManager.register_model(
                db=db,
                name=self.model_name,
                model_obj=new_model,
                accuracy=new_accuracy,
                model_metadata=f"Retrained due to: {trigger_reason}"
            )
            
            ModelRegistryManager.deprecate_old_versions(
                db, self.model_name, new_model_entry.version
            )
            
            retrain_log = RetrainLog(
                model_id=new_model_entry.id,
                old_version=old_version or "none",
                new_version=new_model_entry.version,
                trigger_reason=trigger_reason,
                old_accuracy=old_accuracy or 0.0,
                new_accuracy=new_accuracy,
                status="success",
                timestamp=datetime.utcnow(),
                details=f"Improved from {old_accuracy:.4f} to {new_accuracy:.4f}" if old_accuracy else f"Initial accuracy: {new_accuracy:.4f}"
            )
            
            db.add(retrain_log)
            db.commit()
            
            log_event(
                "RETRAIN_SUCCESS",
                f"Model {self.model_name} retrained successfully. New version: {new_model_entry.version}, Accuracy: {new_accuracy:.4f}"
            )
            
            return True, {
                'model_id': new_model_entry.id,
                'version': new_model_entry.version,
                'accuracy': new_accuracy,
                'old_accuracy': old_accuracy,
                'improvement': new_accuracy - old_accuracy if old_accuracy else 0
            }
            
        except Exception as e:
            log_event("RETRAIN_ERROR", f"Retraining failed: {str(e)}", "error")
            
            retrain_log = RetrainLog(
                model_id=old_model_id or 0,
                old_version=old_version or "unknown",
                new_version="failed",
                trigger_reason=trigger_reason,
                old_accuracy=old_accuracy or 0.0,
                new_accuracy=0.0,
                status="failed",
                timestamp=datetime.utcnow(),
                details=str(e)
            )
            db.add(retrain_log)
            db.commit()
            
            return False, {'error': str(e)}
    
    @staticmethod
    def get_retrain_history(db: Session, limit: int = 20):
        """
        Get recent retraining events
        """
        return db.query(RetrainLog).order_by(
            RetrainLog.timestamp.desc()
        ).limit(limit).all()
