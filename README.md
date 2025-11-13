# ML Ops Studio: Self-Healing Model Deployment Platform

A local machine learning operations platform that monitors deployed models and automatically retrains them when performance degrades. Built to demonstrate core ML Ops concepts without requiring Docker or cloud infrastructure.

## What It Does

- **Monitors Models**: Tracks accuracy, latency, and data drift in real-time
- **Detects Issues**: Identifies when model performance drops below acceptable thresholds
- **Auto-Retrains**: Automatically generates new model versions when problems are detected
- **Version Control**: Maintains complete history of all model versions
- **Audit Logs**: Records every retraining event with trigger reasons and accuracy changes

## How It Works

The platform monitors deployed models continuously. When accuracy drops below 70% or data drift exceeds 25%, it automatically:
1. Triggers a retraining process
2. Trains a new model version
3. Deploys the new version
4. Deprecates the old version
5. Logs the entire process

Tested with a Titanic survival prediction model (81.56% accuracy).

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - ORM for database management
- **SQLite** - Lightweight database
- **scikit-learn** - ML model training
- **Evidently AI** - Drift detection
- **APScheduler** - Background job scheduling

### Frontend
- **React 18** - UI framework
- **TailwindCSS** - Styling
- **Recharts** - Data visualization
- **React Query** - State management and data fetching
- **Lucide React** - Icon library
- **Vite** - Build tool

## Project Structure

```
mlops-studio/
├── backend/
│   ├── api/
│   │   ├── models.py          # Model CRUD endpoints
│   │   ├── metrics.py         # Metrics tracking endpoints
│   │   └── auto_fix.py        # Auto-healing endpoints
│   ├── core/
│   │   ├── registry.py        # Model registration logic
│   │   ├── monitor.py         # Performance monitoring
│   │   ├── drift_detector.py  # Drift detection
│   │   └── retrain.py         # Auto-retraining logic
│   ├── utils/
│   │   ├── database.py        # Database models
│   │   └── logger.py          # Logging utilities
│   ├── data/
│   │   └── sample_data.csv    # Sample dataset
│   ├── models/                # Stored model files
│   ├── logs/                  # Application logs
│   ├── main.py                # FastAPI application
│   ├── init_demo.py           # Demo initialization script
│   └── requirements.txt       # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Layout.jsx
│   │   │   ├── ModelCard.jsx
│   │   │   └── MetricsChart.jsx
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── ModelDetails.jsx
│   │   │   └── Logs.jsx
│   │   ├── api/
│   │   │   └── client.js      # API client
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
└── README.md

## What You Can Do

### Dashboard
- See all deployed models with health status (green/yellow/red)
- View system metrics and average accuracy
- Click on models to see details

### Model Details
- View accuracy, latency, and drift charts
- Manually trigger retraining
- Simulate drift to test auto-healing
- See complete model information

### Logs
- View all retraining events
- See what triggered each retrain
- Track accuracy changes between versions


