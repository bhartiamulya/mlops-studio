from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from datetime import datetime
import pickle
import io

from utils.database import get_db, ModelRegistry
from core.registry import ModelRegistryManager
from utils.logger import log_event

router = APIRouter(prefix="/api/models", tags=["models"])


class ModelResponse(BaseModel):
    id: int
    name: str
    version: str
    accuracy: float
    status: str
    created_at: datetime
    updated_at: datetime
    is_active: bool
    model_metadata: str = None
    
    class Config:
        from_attributes = True


class ModelCreate(BaseModel):
    name: str
    accuracy: float
    model_metadata: str = None


@router.get("/", response_model=List[ModelResponse])
def get_all_models(db: Session = Depends(get_db)):
    """
    Retrieve all registered models
    """
    models = ModelRegistryManager.get_all_models(db)
    return models


@router.get("/{model_id}", response_model=ModelResponse)
def get_model(model_id: int, db: Session = Depends(get_db)):
    """
    Get specific model by ID
    """
    model = ModelRegistryManager.get_model(db, model_id)
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    return model


@router.post("/upload")
async def upload_model(
    file: UploadFile = File(...),
    name: str = None,
    accuracy: str = "0.0",
    db: Session = Depends(get_db)
):
    """
    Upload a pickled model file
    """
    try:
        contents = await file.read()
        model_obj = pickle.loads(contents)
        
        model_name = name or file.filename.replace('.pkl', '')
        
        model_entry = ModelRegistryManager.register_model(
            db=db,
            name=model_name,
            model_obj=model_obj,
            accuracy=float(accuracy),
            model_metadata=f"Uploaded via API: {file.filename}"
        )
        
        return {
            "success": True,
            "model_id": model_entry.id,
            "version": model_entry.version,
            "message": f"Model {model_name} uploaded successfully"
        }
        
    except Exception as e:
        log_event("UPLOAD_ERROR", f"Failed to upload model: {str(e)}", "error")
        raise HTTPException(status_code=400, detail=f"Upload failed: {str(e)}")


@router.delete("/{model_id}")
def delete_model(model_id: int, db: Session = Depends(get_db)):
    """
    Soft delete a model (mark as inactive)
    """
    model = ModelRegistryManager.get_model(db, model_id)
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    
    model.is_active = False
    model.status = "deleted"
    db.commit()
    
    log_event("MODEL_DELETED", f"Model {model.name} {model.version} marked as deleted")
    
    return {"success": True, "message": "Model deleted successfully"}


@router.patch("/{model_id}/status")
def update_status(model_id: int, status: str, db: Session = Depends(get_db)):
    """
    Update model status manually
    """
    valid_statuses = ["healthy", "warning", "broken", "deprecated"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of {valid_statuses}")
    
    ModelRegistryManager.update_model_status(db, model_id, status)
    
    return {"success": True, "message": f"Status updated to {status}"}
