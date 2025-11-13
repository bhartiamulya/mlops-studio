import pickle
import os
from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from utils.database import ModelRegistry
from utils.logger import log_event

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, 'models')
os.makedirs(MODELS_DIR, exist_ok=True)


class ModelRegistryManager:
    """
    Manages model registration, versioning, and retrieval
    """
    
    @staticmethod
    def register_model(
        db: Session,
        name: str,
        model_obj,
        accuracy: float,
        model_metadata: Optional[str] = None
    ) -> ModelRegistry:
        """
        Register a new model or create a new version
        """
        existing_models = db.query(ModelRegistry).filter(
            ModelRegistry.name == name
        ).order_by(ModelRegistry.version.desc()).all()
        
        if existing_models:
            latest_version = existing_models[0].version
            version_num = int(latest_version.split('_')[1]) + 1
            new_version = f"v_{version_num}"
        else:
            new_version = "v_1"
        
        file_name = f"{name}_{new_version}.pkl"
        file_path = os.path.join(MODELS_DIR, file_name)
        
        with open(file_path, 'wb') as f:
            pickle.dump(model_obj, f)
        
        model_entry = ModelRegistry(
            name=name,
            version=new_version,
            accuracy=accuracy,
            status="healthy",
            file_path=file_path,
            model_metadata=model_metadata,
            is_active=True
        )
        
        db.add(model_entry)
        db.commit()
        db.refresh(model_entry)
        
        log_event("MODEL_REGISTERED", f"Model {name} {new_version} registered with accuracy {accuracy:.4f}")
        
        return model_entry
    
    @staticmethod
    def get_model(db: Session, model_id: int) -> Optional[ModelRegistry]:
        """
        Retrieve model metadata by ID
        """
        return db.query(ModelRegistry).filter(ModelRegistry.id == model_id).first()
    
    @staticmethod
    def get_all_models(db: Session) -> List[ModelRegistry]:
        """
        Get all registered models
        """
        return db.query(ModelRegistry).order_by(ModelRegistry.created_at.desc()).all()
    
    @staticmethod
    def get_active_model(db: Session, name: str) -> Optional[ModelRegistry]:
        """
        Get the currently active version of a model
        """
        return db.query(ModelRegistry).filter(
            ModelRegistry.name == name,
            ModelRegistry.is_active == True
        ).order_by(ModelRegistry.version.desc()).first()
    
    @staticmethod
    def load_model_object(model_entry: ModelRegistry):
        """
        Load the actual model object from disk
        """
        if not os.path.exists(model_entry.file_path):
            raise FileNotFoundError(f"Model file not found: {model_entry.file_path}")
        
        with open(model_entry.file_path, 'rb') as f:
            return pickle.load(f)
    
    @staticmethod
    def update_model_status(db: Session, model_id: int, status: str):
        """
        Update model status (healthy, warning, broken)
        """
        model = db.query(ModelRegistry).filter(ModelRegistry.id == model_id).first()
        if model:
            model.status = status
            model.updated_at = datetime.utcnow()
            db.commit()
            log_event("STATUS_UPDATE", f"Model {model.name} {model.version} status changed to {status}")
    
    @staticmethod
    def deprecate_old_versions(db: Session, name: str, keep_version: str):
        """
        Mark old versions as inactive when a new version is deployed
        """
        old_models = db.query(ModelRegistry).filter(
            ModelRegistry.name == name,
            ModelRegistry.version != keep_version
        ).all()
        
        for model in old_models:
            model.is_active = False
            model.status = "deprecated"
        
        db.commit()
        log_event("DEPRECATION", f"Deprecated old versions of {name}, keeping {keep_version}")
