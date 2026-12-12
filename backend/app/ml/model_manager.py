import json
from typing import Dict, Any
from app.config import settings
from app.ml.predictor import DefectRiskPredictor

_global_predictor = None

def get_predictor() -> DefectRiskPredictor:
    global _global_predictor
    if _global_predictor is None:
        _global_predictor = DefectRiskPredictor()
    return _global_predictor

def reload_predictor():
    global _global_predictor
    _global_predictor = DefectRiskPredictor()

def get_model_status() -> Dict[str, Any]:
    """Returns current active ML model status, metadata, and validation metrics."""
    has_model = settings.ACTIVE_MODEL_PATH.exists() and settings.SCALER_PATH.exists()
    
    if not has_model:
        return {
            "model_trained": False,
            "model_name": "Baseline Heuristic Model",
            "model_type": "deterministic_heuristic",
            "status_message": "Custom ML model has not yet been trained. Deterministic code quality baseline is active.",
            "dataset_type": "baseline_rule_based",
            "label_source": "deterministic_heuristics",
            "is_heuristic_evaluation": True,
            "disclaimer": "Baseline deterministic rule model is active. Metric thresholds are derived from empirical software engineering literature.",
            "metrics": None,
            "feature_importances": None
        }

    try:
        metadata = {}
        if settings.MODEL_METADATA_PATH.exists():
            metadata = json.loads(settings.MODEL_METADATA_PATH.read_text(encoding="utf-8"))

        return {
            "model_trained": True,
            "model_name": metadata.get("model_name", "Trained ML Model"),
            "model_type": metadata.get("model_type", "unknown"),
            "status_message": f"Active {metadata.get('model_name')} trained on {metadata.get('sample_count', 0)} benchmark corpus records.",
            "dataset_type": metadata.get("dataset_type", "heuristic_demo"),
            "label_source": metadata.get("label_source", "heuristic_empirical_label"),
            "is_heuristic_evaluation": metadata.get("is_heuristic_evaluation", True),
            "disclaimer": metadata.get(
                "disclaimer",
                "Evaluation metrics are measured on a synthetic/heuristic software engineering reference dataset for demonstration and educational purposes."
            ),
            "metrics": metadata.get("metrics"),
            "feature_importances": metadata.get("feature_importances")
        }
    except Exception as e:
        return {
            "model_trained": False,
            "model_name": "Baseline Heuristic Model",
            "model_type": "fallback",
            "status_message": f"Error loading model metadata: {e}",
            "dataset_type": "baseline_rule_based",
            "label_source": "deterministic_heuristics",
            "is_heuristic_evaluation": True,
            "disclaimer": "Fallback deterministic rules active due to metadata loading error.",
            "metrics": None,
            "feature_importances": None
        }
