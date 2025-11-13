import pandas as pd
import numpy as np
from typing import Tuple, Dict
from utils.logger import log_event

try:
    from evidently.report import Report
    from evidently.metric_preset import DataDriftPreset
    from evidently.metrics import DatasetDriftMetric
    EVIDENTLY_AVAILABLE = True
except ImportError:
    EVIDENTLY_AVAILABLE = False


class DriftDetector:
    """
    Detects data drift using Evidently AI
    """
    
    def __init__(self, reference_data: pd.DataFrame):
        """
        Initialize with reference dataset (training data)
        """
        self.reference_data = reference_data
    
    def detect_drift(self, current_data: pd.DataFrame) -> Tuple[bool, float, Dict]:
        """
        Compare current data against reference data
        Returns: (has_drift, drift_score, drift_details)
        """
        if not EVIDENTLY_AVAILABLE:
            log_event("DRIFT_CHECK", "Evidently not available, using simple drift detection")
            drift_score = self.calculate_simple_drift(self.reference_data, current_data)
            drift_detected = drift_score > 20
            drift_details = {
                'drift_detected': drift_detected,
                'drift_score': drift_score,
                'method': 'simple_statistical'
            }
            return drift_detected, drift_score, drift_details
        
        try:
            report = Report(metrics=[
                DataDriftPreset(),
                DatasetDriftMetric()
            ])
            
            report.run(
                reference_data=self.reference_data,
                current_data=current_data
            )
            
            result = report.as_dict()
            
            dataset_drift = result['metrics'][1]['result']
            drift_detected = dataset_drift.get('dataset_drift', False)
            drift_share = dataset_drift.get('drift_share', 0.0)
            
            drift_score = drift_share * 100
            
            drift_details = {
                'drift_detected': drift_detected,
                'drift_share': drift_share,
                'drift_score': drift_score,
                'number_of_drifted_columns': dataset_drift.get('number_of_drifted_columns', 0),
                'total_columns': len(current_data.columns)
            }
            
            log_event(
                "DRIFT_CHECK",
                f"Drift detected: {drift_detected}, Score: {drift_score:.2f}%"
            )
            
            return drift_detected, drift_score, drift_details
            
        except Exception as e:
            log_event("DRIFT_ERROR", f"Error detecting drift: {str(e)}", "error")
            drift_score = self.calculate_simple_drift(self.reference_data, current_data)
            return drift_score > 20, drift_score, {'method': 'fallback'}
    
    @staticmethod
    def calculate_simple_drift(reference_data: pd.DataFrame, current_data: pd.DataFrame) -> float:
        """
        Simple statistical drift calculation as fallback
        Compares mean and std deviation of numerical columns
        """
        drift_scores = []
        
        for col in reference_data.select_dtypes(include=[np.number]).columns:
            if col in current_data.columns:
                ref_mean = reference_data[col].mean()
                ref_std = reference_data[col].std()
                curr_mean = current_data[col].mean()
                curr_std = current_data[col].std()
                
                if ref_std > 0:
                    mean_drift = abs(ref_mean - curr_mean) / ref_std
                    std_drift = abs(ref_std - curr_std) / ref_std if ref_std > 0 else 0
                    drift_scores.append((mean_drift + std_drift) / 2)
        
        return np.mean(drift_scores) * 100 if drift_scores else 0.0
