import io
import json
from pathlib import Path
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, Depends, UploadFile, File, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, JSONResponse, StreamingResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db, init_db
from app.models import Analysis, FileRecord, Finding, RiskPrediction, FailurePath, ArchitectureRecommendation
from app.schemas import (
    AnalysisSummarySchema, AnalysisDetailSchema, FindingSchema,
    FileRecordSchema, FileDetailSchema, RiskPredictionSchema,
    FailurePathSchema, ArchitectureRecommendationSchema,
    LocalAnalyzeRequest, MLTrainRequest, MLTrainResponse,
    DatasetBuildResponse, ScalabilitySimulationResponse
)
from app.services.repository_service import RepositoryService
from app.services.analysis_service import AnalysisService
from app.services.dataset_service import DatasetService
from app.ml.train import train_defect_model
from app.ml.model_manager import get_model_status, reload_predictor
from app.scalability.analyzer import simulate_scalability_workloads
from app.analyzer.ast_parser import parse_python_file
from app.analyzer.complexity import analyze_file_complexity
from app.reports.pdf_report import generate_pdf_report
from app.reports.json_report import generate_json_report

app = FastAPI(
    title="CodeLens API",
    description="Intelligent Code Quality, Failure Analysis and Scalability Advisor Backend",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database tables
init_db()

@app.on_event("startup")
def on_startup():
    init_db()
    # Ensure reference dataset is initialized
    DatasetService.ensure_reference_dataset()

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "CodeLens Engine",
        "version": "1.0.0",
        "database": "connected"
    }

# ==========================================
# ANALYSIS ENDPOINTS
# ==========================================

