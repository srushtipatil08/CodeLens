import json
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
import numpy as np
import joblib

from app.config import settings
from app.ml.feature_engineering import FEATURE_NAMES, FEATURE_DISPLAY_NAMES, vector_to_numpy
from app.schemas import ShapFeatureContribution, ShapExplanationSchema

# Weights for deterministic baseline risk model when no ML model is trained
BASELINE_FEATURE_WEIGHTS = {
    "db_in_loop_count": 0.25,
    "cyclomatic_complexity": 0.20,
    "code_smell_count": 0.15,
    "max_nesting_depth": 0.10,
    "max_function_size": 0.10,
    "efferent_coupling": 0.08,
    "exception_count": 0.04,
    "io_call_count": 0.04,
    "loc": 0.04
}

BASELINE_THRESHOLDS = {
    "db_in_loop_count": 1.0,
    "cyclomatic_complexity": 12.0,
    "code_smell_count": 3.0,
    "max_nesting_depth": 4.0,
    "max_function_size": 60.0,
    "efferent_coupling": 5.0,
    "exception_count": 4.0,
    "io_call_count": 5.0,
    "loc": 200.0
}

class DefectRiskPredictor:
    """
    ML Defect Risk Predictor with SHAP explainability.
    Supports Random Forest, Logistic Regression, XGBoost, and a transparent deterministic baseline.
    """
    def __init__(self, force_baseline: bool = False):
        self.model = None
        self.scaler = None
        self.metadata = {}
        self.explainer = None
        self.force_baseline = force_baseline
        if not force_baseline:
            self._load_model_if_available()

    def _load_model_if_available(self):
        if settings.ACTIVE_MODEL_PATH.exists() and settings.SCALER_PATH.exists():
            try:
                self.model = joblib.load(settings.ACTIVE_MODEL_PATH)
                self.scaler = joblib.load(settings.SCALER_PATH)
                if settings.MODEL_METADATA_PATH.exists():
                    self.metadata = json.loads(settings.MODEL_METADATA_PATH.read_text(encoding="utf-8"))
                else:
                    self.metadata = {"model_name": type(self.model).__name__}
                
                # Attempt to initialize SHAP explainer
                self._init_shap()
            except Exception as e:
                self.model = None
                self.scaler = None

    def _init_shap(self):
        try:
            import shap
            if hasattr(self.model, "predict_proba"):
                # Use TreeExplainer for tree-based models, LinearExplainer or KernelExplainer otherwise
                model_type = type(self.model).__name__.lower()
                if "forest" in model_type or "tree" in model_type or "xgb" in model_type:
                    self.explainer = shap.TreeExplainer(self.model)
                else:
                    self.explainer = None
        except Exception:
            self.explainer = None

    def predict(self, feature_dict: Dict[str, float]) -> Dict[str, Any]:
        """Predicts defect-risk score and computes SHAP explanations."""
        if not self.force_baseline and self.model is not None and self.scaler is not None:
            return self._predict_ml(feature_dict)
        else:
            return self._predict_baseline(feature_dict)

    def _predict_ml(self, feature_dict: Dict[str, float]) -> Dict[str, Any]:
        raw_vec = vector_to_numpy(feature_dict).reshape(1, -1)
        scaled_vec = self.scaler.transform(raw_vec)

        # Get probability of class 1 (defect-prone)
        probs = self.model.predict_proba(scaled_vec)[0]
        risk_score = round(float(probs[1]), 4)
        confidence = round(float(max(probs)), 2)

        risk_cat = self._categorize_risk(risk_score)
        shap_explanation = self._compute_shap_explanation(scaled_vec, raw_vec[0], risk_score)

        return {
            "risk_score": risk_score,
            "risk_category": risk_cat,
            "model_name": self.metadata.get("model_name", type(self.model).__name__),
            "dataset_type": self.metadata.get("dataset_type", "heuristic_demo"),
            "label_source": self.metadata.get("label_source", "heuristic_empirical_label"),
            "is_heuristic_evaluation": self.metadata.get("is_heuristic_evaluation", True),
            "confidence": confidence,
            "shap_explanation": shap_explanation,
            "disclaimer": "ML defect-risk prediction trained on heuristic benchmark dataset. Results represent risk estimates rather than guaranteed software faults."
        }

    def _predict_baseline(self, feature_dict: Dict[str, float]) -> Dict[str, Any]:
        """Deterministic baseline risk model when custom ML model is not yet trained."""
        score_acc = 0.0
        contributions: List[ShapFeatureContribution] = []

        for feat, weight in BASELINE_FEATURE_WEIGHTS.items():
            val = feature_dict.get(feat, 0.0)
            thresh = BASELINE_THRESHOLDS.get(feat, 1.0)
            
            # Ratio above threshold
            ratio = min(val / thresh, 3.0)
            feat_contrib = round(weight * (ratio - 1.0) * 0.5, 4) if ratio > 1.0 else round(-weight * 0.2, 4)
            
            impact = "INCREASES_RISK" if feat_contrib > 0.01 else ("REDUCES_RISK" if feat_contrib < -0.01 else "NEUTRAL")
            desc = f"{FEATURE_DISPLAY_NAMES.get(feat, feat)} is {val} (baseline threshold: {thresh})"
            
            contributions.append(ShapFeatureContribution(
                feature=feat,
                display_name=FEATURE_DISPLAY_NAMES.get(feat, feat),
                feature_value=val,
                contribution=abs(feat_contrib),
                impact=impact,
                explanation=desc
            ))
            
            if ratio > 1.0:
                score_acc += weight * min(ratio, 2.5)

        # Base risk normalized
        risk_score = round(min(max(score_acc, 0.05), 0.98), 4)
        risk_cat = self._categorize_risk(risk_score)

        # Split into positive and negative
        pos = [c for c in contributions if c.impact == "INCREASES_RISK"]
        neg = [c for c in contributions if c.impact == "REDUCES_RISK"]
        pos.sort(key=lambda x: x.contribution, reverse=True)
        neg.sort(key=lambda x: x.contribution, reverse=True)

        summary_parts = []
        if pos:
            top_pos = [f"{p.display_name} (+{p.contribution})" for p in pos[:2]]
            summary_parts.append(f"Risk elevated primarily by {', '.join(top_pos)}.")
        else:
            summary_parts.append("Metrics are within healthy baseline parameters.")

        summary_text = " ".join(summary_parts)

        return {
            "risk_score": risk_score,
            "risk_category": risk_cat,
            "model_name": "Baseline Heuristic Model (ML Model Not Trained)",
            "dataset_type": "heuristic_demo",
            "label_source": "heuristic_empirical_label",
            "is_heuristic_evaluation": True,
            "confidence": 0.85,
            "shap_explanation": {
                "base_value": 0.25,
                "prediction": risk_score,
                "is_fallback": True,
                "top_positive": [p.dict() for p in pos[:4]],
                "top_negative": [n.dict() for n in neg[:4]],
                "summary_text": summary_text
            },
            "disclaimer": "Heuristic baseline risk estimate based on structural rule thresholds. Not an independently validated production defect predictor."
        }

    def _compute_shap_explanation(self, scaled_vec: np.ndarray, raw_vec: np.ndarray, risk_score: float) -> Dict[str, Any]:
        """Calculates SHAP values or falls back to feature contribution."""
        if self.explainer is not None:
            try:
                shap_values = self.explainer.shap_values(scaled_vec)
                # TreeExplainer for binary classification returns array of shape [1, n_features, 2] or list of 2 arrays
                if isinstance(shap_values, list):
                    vals = shap_values[1][0]
                elif len(shap_values.shape) == 3:
                    vals = shap_values[0, :, 1]
                else:
                    vals = shap_values[0]

                base_val = getattr(self.explainer, "expected_value", 0.5)
                if isinstance(base_val, (list, np.ndarray)):
                    base_val = float(base_val[1]) if len(base_val) > 1 else float(base_val[0])
                else:
                    base_val = float(base_val)

                pos_contribs = []
                neg_contribs = []

                for idx, name in enumerate(FEATURE_NAMES):
                    c_val = round(float(vals[idx]), 4)
                    raw_v = float(raw_vec[idx])
                    disp_name = FEATURE_DISPLAY_NAMES.get(name, name)
                    
                    if c_val > 0.001:
                        pos_contribs.append(ShapFeatureContribution(
                            feature=name,
                            display_name=disp_name,
                            feature_value=raw_v,
                            contribution=c_val,
                            impact="INCREASES_RISK",
                            explanation=f"{disp_name} of {raw_v:.1f} increased predicted risk by +{c_val:.3f}"
                        ))
                    elif c_val < -0.001:
                        neg_contribs.append(ShapFeatureContribution(
                            feature=name,
                            display_name=disp_name,
                            feature_value=raw_v,
                            contribution=abs(c_val),
                            impact="REDUCES_RISK",
                            explanation=f"{disp_name} of {raw_v:.1f} mitigated risk by -{abs(c_val):.3f}"
                        ))

                pos_contribs.sort(key=lambda x: x.contribution, reverse=True)
                neg_contribs.sort(key=lambda x: x.contribution, reverse=True)

                summary = (
                    f"SHAP TreeExplainer attributes risk primarily to "
                    f"{pos_contribs[0].display_name if pos_contribs else 'baseline variance'}."
                )

                return {
                    "base_value": round(base_val, 4),
                    "prediction": risk_score,
                    "is_fallback": False,
                    "top_positive": [p.dict() for p in pos_contribs[:4]],
                    "top_negative": [n.dict() for n in neg_contribs[:4]],
                    "summary_text": summary
                }
            except Exception:
                pass

        # Transparent fallback if SHAP fails or is unavailable
        return self._compute_fallback_contribution(scaled_vec[0], raw_vec, risk_score)

    def _compute_fallback_contribution(self, scaled_vec: np.ndarray, raw_vec: np.ndarray, risk_score: float) -> Dict[str, Any]:
        """Transparent feature contribution fallback with explicit disclosure."""
        pos_contribs = []
        neg_contribs = []
        
        # Approximate contribution from scaled feature distance from 0
        for idx, name in enumerate(FEATURE_NAMES):
            s_val = scaled_vec[idx]
            raw_v = float(raw_vec[idx])
            disp = FEATURE_DISPLAY_NAMES.get(name, name)
            
            if s_val > 0.5:
                magnitude = round(float(min(s_val * 0.08, 0.4)), 4)
                pos_contribs.append(ShapFeatureContribution(
                    feature=name,
                    display_name=disp,
                    feature_value=raw_v,
                    contribution=magnitude,
                    impact="INCREASES_RISK",
                    explanation=f"{disp} is elevated ({raw_v:.1f}), increasing risk."
                ))
            elif s_val < -0.2:
                magnitude = round(float(min(abs(s_val) * 0.05, 0.2)), 4)
                neg_contribs.append(ShapFeatureContribution(
                    feature=name,
                    display_name=disp,
                    feature_value=raw_v,
                    contribution=magnitude,
                    impact="REDUCES_RISK",
                    explanation=f"{disp} is within low baseline range ({raw_v:.1f})."
                ))

        pos_contribs.sort(key=lambda x: x.contribution, reverse=True)
        neg_contribs.sort(key=lambda x: x.contribution, reverse=True)

        return {
            "base_value": 0.35,
            "prediction": risk_score,
            "is_fallback": True,
            "top_positive": [p.dict() for p in pos_contribs[:4]],
            "top_negative": [n.dict() for n in neg_contribs[:4]],
            "summary_text": "Feature contribution calculated via standardized z-score deviation (SHAP fallback)."
        }

    def _categorize_risk(self, risk_score: float) -> str:
        if risk_score < 0.30:
            return "LOW"
        elif risk_score < 0.60:
            return "MEDIUM"
        elif risk_score < 0.85:
            return "HIGH"
        else:
            return "CRITICAL"
