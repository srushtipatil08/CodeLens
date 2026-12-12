import json
from pathlib import Path
from typing import Dict, Any, Tuple, Optional
import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix

from app.config import settings
from app.ml.feature_engineering import FEATURE_NAMES, FEATURE_DISPLAY_NAMES

def train_defect_model(
    dataset_path: Path,
    model_type: str = "random_forest"
) -> Dict[str, Any]:
    """
    Trains a defect prediction model on the given dataset according to academic ML best practices.
    Strictly performs preprocessing after train/test split to prevent data leakage.
    """
    if not dataset_path.exists():
        return {
            "success": False,
            "message": f"Dataset file not found at {dataset_path}",
            "sample_count": 0
        }

    try:
        df = pd.read_csv(dataset_path)
    except Exception as e:
        return {
            "success": False,
            "message": f"Failed to read CSV dataset: {e}",
            "sample_count": 0
        }

    # Ensure required target column exists
    target_col = None
    for candidate in ["defect_prone", "is_defective", "has_defect", "risk_label", "defect"]:
        if candidate in df.columns:
            target_col = candidate
            break

    if target_col is None:
        return {
            "success": False,
            "message": "Dataset lacks a recognized target column ('defect_prone', 'is_defective', or 'risk_label').",
            "sample_count": len(df)
        }

    # Check minimum samples for valid ML training
    if len(df) < 15:
        return {
            "success": False,
            "message": "Insufficient labeled data for reliable training. Minimum 15 samples required.",
            "sample_count": len(df)
        }

    # Verify all feature columns exist or fill missing with 0
    X_df = pd.DataFrame()
    for feat in FEATURE_NAMES:
        if feat in df.columns:
            X_df[feat] = pd.to_numeric(df[feat], errors="coerce").fillna(0.0)
        else:
            X_df[feat] = 0.0

    y = pd.to_numeric(df[target_col], errors="coerce").fillna(0).astype(int).values

    # Check class distribution
    unique_classes = np.unique(y)
    if len(unique_classes) < 2:
        return {
            "success": False,
            "message": "Dataset target contains only a single class. Both defect-free and defect-prone records are required.",
            "sample_count": len(df)
        }

    X = X_df.values

    # Strict featurization ordering: split BEFORE fitting scaler
    test_size = 0.25 if len(df) >= 40 else 0.20
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=42, stratify=y
    )

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Initialize requested model
    model_name = "Random Forest Classifier"
    if model_type == "logistic_regression":
        model = LogisticRegression(max_iter=1000, random_state=42, class_weight="balanced")
        model_name = "Logistic Regression"
    elif model_type == "xgboost":
        try:
            from xgboost import XGBClassifier
            model = XGBClassifier(
                n_estimators=100,
                max_depth=4,
                learning_rate=0.08,
                random_state=42,
                eval_metric="logloss"
            )
            model_name = "XGBoost Classifier"
        except ImportError:
            model = RandomForestClassifier(n_estimators=100, max_depth=6, random_state=42, class_weight="balanced")
            model_name = "Random Forest Classifier (XGBoost unavailable)"
    else:
        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=6,
            random_state=42,
            class_weight="balanced"
        )
        model_name = "Random Forest Classifier"

    # Train model
    model.fit(X_train_scaled, y_train)

    # Evaluation on held-out test set
    y_pred = model.predict(X_test_scaled)
    y_prob = model.predict_proba(X_test_scaled)[:, 1] if hasattr(model, "predict_proba") else None

    acc = round(float(accuracy_score(y_test, y_pred)), 4)
    prec = round(float(precision_score(y_test, y_pred, zero_division=0)), 4)
    rec = round(float(recall_score(y_test, y_pred, zero_division=0)), 4)
    f1 = round(float(f1_score(y_test, y_pred, zero_division=0)), 4)
    
    roc_auc = None
    if y_prob is not None and len(np.unique(y_test)) > 1:
        try:
            roc_auc = round(float(roc_auc_score(y_test, y_prob)), 4)
        except Exception:
            roc_auc = None

    cm = confusion_matrix(y_test, y_pred).tolist()

    # Feature importances
    feature_importances = {}
    if hasattr(model, "feature_importances_"):
        for name, imp in zip(FEATURE_NAMES, model.feature_importances_):
            feature_importances[name] = round(float(imp), 4)
    elif hasattr(model, "coef_"):
        for name, coef in zip(FEATURE_NAMES, model.coef_[0]):
            feature_importances[name] = round(float(abs(coef)), 4)

    # Save artifacts
    settings.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, settings.ACTIVE_MODEL_PATH)
    joblib.dump(scaler, settings.SCALER_PATH)

    metadata = {
        "model_name": model_name,
        "model_type": model_type,
        "sample_count": len(df),
        "train_samples": len(X_train),
        "test_samples": len(X_test),
        "dataset_type": "heuristic_demo",
        "label_source": "heuristic_empirical_label",
        "is_heuristic_evaluation": True,
        "disclaimer": "Metrics are evaluated on a held-out test split of a synthetic/heuristic software engineering benchmark dataset for demonstration and educational purposes. They do not claim generalization to arbitrary external production codebases.",
        "metrics": {
            "accuracy": acc,
            "precision": prec,
            "recall": rec,
            "f1_score": f1,
            "roc_auc": roc_auc,
            "confusion_matrix": cm
        },
        "feature_importances": feature_importances
    }

    settings.MODEL_METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    return {
        "success": True,
        "message": f"Successfully trained {model_name} on {len(df)} samples.",
        "model_type": model_type,
        "model_name": model_name,
        "dataset_type": metadata["dataset_type"],
        "label_source": metadata["label_source"],
        "is_heuristic_evaluation": metadata["is_heuristic_evaluation"],
        "disclaimer": metadata["disclaimer"],
        "metrics": metadata["metrics"],
        "feature_importances": feature_importances,
        "sample_count": len(df)
    }
