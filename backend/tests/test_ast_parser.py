import pytest
from app.analyzer.ast_parser import parse_python_file, count_lines

def test_ast_parser_basic_metrics():
    code = """
import os
import sys

class Example:
    def method_one(self, x):
        if x > 0:
            return x * 2
        return 0

def standalone_func(a, b):
    for i in range(10):
        print(i)
    return a + b
"""
    res = parse_python_file("test.py", code)
    assert res.is_valid is True
    assert res.loc > 10
    assert len(res.classes) == 1
    assert res.classes[0].name == "Example"
    assert len(res.classes[0].methods) == 1
    assert len(res.functions) == 1
    assert res.functions[0].name == "standalone_func"
    assert res.loop_count == 1
    assert res.conditional_count == 1
    assert res.cyclomatic_complexity >= 3

def test_ast_parser_detects_db_in_loop():
    code = """
def update_inventory(items, db):
    for item in items:
        db.cursor.execute("UPDATE items SET stock = 0 WHERE id = ?", (item.id,))
"""
    res = parse_python_file("db_test.py", code)
    assert res.is_valid is True
    assert len(res.db_in_loop_operations) == 1
    assert "execute" in res.db_in_loop_operations[0]["call"]

def test_ast_parser_syntax_error_resilience():
    code = "def broken(x, y: return x + y"
    res = parse_python_file("broken.py", code)
    assert res.is_valid is False
    assert "SyntaxError" in res.error_message
