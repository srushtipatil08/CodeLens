import pytest
from app.analyzer.ast_parser import parse_python_file
from app.analyzer.dependencies import DependencyGraphBuilder

def test_dependency_coupling():
    code_a = """
import utils
from models import Order
"""
    code_b = """
class Order:
    pass
"""
    code_c = """
def helper():
    pass
"""
    parsed = {
        "services/order.py": parse_python_file("services/order.py", code_a),
        "models.py": parse_python_file("models.py", code_b),
        "utils.py": parse_python_file("utils.py", code_c)
    }

    builder = DependencyGraphBuilder(".", parsed)
    res = builder.analyze()

    metrics = res["file_metrics"]
    assert "services/order.py" in metrics
    assert metrics["services/order.py"]["efferent_coupling"] >= 1
    assert "models.py" in metrics
    assert metrics["models.py"]["afferent_coupling"] >= 1
    assert "react_flow_graph" in res
    assert len(res["react_flow_graph"]["nodes"]) == 3
