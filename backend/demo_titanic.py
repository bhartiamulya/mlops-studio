"""
Complete LinkedIn Demo - Titanic Survival Prediction
This script demonstrates the full ML Ops workflow with a real dataset
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import LabelEncoder
import pickle
import requests
import time

print("=" * 70)
print("ML OPS STUDIO - TITANIC SURVIVAL PREDICTION DEMO")
print("=" * 70)

print("\nStep 1: Loading Titanic Dataset...")
url = "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv"
df = pd.read_csv(url)
print(f"[OK] Dataset loaded: {len(df)} passengers")

print("\nStep 2: Preprocessing data...")
df_clean = df[['Pclass', 'Sex', 'Age', 'SibSp', 'Parch', 'Fare', 'Survived']].copy()
df_clean['Age'].fillna(df_clean['Age'].median(), inplace=True)
df_clean['Fare'].fillna(df_clean['Fare'].median(), inplace=True)

le = LabelEncoder()
df_clean['Sex'] = le.fit_transform(df_clean['Sex'])

df_clean = df_clean.dropna()
print(f"[OK] Cleaned dataset: {len(df_clean)} records")
print(f"   Features: {list(df_clean.columns[:-1])}")

print("\nStep 3: Splitting data...")
X = df_clean.drop(columns=['Survived'])
y = df_clean['Survived']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
print(f"[OK] Training set: {len(X_train)} samples")
print(f"[OK] Test set: {len(X_test)} samples")


print("\nStep 4: Training Random Forest model...")
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=10,
    random_state=42,
    n_jobs=-1
)
model.fit(X_train, y_train)
print("[OK] Model trained successfully!")

print("\nStep 5: Evaluating model...")
predictions = model.predict(X_test)
accuracy = accuracy_score(y_test, predictions)
print(f"[OK] Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
print("\nClassification Report:")
print(classification_report(y_test, predictions, target_names=['Did not survive', 'Survived']))


print("\nStep 6: Saving model...")
model_filename = 'titanic_survival_model.pkl'
with open(model_filename, 'wb') as f:
    pickle.dump(model, f)
print(f"[OK] Model saved as {model_filename}")


print("\nStep 7: Uploading to ML Ops Studio...")
try:
    with open(model_filename, 'rb') as f:
        files = {'file': (model_filename, f, 'application/octet-stream')}
        data = {
            'name': 'titanic_survival_predictor',
            'accuracy': str(accuracy)
        }
        response = requests.post(
            'http://localhost:8000/api/models/upload',
            files=files,
            data=data,
            timeout=10
        )
    
    if response.status_code == 200:
        result = response.json()
        print(f"[OK] Model uploaded successfully!")
        print(f"   Model ID: {result['model_id']}")
        print(f"   Version: {result['version']}")
        print(f"   Message: {result['message']}")
        model_id = result['model_id']
    else:
        print(f"[ERROR] Upload failed: {response.text}")
        model_id = None
        
except Exception as e:
    print(f"[WARNING] Could not upload to ML Ops Studio: {str(e)}")
    print("   Make sure the backend is running on http://localhost:8000")
    model_id = None

if model_id:
    print("\nStep 8: Generating sample metrics...")
    for i in range(5):
        
        sample_accuracy = accuracy + np.random.uniform(-0.05, 0.02)
        sample_latency = np.random.uniform(15, 35)
        sample_drift = np.random.uniform(0, 15)
        
        try:
            metric_data = {
                'model_id': model_id,
                'model_version': result['version'],
                'accuracy': sample_accuracy,
                'latency': sample_latency,
                'drift_score': sample_drift
            }
            requests.post('http://localhost:8000/api/metrics/', json=metric_data, timeout=5)
            print(f"   [OK] Metric {i+1}/5 logged")
            time.sleep(0.5)
        except:
            pass
    
    print("[OK] Sample metrics generated!")

print("\n" + "=" * 70)
print("\n[SUCCESS] DEMO COMPLETE!")
print("=" * 70)
print("\nNext Steps:")
print("1. Open http://localhost:3000 to see the dashboard")
print("2. Click on 'titanic_survival_predictor' model card")
print("3. View real-time metrics and charts")
print("4. Try 'Simulate Drift' to test auto-healing")
print("5. Check the Logs page for retraining events")
print("\nPerfect for LinkedIn showcase!")
print("=" * 70)
