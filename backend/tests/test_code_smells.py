import pytest
from app.analyzer.ast_parser import parse_python_file
from app.analyzer.code_smells import detect_code_smells

def test_detect_db_in_loop_smell():
    code = """
def process(items, conn):
    cursor = conn.cursor()
    for item in items:
        cursor.execute("SELECT * FROM table WHERE id = ?", (item,))
"""
    res = parse_python_file("service.py", code)
    smells = detect_code_smells("service.py", res, code)
    
    db_smells = [s for s in smells if "Database" in s.title or "N+1" in s.title]
    assert len(db_smells) >= 1
    assert db_smells[0].severity == "CRITICAL"
    assert db_smells[0].line == 5

def test_detect_hardcoded_secret():
    code = """
API_KEY = 'secret_access_token_1234567890abcdef'
def login():
    pass
"""
    res = parse_python_file("auth.py", code)
    smells = detect_code_smells("auth.py", res, code)
    
    sec_smells = [s for s in smells if s.category == "security"]
    assert len(sec_smells) >= 1
    assert "Secret" in sec_smells[0].title

def test_detect_broad_exception():
    code = """
def run():
    try:
        x = 1 / 0
    except Exception:
        pass
"""
    res = parse_python_file("task.py", code)
    smells = detect_code_smells("task.py", res, code)
    
    broad_smells = [s for s in smells if "Broad Exception" in s.title]
    assert len(broad_smells) >= 1
