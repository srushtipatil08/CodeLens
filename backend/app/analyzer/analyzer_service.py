from pathlib import Path
from typing import Dict, List, Any, Tuple
from app.analyzer.ast_parser import parse_python_file, AstParseResult
from app.analyzer.complexity import analyze_file_complexity
from app.analyzer.dependencies import DependencyGraphBuilder
from app.analyzer.code_smells import detect_code_smells
from app.analyzer.security import (
    run_ast_security_analysis,
    run_bandit_static_analysis,
    run_ruff_static_analysis
)
from app.schemas import FindingSchema

SEVERITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}

class RepositoryAnalyzer:
    """Orchestrates comprehensive static analysis for a Python repository."""
    def __init__(self, repo_path: Path):
        self.repo_path = repo_path

    def analyze_repository(self, python_files: List[Path]) -> Dict[str, Any]:
        parsed_files: Dict[str, AstParseResult] = {}
        file_sources: Dict[str, str] = {}
        file_complexities: Dict[str, Dict[str, Any]] = {}
        all_findings: List[FindingSchema] = []

        # 1. Parse AST and extract file-level complexity & structure
        for p in python_files:
            rel_path = str(p.relative_to(self.repo_path)).replace("\\", "/")
            try:
                content = p.read_text(encoding="utf-8", errors="replace")
            except Exception as e:
                content = f"# Failed to read file: {e}"

            file_sources[rel_path] = content
            ast_res = parse_python_file(rel_path, content)
            parsed_files[rel_path] = ast_res

            if not ast_res.is_valid:
                # Add syntax error as a HIGH severity finding without crashing analysis
                all_findings.append(FindingSchema(
                    id=f"syntax-{rel_path}",
                    file_path=rel_path,
                    line=1,
                    col=1,
                    category="syntax_error",
                    severity="HIGH",
                    title=f"Python Syntax Error in {rel_path}",
                    description=ast_res.error_message or "Unable to parse Python AST.",
                    technical_explanation="A syntax error prevents compilation into Python bytecode. This module cannot be executed or imported.",
                    evidence=ast_res.error_message,
                    recommendation="Fix the Python syntax error in the file so the AST parser and linters can inspect it.",
                    tool_source="ast"
                ))

            comp_metrics = analyze_file_complexity(ast_res, content)
            file_complexities[rel_path] = comp_metrics

        # 2. Dependency Analysis & Coupling
        dep_builder = DependencyGraphBuilder(str(self.repo_path), parsed_files)
        dep_analysis = dep_builder.analyze()
        file_coupling = dep_analysis["file_metrics"]

        # 3. Custom Code Smells Detection
        for rel_path, ast_res in parsed_files.items():
            if ast_res.is_valid:
                content = file_sources[rel_path]
                smells = detect_code_smells(rel_path, ast_res, content, file_coupling.get(rel_path))
                all_findings.extend(smells)

        # 4. AST Security Checks
        for rel_path, content in file_sources.items():
            ast_sec = run_ast_security_analysis(rel_path, content)
            all_findings.extend(ast_sec)

        # 5. External Linter Subprocesses (Bandit & Ruff)
        bandit_findings = run_bandit_static_analysis(self.repo_path)
        all_findings.extend(bandit_findings)
        
        ruff_findings = run_ruff_static_analysis(self.repo_path)
        all_findings.extend(ruff_findings)

        # 6. Deduplicate and Prioritize Findings
        unique_findings = self._deduplicate_findings(all_findings)
        unique_findings.sort(key=lambda f: (SEVERITY_ORDER.get(f.severity, 4), f.file_path, f.line))

        # 7. Aggregate Statistics & Health Score
        critical_count = sum(1 for f in unique_findings if f.severity == "CRITICAL")
        high_count = sum(1 for f in unique_findings if f.severity == "HIGH")
        medium_count = sum(1 for f in unique_findings if f.severity == "MEDIUM")
        low_count = sum(1 for f in unique_findings if f.severity == "LOW")

        total_loc = sum(res.loc for res in parsed_files.values())
        complexities = [c["cyclomatic_complexity"] for c in file_complexities.values()]
        avg_complexity = round(sum(complexities) / len(complexities), 2) if complexities else 1.0
        max_complexity = max(complexities) if complexities else 1.0
        
        mis = [c["maintainability_index"] for c in file_complexities.values()]
        avg_mi = round(sum(mis) / len(mis), 2) if mis else 100.0

        # Health score calculation
        penalty = (critical_count * 15.0) + (high_count * 6.0) + (medium_count * 2.0) + (low_count * 0.5)
        # Also adjust for maintainability
        mi_factor = (avg_mi / 100.0)
        raw_score = max(0.0, 100.0 - penalty) * (0.7 + 0.3 * mi_factor)
        health_score = round(max(0.0, min(100.0, raw_score)), 1)

        return {
            "parsed_files": parsed_files,
            "file_sources": file_sources,
            "file_complexities": file_complexities,
            "dependency_analysis": dep_analysis,
            "findings": unique_findings,
            "summary": {
                "total_files": len(parsed_files),
                "total_loc": total_loc,
                "health_score": health_score,
                "critical_issues": critical_count,
                "high_issues": high_count,
                "medium_issues": medium_count,
                "low_issues": low_count,
                "avg_complexity": avg_complexity,
                "max_complexity": max_complexity,
                "avg_maintainability_index": avg_mi
            }
        }

    def _deduplicate_findings(self, findings: List[FindingSchema]) -> List[FindingSchema]:
        seen = set()
        deduped = []
        for f in findings:
            # Dedup key based on file, line, and normalized title
            key = (f.file_path, f.line, f.category, f.title.split(":")[0])
            if key not in seen:
                seen.add(key)
                deduped.append(f)
        return deduped
