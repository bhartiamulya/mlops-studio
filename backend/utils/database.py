from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'mlops.db')}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class ModelRegistry(Base):
    __tablename__ = "models"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    version = Column(String, index=True)
    accuracy = Column(Float)
    status = Column(String, default="healthy")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    file_path = Column(String)
    model_metadata = Column(String, nullable=True)


class MetricLog(Base):
    __tablename__ = "metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, index=True)
    model_version = Column(String)
    accuracy = Column(Float)
    latency = Column(Float)
    drift_score = Column(Float, default=0.0)
    timestamp = Column(DateTime, default=datetime.utcnow)


class RetrainLog(Base):
    __tablename__ = "retrain_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer)
    old_version = Column(String)
    new_version = Column(String)
    trigger_reason = Column(String)
    old_accuracy = Column(Float)
    new_accuracy = Column(Float)
    status = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)
    details = Column(String, nullable=True)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    Base.metadata.create_all(bind=engine)