@app.post("/api/analyze/upload", response_model=AnalysisSummarySchema)
def analyze_zip_upload(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload and analyze a Python repository compressed as a ZIP archive."""
    if not file.filename.lower().endswith(".zip"):
        raise HTTPException(status_code=400, detail="Only .zip archives are supported.")

    extract_dir, repo_name = RepositoryService.extract_zip_safely(file)
    try:
        analysis = AnalysisService.run_repository_analysis(extract_dir, repo_name, db)
        return analysis
    finally:
        RepositoryService.cleanup_directory(extract_dir)

@app.post("/api/analyze/local", response_model=AnalysisSummarySchema)
def analyze_local_directory(req: LocalAnalyzeRequest, db: Session = Depends(get_db)):
    """Analyze a local Python repository folder directly."""
    target_path = Path(req.directory_path)
    if not target_path.exists() or not target_path.is_dir():
        raise HTTPException(status_code=404, detail=f"Directory '{req.directory_path}' does not exist.")

    analysis = AnalysisService.run_repository_analysis(target_path, target_path.name, db)
    return analysis

@app.post("/api/analyze/demo", response_model=AnalysisSummarySchema)
def analyze_demo_repository(db: Session = Depends(get_db)):
    """One-click analysis of the included realistic demo e-commerce service."""
    demo_dir = settings.DEMO_REPOS_DIR / "demo_ecommerce_service"
    if not demo_dir.exists():
        raise HTTPException(status_code=404, detail="Demo repository directory not found.")

    analysis = AnalysisService.run_repository_analysis(demo_dir, "Demo E-Commerce Service", db)
    return analysis

@app.get("/api/history", response_model=List[AnalysisSummarySchema])
def get_analysis_history(db: Session = Depends(get_db)):
    """Retrieves all past repository analyses sorted chronologically."""
    analyses = db.query(Analysis).order_by(Analysis.created_at.desc()).all()
    return analyses

@app.get("/api/analysis/{analysis_id}", response_model=AnalysisDetailSchema)
def get_analysis_details(analysis_id: str, db: Session = Depends(get_db)):
    """Retrieves full analysis report including summary, files, and findings."""
    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return analysis

@app.get("/api/analysis/{analysis_id}/findings", response_model=List[FindingSchema])
def get_analysis_findings(
    analysis_id: str,
    severity: Optional[str] = None,
    category: Optional[str] = None,
    file_path: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Retrieves prioritized findings with optional filtering by severity, category, and file."""
    query = db.query(Finding).filter(Finding.analysis_id == analysis_id)
    if severity:
        query = query.filter(Finding.severity == severity.upper())
    if category:
        query = query.filter(Finding.category == category.lower())
    if file_path:
        query = query.filter(Finding.file_path.ilike(f"%{file_path}%"))
        
    return query.order_by(Finding.severity, Finding.file_path, Finding.line).all()

@app.get("/api/analysis/{analysis_id}/files", response_model=List[FileRecordSchema])
def get_analysis_files(analysis_id: str, db: Session = Depends(get_db)):
    """Retrieves list of analyzed files with structural metrics."""
    files = db.query(FileRecord).filter(FileRecord.analysis_id == analysis_id).all()
    return files

@app.get("/api/analysis/{analysis_id}/files/{file_id}", response_model=FileDetailSchema)
def get_file_content_and_markers(analysis_id: str, file_id: str, db: Session = Depends(get_db)):
    """Retrieves source code and line-level findings markers for Monaco Editor."""
    file_rec = db.query(FileRecord).filter(
        FileRecord.analysis_id == analysis_id,
        FileRecord.id == file_id
    ).first()
    if not file_rec:
        raise HTTPException(status_code=404, detail="File record not found.")

    findings = db.query(Finding).filter(
        Finding.analysis_id == analysis_id,
        Finding.file_path == file_rec.file_path
    ).all()

    return {
        "id": file_rec.id,
        "file_path": file_rec.file_path,
        "loc": file_rec.loc,
        "lloc": file_rec.lloc,
        "cyclomatic_complexity": file_rec.cyclomatic_complexity,
        "max_nesting_depth": file_rec.max_nesting_depth,
        "function_count": file_rec.function_count,
        "class_count": file_rec.class_count,
        "import_count": file_rec.import_count,
        "efferent_coupling": file_rec.efferent_coupling,
        "afferent_coupling": file_rec.afferent_coupling,
        "maintainability_index": file_rec.maintainability_index,
        "risk_score": file_rec.risk_score,
        "risk_category": file_rec.risk_category,
        "source_code": file_rec.source_code or "# No source content available",
        "findings": findings
    }

@app.get("/api/analysis/{analysis_id}/risk", response_model=List[RiskPredictionSchema])
def get_analysis_risk(analysis_id: str, db: Session = Depends(get_db)):
    """Retrieves ML defect risk predictions and SHAP explainability insights."""
    predictions = db.query(RiskPrediction).filter(RiskPrediction.analysis_id == analysis_id).all()
    return predictions

@app.get("/api/analysis/{analysis_id}/failure-paths", response_model=List[FailurePathSchema])
def get_failure_paths(analysis_id: str, db: Session = Depends(get_db)):
    """Retrieves potential failure propagation graphs for React Flow."""
    paths = db.query(FailurePath).filter(FailurePath.analysis_id == analysis_id).all()
    return paths

@app.get("/api/analysis/{analysis_id}/architecture", response_model=List[ArchitectureRecommendationSchema])
def get_architecture_recommendations(analysis_id: str, db: Session = Depends(get_db)):
    """Retrieves current vs proposed architecture alternatives for React Flow."""
    recs = db.query(ArchitectureRecommendation).filter(ArchitectureRecommendation.analysis_id == analysis_id).all()
    return recs

@app.post("/api/analysis/{analysis_id}/simulate-scalability", response_model=ScalabilitySimulationResponse)
def simulate_scalability(analysis_id: str, db: Session = Depends(get_db)):
    """Simulates workload scenarios (100 to 100k requests) based on detected code bottlenecks."""
    files = db.query(FileRecord).filter(FileRecord.analysis_id == analysis_id).all()
    if not files:
        raise HTTPException(status_code=404, detail="Analysis files not found.")

    parsed_files = {}
    file_complexities = {}
    for f in files:
        content = f.source_code or ""
        ast_res = parse_python_file(f.file_path, content)
        parsed_files[f.file_path] = ast_res
        file_complexities[f.file_path] = analyze_file_complexity(ast_res, content)

    return simulate_scalability_workloads(parsed_files, file_complexities)

# ==========================================
# REPORT DOWNLOADS
# ==========================================

@app.get("/api/analysis/{analysis_id}/report/pdf")
def download_pdf_report(analysis_id: str, db: Session = Depends(get_db)):
    """Downloads an academic-quality PDF summary report."""
    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found.")

    # Convert to dict
    analysis_dict = {
        "id": analysis.id,
        "repository_name": analysis.repository_name,
        "created_at": analysis.created_at,
        "health_score": analysis.health_score,
        "total_files": analysis.total_files,
        "total_loc": analysis.total_loc,
        "avg_complexity": analysis.avg_complexity,
        "max_complexity": analysis.max_complexity,
        "critical_issues": analysis.critical_issues,
        "high_issues": analysis.high_issues,
        "medium_issues": analysis.medium_issues,
        "low_issues": analysis.low_issues,
        "ml_model_used": analysis.ml_model_used,
        "overall_predicted_risk": analysis.overall_predicted_risk,
        "findings": [f.__dict__ for f in analysis.findings],
        "risk_predictions": [r.__dict__ for r in analysis.risk_predictions],
        "failure_paths": [fp.__dict__ for fp in analysis.failure_paths],
        "architecture_recommendations": [ar.__dict__ for ar in analysis.architecture_recommendations]
    }

    pdf_buffer = generate_pdf_report(analysis_dict)
    filename = f"CodeLens_Report_{analysis.repository_name.replace(' ', '_')}.pdf"

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@app.get("/api/analysis/{analysis_id}/report/json")
def download_json_report(analysis_id: str, db: Session = Depends(get_db)):
    """Downloads complete raw analysis data in JSON format."""
    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found.")

    analysis_dict = {
        "id": analysis.id,
        "repository_name": analysis.repository_name,
        "created_at": analysis.created_at,
        "health_score": analysis.health_score,
        "total_files": analysis.total_files,
        "total_loc": analysis.total_loc,
        "avg_complexity": analysis.avg_complexity,
        "max_complexity": analysis.max_complexity,
        "critical_issues": analysis.critical_issues,
        "high_issues": analysis.high_issues,
        "medium_issues": analysis.medium_issues,
        "low_issues": analysis.low_issues,
        "ml_model_used": analysis.ml_model_used,
        "overall_predicted_risk": analysis.overall_predicted_risk,
        "high_risk_files_count": analysis.high_risk_files_count,
        "findings": [
            {k: v for k, v in f.__dict__.items() if not k.startswith("_")}
            for f in analysis.findings
        ],
        "files": [
            {k: v for k, v in f.__dict__.items() if not k.startswith("_") and k != "source_code"}
            for f in analysis.files
        ],
        "risk_predictions": [
            {k: v for k, v in r.__dict__.items() if not k.startswith("_")}
            for r in analysis.risk_predictions
        ],
        "failure_paths": [
            {k: v for k, v in fp.__dict__.items() if not k.startswith("_")}
            for fp in analysis.failure_paths
        ],
        "architecture_recommendations": [
            {k: v for k, v in ar.__dict__.items() if not k.startswith("_")}
            for ar in analysis.architecture_recommendations
        ]
    }

    json_str = generate_json_report(analysis_dict)
    filename = f"CodeLens_Report_{analysis.repository_name.replace(' ', '_')}.json"

    return Response(
        content=json_str,
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

# ==========================================
# ML TRAINING & DATASET ENDPOINTS
# ==========================================

@app.get("/api/ml/status")
def get_ml_pipeline_status():
    """Returns status and evaluation metrics of the active machine learning model."""
    return get_model_status()

@app.post("/api/ml/train", response_model=MLTrainResponse)
def train_machine_learning_model(req: MLTrainRequest):
    """Trains a Random Forest or Logistic Regression model on the specified dataset."""
    dataset_file = req.dataset_file or "software_defect_dataset.csv"
    dataset_path = settings.DATASETS_DIR / dataset_file

    if not dataset_path.exists():
        # Ensure default reference dataset exists
        dataset_path = DatasetService.ensure_reference_dataset()

    result = train_defect_model(dataset_path, model_type=req.model_type)
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("message"))

    # Reload predictor singleton with newly trained model
    reload_predictor()

    return MLTrainResponse(
        success=True,
        message=result["message"],
        model_type=result["model_type"],
        model_name=result.get("model_name"),
        dataset_type=result.get("dataset_type", "heuristic_demo"),
        label_source=result.get("label_source", "heuristic_empirical_label"),
        is_heuristic_evaluation=result.get("is_heuristic_evaluation", True),
        disclaimer=result.get("disclaimer"),
        metrics=result["metrics"],
        feature_importances=result["feature_importances"],
        sample_count=result["sample_count"]
    )

@app.get("/api/dataset/status")
def get_dataset_pipeline_status():
    """Returns dataset status, record counts, and available CSV files."""
    datasets = []
    for p in settings.DATASETS_DIR.glob("*.csv"):
        try:
            import pandas as pd
            df = pd.read_csv(p)
            datasets.append({
                "file_name": p.name,
                "record_count": len(df),
                "columns": list(df.columns),
                "size_kb": round(p.stat().st_size / 1024, 1)
            })
        except Exception:
            datasets.append({"file_name": p.name, "error": "Unable to read CSV"})

    return {"available_datasets": datasets}

@app.post("/api/dataset/build", response_model=DatasetBuildResponse)
def build_dataset_from_repository(req: LocalAnalyzeRequest):
    """Scans a local repository and compiles an 18-feature dataset for ML training."""
    target_dir = Path(req.directory_path)
    if not target_dir.exists():
        raise HTTPException(status_code=404, detail="Directory not found.")

    df = DatasetService.extract_features_from_directory(target_dir, source_label=target_dir.name)
    if df.empty:
        raise HTTPException(status_code=400, detail="No Python files found to extract features from.")

    out_file = settings.DATASETS_DIR / f"dataset_{target_dir.name}_{len(df)}.csv"
    df.to_csv(out_file, index=False)

    return DatasetBuildResponse(
        success=True,
        message=f"Extracted {len(df)} feature records from {target_dir.name}.",
        records_count=len(df),
        file_path=str(out_file),
        feature_columns=list(df.columns)
    )
