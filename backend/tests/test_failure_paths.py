import pytest
from app.analyzer.ast_parser import parse_python_file
from app.analyzer.complexity import analyze_file_complexity
from app.scalability.failure_paths import generate_failure_paths
from app.scalability.analyzer import simulate_scalability_workloads

def test_failure_paths_generation():
    code = """
def bad_loop(items, db):
    for item in items:
        db.cursor.execute("SELECT * FROM table WHERE id = ?", (item,))
"""
    parsed = {"order.py": parse_python_file("order.py", code)}
    comp = {"order.py": analyze_file_complexity(parsed["order.py"], code)}

    paths = generate_failure_paths(parsed, comp)
    assert len(paths) >= 1
    assert "Database" in paths[0]["title"] or "N+1" in paths[0]["bottleneck_type"]
    assert len(paths[0]["nodes"]) >= 3
    assert len(paths[0]["edges"]) >= 2

def test_scalability_simulation():
    code = """
def bad_loop(items, db):
    for item in items:
        db.cursor.execute("SELECT * FROM table WHERE id = ?", (item,))
"""
    parsed = {"order.py": parse_python_file("order.py", code)}
    comp = {"order.py": analyze_file_complexity(parsed["order.py"], code)}

    sim = simulate_scalability_workloads(parsed, comp)
    assert len(sim.scenarios) == 4
    # Check that 100k requests have higher estimated ops than 100 requests
    assert sim.scenarios[-1].estimated_db_operations > sim.scenarios[0].estimated_db_operations
    assert sim.is_heuristic_simulation is True
