import pytest
from app.ml.predictor import DefectRiskPredictor
from app.ml.feature_engineering import FEATURE_NAMES

def test_baseline_predictor():
    """Tests deterministic heuristic baseline predictor when ML model is inactive."""
    predictor = DefectRiskPredictor(force_baseline=True)
    
    # Healthy features
    clean_features = {k: 1.0 for k in FEATURE_NAMES}
    clean_features["cyclomatic_complexity"] = 2.0
    clean_features["db_in_loop_count"] = 0.0
    clean_features["code_smell_count"] = 0.0
    clean_features["max_nesting_depth"] = 1.0
    
    clean_res = predictor.predict(clean_features)
    assert clean_res["risk_score"] < 0.40
    assert clean_res["risk_category"] in ("LOW", "MEDIUM")
    assert "shap_explanation" in clean_res
    assert clean_res.get("is_heuristic_evaluation") is True

    # High risk features
    risky_features = {k: 5.0 for k in FEATURE_NAMES}
    risky_features["cyclomatic_complexity"] = 25.0
    risky_features["db_in_loop_count"] = 4.0
    risky_features["code_smell_count"] = 8.0
    risky_features["max_nesting_depth"] = 6.0
    risky_features["loc"] = 250.0
    risky_features["lloc"] = 200.0
    risky_features["max_function_size"] = 90.0
    
    risky_res = predictor.predict(risky_features)
    assert risky_res["risk_score"] >= 0.60
    assert risky_res["risk_category"] in ("HIGH", "CRITICAL")

def test_ml_predictor_with_shap():
    """Tests ML predictor (or baseline fallback) with feature attributions."""
    predictor = DefectRiskPredictor()

    risky_features = {k: 5.0 for k in FEATURE_NAMES}
    risky_features["cyclomatic_complexity"] = 25.0
    risky_features["db_in_loop_count"] = 4.0
    risky_features["code_smell_count"] = 8.0
    risky_features["max_nesting_depth"] = 6.0
    risky_features["loc"] = 250.0
    risky_features["lloc"] = 200.0
    risky_features["max_function_size"] = 90.0

    res = predictor.predict(risky_features)
    assert res["risk_score"] >= 0.60
    assert res["risk_category"] in ("HIGH", "CRITICAL")
    assert "shap_explanation" in res
    assert "disclaimer" in res
