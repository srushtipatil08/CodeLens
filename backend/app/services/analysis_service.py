from pathlib import Path
from typing import Dict, List, Any
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import (
    Analysis, FileRecord, Finding, Metric, RiskPrediction, FailurePath, ArchitectureRecommendation
)
from app.analyzer.analyzer_service import RepositoryAnalyzer
from app.ml.feature_engineering import extract_file_feature_vector
from app.ml.model_manager import get_predictor
from app.scalability.failure_paths import generate_failure_paths
from app.scalability.analyzer import simulate_scalability_workloads
from app.scalability.architecture import generate_architecture_recommendations
from app.services.repository_service import RepositoryService

class AnalysisService:
    @staticmethod
    def run_repository_analysis(
        repo_dir: Path,
        repo_name: str,
        db: Session
    ) -> Analysis:
        """
        Executes full 13-stage static analysis, ML defect prediction, SHAP explainability,
        failure path generation, scalability simulation, and stores results in the database.
        """
        # 1. Discover Python files
        python_files = RepositoryService.discover_python_files(repo_dir)
        if not python_files:
            # Create minimal empty analysis record
            empty_analysis = Analysis(
                repository_name=repo_name,
                status="NO_PYTHON_FILES",
                total_files=0,
                total_loc=0,
                health_score=100.0,
                overall_predicted_risk="LOW"
            )
            db.add(empty_analysis)
            db.commit()
            db.refresh(empty_analysis)
            return empty_analysis

        # 2. Run AST, complexity, dependencies, code smells, and security linters
        analyzer = RepositoryAnalyzer(repo_dir)
        analysis_result = analyzer.analyze_repository(python_files)

        parsed_files = analysis_result["parsed_files"]
        file_sources = analysis_result["file_sources"]
        file_complexities = analysis_result["file_complexities"]
        dep_analysis = analysis_result["dependency_analysis"]
        file_coupling = dep_analysis["file_metrics"]
        findings = analysis_result["findings"]
        summary = analysis_result["summary"]

        # 3. ML Risk Prediction & SHAP Explainability
        predictor = get_predictor()
        file_predictions: Dict[str, Dict[str, Any]] = {}
        high_risk_files = 0

        for rel_path, ast_res in parsed_files.items():
            coupling = file_coupling.get(rel_path, {})
            # Count findings for this file
            file_smells = sum(1 for f in findings if f.file_path == rel_path and f.category in ("code_smell", "complexity", "scalability"))
            feat_vec = extract_file_feature_vector(ast_res, coupling, file_smells)
            
            pred = predictor.predict(feat_vec)
            file_predictions[rel_path] = pred
            if pred["risk_category"] in ("HIGH", "CRITICAL"):
                high_risk_files += 1

        overall_risk = "LOW"
        if high_risk_files > (len(parsed_files) * 0.4) or summary["critical_issues"] > 0:
            overall_risk = "CRITICAL" if summary["critical_issues"] >= 2 else "HIGH"
        elif high_risk_files > 0 or summary["high_issues"] > 0:
            overall_risk = "MEDIUM"

        # 4. Failure Paths & Workload Scalability Simulation
        failure_paths = generate_failure_paths(parsed_files, file_complexities)
        scalability_sim = simulate_scalability_workloads(parsed_files, file_complexities)
        arch_recs = generate_architecture_recommendations(parsed_files, dep_analysis)

        # 5. Persist to Database
        active_model_name = predictor.metadata.get("model_name", "Baseline Heuristic Model")
        analysis_db = Analysis(
            repository_name=repo_name,
            status="COMPLETED",
            total_files=summary["total_files"],
            total_loc=summary["total_loc"],
            health_score=summary["health_score"],
            critical_issues=summary["critical_issues"],
            high_issues=summary["high_issues"],
            medium_issues=summary["medium_issues"],
            low_issues=summary["low_issues"],
            avg_complexity=summary["avg_complexity"],
            max_complexity=summary["max_complexity"],
            avg_maintainability_index=summary["avg_maintainability_index"],
            ml_model_used=active_model_name,
            overall_predicted_risk=overall_risk,
            high_risk_files_count=high_risk_files
        )
        db.add(analysis_db)
        db.flush()

        # Save FileRecords
        for rel_path, ast_res in parsed_files.items():
            comp = file_complexities.get(rel_path, {})
            coupling = file_coupling.get(rel_path, {})
            pred = file_predictions.get(rel_path, {"risk_score": 0.0, "risk_category": "LOW"})

            file_record = FileRecord(
                analysis_id=analysis_db.id,
                file_path=rel_path,
                loc=ast_res.loc,
                lloc=ast_res.lloc,
                cyclomatic_complexity=comp.get("cyclomatic_complexity", 1.0),
                max_nesting_depth=comp.get("max_nesting_depth", 0),
                function_count=len(ast_res.functions),
                class_count=len(ast_res.classes),
                import_count=len(ast_res.imports),
                efferent_coupling=coupling.get("efferent_coupling", 0),
                afferent_coupling=coupling.get("afferent_coupling", 0),
                maintainability_index=comp.get("maintainability_index", 100.0),
                risk_score=pred["risk_score"],
                risk_category=pred["risk_category"],
                source_code=file_sources.get(rel_path, "")
            )
            db.add(file_record)

        # Save Findings
        for f in findings:
            finding_db = Finding(
                analysis_id=analysis_db.id,
                file_path=f.file_path,
                line=f.line,
                col=f.col,
                end_line=f.end_line,
                category=f.category,
                severity=f.severity,
                title=f.title,
                description=f.description,
                technical_explanation=f.technical_explanation,
                evidence=f.evidence,
                recommendation=f.recommendation,
                tool_source=f.tool_source
            )
            db.add(finding_db)

        # Save RiskPredictions
        for rel_path, pred in file_predictions.items():
            risk_db = RiskPrediction(
                analysis_id=analysis_db.id,
                file_path=rel_path,
                risk_score=pred["risk_score"],
                risk_category=pred["risk_category"],
                model_name=pred["model_name"],
                confidence=pred["confidence"],
                shap_explanation=pred["shap_explanation"]
            )
            db.add(risk_db)

        # Save FailurePaths
        for fp in failure_paths:
            fp_db = FailurePath(
                analysis_id=analysis_db.id,
                title=fp["title"],
                description=fp["description"],
                trigger_component=fp["trigger_component"],
                bottleneck_type=fp["bottleneck_type"],
                risk_level=fp["risk_level"],
                nodes=fp["nodes"],
                edges=fp["edges"]
            )
            db.add(fp_db)

        # Save Architecture Recommendations
        for ar in arch_recs:
            ar_db = ArchitectureRecommendation(
                analysis_id=analysis_db.id,
                title=ar["title"],
                pattern_detected=ar["pattern_detected"],
                why_it_matters=ar["why_it_matters"],
                engineering_principle=ar["engineering_principle"],
                recommendation_text=ar["recommendation_text"],
                current_graph=ar["current_graph"],
                proposed_graph=ar["proposed_graph"]
            )
            db.add(ar_db)

        db.commit()
        db.refresh(analysis_db)
        return analysis_db
