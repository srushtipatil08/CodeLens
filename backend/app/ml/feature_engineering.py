from typing import Dict, List, Any
import numpy as np
from app.analyzer.ast_parser import AstParseResult

FEATURE_NAMES = [
    "loc",
    "lloc",
    "cyclomatic_complexity",
    "max_nesting_depth",
    "function_count",
    "class_count",
    "avg_function_size",
    "max_function_size",
    "import_count",
    "dependency_count",
    "efferent_coupling",
    "afferent_coupling",
    "loop_count",
    "conditional_count",
    "exception_count",
    "io_call_count",
    "db_in_loop_count",
    "code_smell_count"
]

FEATURE_DISPLAY_NAMES = {
    "loc": "Lines of Code (LOC)",
    "lloc": "Logical Lines of Code (LLOC)",
    "cyclomatic_complexity": "Cyclomatic Complexity",
    "max_nesting_depth": "Maximum Nesting Depth",
    "function_count": "Function Count",
    "class_count": "Class Count",
    "avg_function_size": "Average Function Size",
    "max_function_size": "Maximum Function Size",
    "import_count": "Import Count",
    "dependency_count": "Total File Dependencies",
    "efferent_coupling": "Efferent Coupling (Ce)",
    "afferent_coupling": "Afferent Coupling (Ca)",
    "loop_count": "Loop Count",
    "conditional_count": "Conditional Branch Count",
    "exception_count": "Exception Handler Count",
    "io_call_count": "I/O Call Indicators",
    "db_in_loop_count": "Database Calls In Loops",
    "code_smell_count": "Detected Code Smells Count"
}

def extract_file_feature_vector(
    ast_res: AstParseResult,
    coupling_info: Dict[str, Any],
    smell_count: int
) -> Dict[str, float]:
    """Extracts an 18-feature dictionary from a parsed Python file."""
    all_funcs = list(ast_res.functions)
    for cls in ast_res.classes:
        all_funcs.extend(cls.methods)

    func_count = len(all_funcs)
    func_sizes = [f.loc for f in all_funcs]
    avg_func_size = round(sum(func_sizes) / max(func_count, 1), 2) if func_sizes else 0.0
    max_func_size = max(func_sizes) if func_sizes else 0.0

    ce = coupling_info.get("efferent_coupling", 0)
    ca = coupling_info.get("afferent_coupling", 0)
    total_deps = ce + ca

    return {
        "loc": float(ast_res.loc),
        "lloc": float(ast_res.lloc),
        "cyclomatic_complexity": float(ast_res.cyclomatic_complexity),
        "max_nesting_depth": float(ast_res.max_nesting_depth),
        "function_count": float(func_count),
        "class_count": float(len(ast_res.classes)),
        "avg_function_size": float(avg_func_size),
        "max_function_size": float(max_func_size),
        "import_count": float(len(ast_res.imports)),
        "dependency_count": float(total_deps),
        "efferent_coupling": float(ce),
        "afferent_coupling": float(ca),
        "loop_count": float(ast_res.loop_count),
        "conditional_count": float(ast_res.conditional_count),
        "exception_count": float(ast_res.try_except_count),
        "io_call_count": float(len(ast_res.io_operations)),
        "db_in_loop_count": float(len(ast_res.db_in_loop_operations)),
        "code_smell_count": float(smell_count)
    }

def vector_to_numpy(features_dict: Dict[str, float]) -> np.ndarray:
    """Converts feature dict to 1D numpy array aligned with FEATURE_NAMES."""
    return np.array([features_dict.get(k, 0.0) for k in FEATURE_NAMES], dtype=np.float32)
