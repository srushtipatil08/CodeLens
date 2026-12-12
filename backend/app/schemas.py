from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field

class FindingSchema(BaseModel):
    id: str
    file_path: str
    line: int
    col: int = 1
    end_line: Optional[int] = None
    category: str
    severity: str
    title: str
    description: str
    technical_explanation: str
    evidence: Optional[str] = None
    recommendation: str
    tool_source: str = "ast"

    class Config:
        from_attributes = True

class FileRecordSchema(BaseModel):
    id: str
    file_path: str
    loc: int
    lloc: int
    cyclomatic_complexity: float
    max_nesting_depth: int
    function_count: int
    class_count: int
    import_count: int
    efferent_coupling: int
    afferent_coupling: int
    maintainability_index: float
    risk_score: float
    risk_category: str

    class Config:
        from_attributes = True

class FileDetailSchema(FileRecordSchema):
    source_code: Optional[str] = None
    findings: List[FindingSchema] = []

class ShapFeatureContribution(BaseModel):
    feature: str
    display_name: str
    feature_value: float
    contribution: float
    impact: str  # INCREASES_RISK, REDUCES_RISK, NEUTRAL
    explanation: str

class ShapExplanationSchema(BaseModel):
    base_value: float = 0.5
    prediction: float
    is_fallback: bool = False
    top_positive: List[ShapFeatureContribution] = []
    top_negative: List[ShapFeatureContribution] = []
    summary_text: str

class RiskPredictionSchema(BaseModel):
    id: str
    file_path: str
    risk_score: float
    risk_category: str
    model_name: str
    confidence: float
    shap_explanation: Optional[Dict[str, Any]] = None
    dataset_type: Optional[str] = "heuristic_demo"
    label_source: Optional[str] = "heuristic_empirical_label"
    is_heuristic_evaluation: Optional[bool] = True
    disclaimer: Optional[str] = "ML defect-risk prediction trained on heuristic benchmark dataset."

    class Config:
        from_attributes = True

class ReactFlowNode(BaseModel):
    id: str
    type: Optional[str] = "default"
    data: Dict[str, Any]
    position: Dict[str, float]

class ReactFlowEdge(BaseModel):
    id: str
    source: str
    target: str
    label: Optional[str] = None
    animated: Optional[bool] = False
    style: Optional[Dict[str, Any]] = None

class FailurePathSchema(BaseModel):
    id: str
    title: str
    description: str
    trigger_component: str
    bottleneck_type: str
    risk_level: str
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]

    class Config:
        from_attributes = True

class ArchitectureRecommendationSchema(BaseModel):
    id: str
    title: str
    pattern_detected: str
    why_it_matters: str
    engineering_principle: str
    recommendation_text: str
    current_graph: Dict[str, Any]
    proposed_graph: Dict[str, Any]

    class Config:
        from_attributes = True

class WorkloadScenarioResult(BaseModel):
    request_count: int
    estimated_db_operations: int
    estimated_io_operations: int
    latency_risk_score: float
    risk_tier: str
    projected_degradation: str
    bottlenecks: List[str]
    notes: str

class ScalabilitySimulationResponse(BaseModel):
    scenarios: List[WorkloadScenarioResult]
    primary_bottleneck: str
    recommendation_summary: str
    is_heuristic_simulation: bool = True

class AnalysisSummarySchema(BaseModel):
    id: str
    repository_name: str
    created_at: datetime
    status: str
    total_files: int
    total_loc: int
    health_score: float
    critical_issues: int
    high_issues: int
    medium_issues: int
    low_issues: int
    avg_complexity: float
    max_complexity: float
    avg_maintainability_index: float
    ml_model_used: str
    overall_predicted_risk: str
    high_risk_files_count: int

    class Config:
        from_attributes = True

class AnalysisDetailSchema(AnalysisSummarySchema):
    files: List[FileRecordSchema] = []
    findings: List[FindingSchema] = []
    risk_predictions: List[RiskPredictionSchema] = []
    failure_paths: List[FailurePathSchema] = []
    architecture_recommendations: List[ArchitectureRecommendationSchema] = []

class LocalAnalyzeRequest(BaseModel):
    directory_path: str

class MLTrainRequest(BaseModel):
    model_type: str = "random_forest"  # random_forest, logistic_regression, xgboost
    dataset_file: Optional[str] = "software_defect_dataset.csv"

class MLTrainResponse(BaseModel):
    success: bool
    message: str
    model_type: str
    model_name: Optional[str] = None
    dataset_type: Optional[str] = "heuristic_demo"
    label_source: Optional[str] = "heuristic_empirical_label"
    is_heuristic_evaluation: Optional[bool] = True
    disclaimer: Optional[str] = None
    metrics: Dict[str, Any]
    feature_importances: Dict[str, float]
    sample_count: int

class DatasetBuildResponse(BaseModel):
    success: bool
    message: str
    records_count: int
    file_path: str
    feature_columns: List[str]
