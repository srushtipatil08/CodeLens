import ast
import math
from typing import Dict, Any, List, Set, Tuple
from app.analyzer.ast_parser import AstParseResult

class HalsteadVisitor(ast.NodeVisitor):
    """Counts operators and operands in an AST tree to compute Halstead metrics."""
    def __init__(self):
        self.operators: List[str] = []
        self.operands: List[str] = []

    def visit_BinOp(self, node: ast.BinOp):
        self.operators.append(type(node.op).__name__)
        self.generic_visit(node)

    def visit_UnaryOp(self, node: ast.UnaryOp):
        self.operators.append(type(node.op).__name__)
        self.generic_visit(node)

    def visit_BoolOp(self, node: ast.BoolOp):
        self.operators.append(type(node.op).__name__)
        self.generic_visit(node)

    def visit_Compare(self, node: ast.Compare):
        for op in node.ops:
            self.operators.append(type(op).__name__)
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign):
        self.operators.append("=")
        self.generic_visit(node)

    def visit_AugAssign(self, node: ast.AugAssign):
        self.operators.append(f"{type(node.op).__name__}=")
        self.generic_visit(node)

    def visit_Name(self, node: ast.Name):
        self.operands.append(node.id)
        self.generic_visit(node)

    def visit_Constant(self, node: ast.Constant):
        self.operands.append(str(node.value))
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call):
        self.operators.append("call()")
        self.generic_visit(node)

    def visit_Attribute(self, node: ast.Attribute):
        self.operators.append(f".{node.attr}")
        self.generic_visit(node)


def calculate_halstead_metrics(source_code: str) -> Dict[str, float]:
    """Calculates Halstead metrics: Volume, Difficulty, Effort, Vocabulary, Length."""
    try:
        tree = ast.parse(source_code)
    except Exception:
        return {
            "volume": 1.0,
            "difficulty": 1.0,
            "effort": 1.0,
            "vocabulary": 2,
            "length": 2
        }

    visitor = HalsteadVisitor()
    visitor.visit(tree)

    distinct_operators = len(set(visitor.operators))
    distinct_operands = len(set(visitor.operands))
    total_operators = len(visitor.operators)
    total_operands = len(visitor.operands)

    vocabulary = distinct_operators + distinct_operands
    length = total_operators + total_operands

    if vocabulary <= 1 or length == 0:
        return {
            "volume": 10.0,
            "difficulty": 1.0,
            "effort": 10.0,
            "vocabulary": max(vocabulary, 1),
            "length": max(length, 1)
        }

    volume = length * math.log2(vocabulary)
    difficulty = (distinct_operators / 2.0) * (total_operands / max(distinct_operands, 1))
    effort = difficulty * volume

    return {
        "volume": round(volume, 2),
        "difficulty": round(difficulty, 2),
        "effort": round(effort, 2),
        "vocabulary": vocabulary,
        "length": length
    }


def calculate_maintainability_index(loc: int, cyclomatic_complexity: float, halstead_volume: float) -> float:
    """
    Computes SE Maintainability Index (MI) normalized to [0, 100].
    Formula: MI = 171 - 5.2 * ln(V) - 0.23 * G - 16.2 * ln(LOC)
    Normalized: max(0.0, min(100.0, (MI / 171.0) * 100.0))
    """
    loc_val = max(loc, 1)
    vol_val = max(halstead_volume, 1.0)
    g_val = max(cyclomatic_complexity, 1.0)

    try:
        raw_mi = 171.0 - (5.2 * math.log(vol_val)) - (0.23 * g_val) - (16.2 * math.log(loc_val))
        normalized_mi = (raw_mi / 171.0) * 100.0
        return round(max(0.0, min(100.0, normalized_mi)), 2)
    except Exception:
        return 50.0


def categorize_complexity(complexity: float) -> Tuple[str, str]:
    """
    Returns (Grade, Description).
    A: 1-5 (Low risk)
    B: 6-10 (Moderate risk)
    C: 11-20 (High risk)
    D: 21-50 (Very high risk)
    F: >50 (Untestable / Refactor immediately)
    """
    if complexity <= 5:
        return ("A", "Low risk - simple and straightforward to test")
    elif complexity <= 10:
        return ("B", "Moderate risk - slightly complex logic")
    elif complexity <= 20:
        return ("C", "High risk - complex control flow, requires thorough testing")
    elif complexity <= 50:
        return ("D", "Very high risk - highly complex, difficult to maintain")
    else:
        return ("F", "Extreme risk - untestable spaghetti code, immediate refactor needed")


def analyze_file_complexity(ast_res: AstParseResult, source_code: str) -> Dict[str, Any]:
    halstead = calculate_halstead_metrics(source_code)
    mi = calculate_maintainability_index(ast_res.loc, ast_res.cyclomatic_complexity, halstead["volume"])
    grade, desc = categorize_complexity(ast_res.cyclomatic_complexity)

    function_complexities = []
    for fn in ast_res.functions:
        fn_grade, _ = categorize_complexity(fn.complexity)
        function_complexities.append({
            "name": fn.name,
            "line": fn.line,
            "end_line": fn.end_line,
            "loc": fn.loc,
            "complexity": fn.complexity,
            "grade": fn_grade,
            "is_method": fn.is_method
        })

    for cls in ast_res.classes:
        for method in cls.methods:
            m_grade, _ = categorize_complexity(method.complexity)
            function_complexities.append({
                "name": f"{cls.name}.{method.name}",
                "line": method.line,
                "end_line": method.end_line,
                "loc": method.loc,
                "complexity": method.complexity,
                "grade": m_grade,
                "is_method": True
            })

    return {
        "cyclomatic_complexity": ast_res.cyclomatic_complexity,
        "complexity_grade": grade,
        "complexity_description": desc,
        "maintainability_index": mi,
        "halstead_volume": halstead["volume"],
        "halstead_difficulty": halstead["difficulty"],
        "halstead_effort": halstead["effort"],
        "max_nesting_depth": ast_res.max_nesting_depth,
        "functions": function_complexities
    }
