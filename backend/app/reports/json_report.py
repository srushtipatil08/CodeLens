import json
from typing import Dict, Any

def generate_json_report(analysis_data: Dict[str, Any]) -> str:
    """Serializes complete analysis data into standardized JSON report."""
    report_structure = {
        "report_metadata": {
            "generator": "CodeLens Software Quality & Failure Analysis Platform",
            "version": "1.0.0",
            "academic_context": "Final-Year Capstone Project: Static Analysis + ML Risk Prediction + Scalability Simulation"
        },
        "analysis_id": analysis_data.get("id"),
        "repository_name": analysis_data.get("repository_name"),
        "created_at": str(analysis_data.get("created_at")),
        "health_score": analysis_data.get("health_score"),
        "metrics_summary": {
            "total_files": analysis_data.get("total_files"),
            "total_loc": analysis_data.get("total_loc"),
            "avg_complexity": analysis_data.get("avg_complexity"),
            "max_complexity": analysis_data.get("max_complexity"),
            "critical_issues": analysis_data.get("critical_issues"),
            "high_issues": analysis_data.get("high_issues"),
            "medium_issues": analysis_data.get("medium_issues"),
            "low_issues": analysis_data.get("low_issues")
        },
        "ml_risk_summary": {
            "ml_model_used": analysis_data.get("ml_model_used"),
            "overall_predicted_risk": analysis_data.get("overall_predicted_risk"),
            "high_risk_files_count": analysis_data.get("high_risk_files_count")
        },
        "findings": analysis_data.get("findings", []),
        "files": analysis_data.get("files", []),
        "risk_predictions": analysis_data.get("risk_predictions", []),
        "failure_paths": analysis_data.get("failure_paths", []),
        "architecture_recommendations": analysis_data.get("architecture_recommendations", []),
        "scalability_simulation": analysis_data.get("scalability_simulation", {}),
        "disclaimer": (
            "CodeLens provides static analysis, predictive risk assessment and heuristic engineering guidance. "
            "Results should be reviewed by qualified developers and are not guarantees of future software failure."
        )
    }
    return json.dumps(report_structure, indent=2, default=str)
