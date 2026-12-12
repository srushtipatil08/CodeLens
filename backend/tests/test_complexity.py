import pytest
from app.analyzer.ast_parser import parse_python_file
from app.analyzer.complexity import (
    calculate_halstead_metrics,
    calculate_maintainability_index,
    categorize_complexity,
    analyze_file_complexity
)

def test_complexity_calculation():
    code = """
def complex_function(a, b, c):
    if a > 0:
        if b > 0:
            for i in range(c):
                while a < 100:
                    a += 1
        elif b < -10:
            return -1
    elif a == 0:
        return 0
    else:
        try:
            return a / b
        except ZeroDivisionError:
            return None
    return a
"""
    res = parse_python_file("comp.py", code)
    assert res.cyclomatic_complexity >= 7
    
    comp_info = analyze_file_complexity(res, code)
    assert "cyclomatic_complexity" in comp_info
    assert "maintainability_index" in comp_info
    assert 0 <= comp_info["maintainability_index"] <= 100
    assert comp_info["complexity_grade"] in ("B", "C", "D", "F")

def test_categorize_complexity():
    assert categorize_complexity(2)[0] == "A"
    assert categorize_complexity(8)[0] == "B"
    assert categorize_complexity(15)[0] == "C"
    assert categorize_complexity(35)[0] == "D"
    assert categorize_complexity(60)[0] == "F"
