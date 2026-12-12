#!/usr/bin/env python3
"""
CodeLens Model Training CLI Script.
Trains Random Forest, Logistic Regression, or XGBoost on defect datasets.
"""
import sys
import json
import argparse
from pathlib import Path

# Add backend to sys.path
backend_dir = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(backend_dir))

from app.ml.train import train_defect_model
from app.services.dataset_service import DatasetService

def main():
    parser = argparse.ArgumentParser(description="Train CodeLens defect risk ML predictor.")
    parser.add_argument("--dataset", default=None, help="Path to CSV dataset. Defaults to reference dataset.")
    parser.add_argument("--model-type", default="random_forest", choices=["random_forest", "logistic_regression", "xgboost"], help="ML algorithm.")
    args = parser.parse_args()

    if args.dataset:
        dataset_path = Path(args.dataset)
    else:
        dataset_path = DatasetService.ensure_reference_dataset()

    print(f"[*] Training {args.model_type} on dataset: {dataset_path}...")
    res = train_defect_model(dataset_path, model_type=args.model_type)

    if not res.get("success"):
        print(f"[-] Training failed: {res.get('message')}")
        sys.exit(1)

    print(f"[+] {res['message']}")
    print("[*] Held-Out Test Evaluation Metrics:")
    print(json.dumps(res["metrics"], indent=2))
    print("[*] Top Feature Importances:")
    sorted_fi = sorted(res["feature_importances"].items(), key=lambda x: x[1], reverse=True)
    for feat, val in sorted_fi[:7]:
        print(f"    - {feat}: {val:.4f}")

if __name__ == "__main__":
    main()
