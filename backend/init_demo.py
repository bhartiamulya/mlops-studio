import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from sqlalchemy.orm import Session

from utils.database import init_db, SessionLocal
from core.registry import ModelRegistryManager
from core.monitor import ModelMonitor
from utils.logger import log_event


def create_sample_dataset():
    
    np.random.seed(42)
    n_samples = 500
    n_features = 4
    n_classes = 3
    
    data = []
    for class_idx in range(n_classes):
        class_mean = np.random.randn(n_features) * 2 + class_idx * 3
        class_cov = np.eye(n_features) * 0.8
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


def initialize_demo_model():
    
    print(" Initializing ML Ops Studio Demo...")
    
    init_db()
    print("✅ Database initialized")
    
    db = SessionLocal()
    
    try:
        dataset = create_sample_dataset()
        print(f"✅ Generated dataset with {len(dataset)} samples")
        
        X = dataset.drop(columns=['target'])
        y = dataset['target']
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        
        print("🔧 Training initial model...")
        model.fit(X_train, y_train)
        
        predictions = model.predict(X_test)
        accuracy = accuracy_score(y_test, predictions)
        
        print(f"✅ Model trained with accuracy: {accuracy:.4f}")
        
        model_entry = ModelRegistryManager.register_model(
            db=db,
            name="iris_classifier",
            model_obj=model,
            accuracy=accuracy,
            model_metadata="Demo model - Random Forest classifier on Iris-like dataset"
        )
        
        print(f"✅ Model registered: {model_entry.name} {model_entry.version}")
        
        monitor = ModelMonitor(model_entry.id, model_entry.version)
        
        print("📊 Generating sample metrics...")
        for i in range(10):
            sample_accuracy = accuracy + np.random.uniform(-0.05, 0.02)
            sample_latency = np.random.uniform(10, 30)
            sample_drift = np.random.uniform(0, 15)
            
            monitor.log_metrics(
                db=db,
                accuracy=sample_accuracy,
                latency=sample_latency,
                drift_score=sample_drift
            )
        
        print("✅ Sample metrics generated")
        
        print("\n" + "="*60)
        print("🎉 ML Ops Studio initialized successfully!")
        print("="*60)
        print(f"\n📦 Model: {model_entry.name}")
        print(f"📌 Version: {model_entry.version}")
        print(f"🎯 Accuracy: {accuracy:.4f}")
        print(f"🆔 Model ID: {model_entry.id}")
        print("\n🚀 Start the backend with: uvicorn main:app --reload")
        print("🌐 API will be available at: http://localhost:8000")
        print("📚 API docs at: http://localhost:8000/docs")
        print("\n")
        
    except Exception as e:
        print(f"❌ Error during initialization: {str(e)}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    initialize_demo_model()
