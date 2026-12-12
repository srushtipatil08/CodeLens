import os
from pathlib import Path
from typing import Dict, List, Any, Set, Tuple
from app.analyzer.ast_parser import AstParseResult

class DependencyGraphBuilder:
    """
    Builds module and file-level dependency graphs, computes afferent (Ca) and efferent (Ce)
    coupling, instability metrics, and generates React Flow consumable graph structures.
    """
    def __init__(self, repo_root: str, parse_results: Dict[str, AstParseResult]):
        self.repo_root = Path(repo_root)
        self.parse_results = parse_results
        self.relative_files: Set[str] = set(parse_results.keys())
        
        # Mapping module names (e.g. "services.order_service", "utils") to relative file paths
        self.module_to_file: Dict[str, str] = {}
        self._build_module_map()

    def _build_module_map(self):
        for rel_path in self.relative_files:
            p = Path(rel_path)
            # e.g., app/services/order.py -> app.services.order
            parts = list(p.with_suffix("").parts)
            mod_dotted = ".".join(parts)
            self.module_to_file[mod_dotted] = rel_path
            
            # also index just the filename without extension (e.g., "order")
            self.module_to_file[p.stem] = rel_path

    def _resolve_import(self, current_file: str, imported_module: str) -> str | None:
        """Attempts to resolve an import string to a file in the same repository."""
        # Exact module match
        if imported_module in self.module_to_file:
            target = self.module_to_file[imported_module]
            if target != current_file:
                return target
                
        # Check submodules
        parts = imported_module.split(".")
        while parts:
            candidate = ".".join(parts)
            if candidate in self.module_to_file:
                target = self.module_to_file[candidate]
                if target != current_file:
                    return target
            parts.pop()
            
        return None

    def analyze(self) -> Dict[str, Any]:
        outgoing_deps: Dict[str, Set[str]] = {f: set() for f in self.relative_files}
        incoming_deps: Dict[str, Set[str]] = {f: set() for f in self.relative_files}
        external_deps: Dict[str, Set[str]] = {f: set() for f in self.relative_files}

        for rel_path, res in self.parse_results.items():
            for imp in res.imports:
                resolved = self._resolve_import(rel_path, imp)
                if resolved:
                    outgoing_deps[rel_path].add(resolved)
                    incoming_deps[resolved].add(rel_path)
                else:
                    top_pkg = imp.split(".")[0]
                    external_deps[rel_path].add(top_pkg)

        file_metrics: Dict[str, Dict[str, Any]] = {}
        for rel_path in self.relative_files:
            ce = len(outgoing_deps[rel_path])  # Efferent coupling (outgoing)
            ca = len(incoming_deps[rel_path])  # Afferent coupling (incoming)
            total = ca + ce
            instability = round(ce / total, 2) if total > 0 else 0.0

            file_metrics[rel_path] = {
                "efferent_coupling": ce,
                "afferent_coupling": ca,
                "instability": instability,
                "outgoing_files": list(outgoing_deps[rel_path]),
                "incoming_files": list(incoming_deps[rel_path]),
                "external_dependencies": list(external_deps[rel_path])
            }

        # Build React Flow nodes and edges
        nodes = []
        edges = []
        
        # Simple circular or grid layout calculation
        cols = 3
        spacing_x = 260
        spacing_y = 120
        
        for idx, rel_path in enumerate(sorted(self.relative_files)):
            x = (idx % cols) * spacing_x + 50
            y = (idx // cols) * spacing_y + 50
            metrics = file_metrics[rel_path]
            
            # Color code node by coupling
            coupling_score = metrics["efferent_coupling"] + metrics["afferent_coupling"]
            bg_color = "#1e293b"
            border_color = "#3b82f6"
            if coupling_score >= 4:
                border_color = "#ef4444"
            elif coupling_score >= 2:
                border_color = "#f59e0b"

            nodes.append({
                "id": rel_path,
                "type": "default",
                "data": {
                    "label": f"{Path(rel_path).name}\n(Ce: {metrics['efferent_coupling']}, Ca: {metrics['afferent_coupling']})",
                    "file_path": rel_path,
                    "metrics": metrics
                },
                "position": {"x": x, "y": y},
                "style": {
                    "background": bg_color,
                    "color": "#f8fafc",
                    "border": f"2px solid {border_color}",
                    "borderRadius": "8px",
                    "padding": "10px",
                    "fontSize": "12px",
                    "width": "200px",
                    "textAlign": "center"
                }
            })

            for target in metrics["outgoing_files"]:
                edges.append({
                    "id": f"e-{rel_path}->{target}",
                    "source": rel_path,
                    "target": target,
                    "label": "imports",
                    "animated": True,
                    "style": {"stroke": "#60a5fa", "strokeWidth": 2}
                })

        return {
            "file_metrics": file_metrics,
            "react_flow_graph": {
                "nodes": nodes,
                "edges": edges
            },
            "total_internal_edges": len(edges)
        }
