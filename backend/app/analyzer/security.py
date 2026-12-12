import ast
import json
import shutil
import subprocess
import uuid
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional
from app.schemas import FindingSchema

class AstSecurityVisitor(ast.NodeVisitor):
    """Detects security vulnerabilities statically via AST when external tools are absent or as baseline."""
    def __init__(self, file_path: str, source_code: str):
        self.file_path = file_path
        self.lines = source_code.splitlines()
        self.findings: List[FindingSchema] = []

    def visit_Call(self, node: ast.Call):
        # 1. eval() and exec()
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
            if func_name in ("eval", "exec"):
                line = node.lineno
                self.findings.append(FindingSchema(
                    id=str(uuid.uuid4()),
                    file_path=self.file_path,
                    line=line,
                    col=getattr(node, 'col_offset', 1),
                    category="security",
                    severity="CRITICAL",
                    title=f"Insecure Dynamic Code Execution via '{func_name}()'",
                    description=f"Direct invocation of Python's dynamic evaluation primitive '{func_name}()'.",
                    technical_explanation=(
                        f"Calling {func_name}() parses arbitrary Python expressions. If any part of the input originates "
                        "from untrusted user data, it leads to Remote Code Execution (RCE) and full host compromise."
                    ),
                    evidence=f"Line {line}: {self.lines[line - 1].strip() if line <= len(self.lines) else func_name}",
                    recommendation="Avoid eval/exec entirely. Use ast.literal_eval() for safe literal parsing or structured serialization formats like JSON.",
                    tool_source="security_ast"
                ))

        # 2. subprocess with shell=True
        is_subprocess = False
        if isinstance(node.func, ast.Attribute):
            if node.func.attr in ("run", "Popen", "call", "check_output", "check_call"):
                is_subprocess = True
        elif isinstance(node.func, ast.Name) and node.func.id in ("run", "Popen", "call"):
            is_subprocess = True

        if is_subprocess:
            for kw in node.keywords:
                if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                    line = node.lineno
                    self.findings.append(FindingSchema(
                        id=str(uuid.uuid4()),
                        file_path=self.file_path,
                        line=line,
                        col=getattr(node, 'col_offset', 1),
                        category="security",
                        severity="CRITICAL",
                        title="Subprocess Invocation with 'shell=True' (Command Injection)",
                        description="Subprocess spawned with shell=True, enabling OS shell interpretation.",
                        technical_explanation=(
                            "When shell=True is enabled, the system command interpreter (bash/cmd.exe) parses the command line string. "
                            "Unsanitized user inputs containing metacharacters (e.g., ';', '&&', '|', '`') allow arbitrary command injection."
                        ),
                        evidence=f"Line {line}: {self.lines[line - 1].strip() if line <= len(self.lines) else 'shell=True'}",
                        recommendation="Set shell=False and pass the command and arguments as a validated list of strings (e.g. ['executable', 'arg1']).",
                        tool_source="security_ast"
                    ))

        # 3. Insecure Deserialization (pickle.loads, marshal.loads, yaml.load)
        if isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name):
                pkg = node.func.value.id
                method = node.func.attr
                if pkg == "pickle" and method in ("loads", "load"):
                    line = node.lineno
                    self.findings.append(FindingSchema(
                        id=str(uuid.uuid4()),
                        file_path=self.file_path,
                        line=line,
                        col=getattr(node, 'col_offset', 1),
                        category="security",
                        severity="CRITICAL",
                        title="Insecure Deserialization via 'pickle.load(s)'",
                        description="Deserialization of untrusted byte streams using Python standard pickle.",
                        technical_explanation=(
                            "Pickle bytecode can instantiate arbitrary classes and invoke __reduce__() methods. "
                            "Unpickling untrusted payload bytes allows unauthenticated Remote Code Execution."
                        ),
                        evidence=f"Line {line}: pickle.{method}()",
                        recommendation="Do not use pickle for data transmission across untrusted boundaries. Use JSON, Protocol Buffers, or HMAC-signed envelopes.",
                        tool_source="security_ast"
                    ))
                elif pkg in ("yaml", "pyyaml") and method == "load":
                    # Check if Loader keyword is provided
                    has_safe_loader = any(kw.arg == "Loader" and "Safe" in getattr(kw.value, 'id', '') for kw in node.keywords)
                    if not has_safe_loader:
                        line = node.lineno
                        self.findings.append(FindingSchema(
                            id=str(uuid.uuid4()),
                            file_path=self.file_path,
                            line=line,
                            col=getattr(node, 'col_offset', 1),
                            category="security",
                            severity="HIGH",
                            title="Unsafe YAML Deserialization ('yaml.load' without SafeLoader)",
                            description="yaml.load() called without explicit SafeLoader.",
                            technical_explanation="Standard PyYAML yaml.load can construct arbitrary Python objects leading to arbitrary code execution.",
                            evidence=f"Line {line}: yaml.load()",
                            recommendation="Replace yaml.load(data) with yaml.safe_load(data).",
                            tool_source="security_ast"
                        ))

        # 4. SQL Injection in execute() calls via string interpolation
        if isinstance(node.func, ast.Attribute) and node.func.attr in ("execute", "executemany"):
            if node.args:
                first_arg = node.args[0]
                is_interpolated = False
                # Check f-string or % or .format()
                if isinstance(first_arg, ast.JoinedStr):
                    is_interpolated = True
                elif isinstance(first_arg, ast.BinOp) and isinstance(first_arg.op, ast.Mod):
                    is_interpolated = True
                elif isinstance(first_arg, ast.Call) and isinstance(first_arg.func, ast.Attribute) and first_arg.func.attr == "format":
                    is_interpolated = True

                if is_interpolated:
                    line = node.lineno
                    self.findings.append(FindingSchema(
                        id=str(uuid.uuid4()),
                        file_path=self.file_path,
                        line=line,
                        col=getattr(node, 'col_offset', 1),
                        category="security",
                        severity="CRITICAL",
                        title="SQL Injection Risk via String Formatting in Query",
                        description=f"Raw SQL query constructed via dynamic string formatting inside '{node.func.attr}()'.",
                        technical_explanation=(
                            "Interpolating parameters directly into SQL query strings bypasses database query plan parameterization, "
                            "enabling attackers to manipulate SQL semantics, extract sensitive records, or drop tables."
                        ),
                        evidence=f"Line {line}: {self.lines[line - 1].strip() if line <= len(self.lines) else 'query interpolation'}",
                        recommendation="Use parameterized queries (e.g. cursor.execute('SELECT * FROM users WHERE id = %s', (user_id,))) or ORM query abstractions.",
                        tool_source="security_ast"
                    ))

        self.generic_visit(node)


def run_bandit_static_analysis(repo_dir: Path, timeout: int = 15) -> List[FindingSchema]:
    """Runs Bandit subprocess if available and returns normalized findings."""
    bandit_path = shutil.which("bandit")
    if not bandit_path:
        # Check inside current virtual environment
        venv_bandit = Path(sys.prefix) / "Scripts" / "bandit.exe"
        if venv_bandit.exists():
            bandit_path = str(venv_bandit)
            
    if not bandit_path:
        return []

    try:
        cmd = [bandit_path, "-r", str(repo_dir), "-f", "json", "-q"]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        raw_output = proc.stdout
        if not raw_output and proc.stderr:
            raw_output = proc.stderr
            
        data = json.loads(raw_output)
        results = data.get("results", [])
        
        findings = []
        for r in results:
            rel_file = str(Path(r.get("filename", "")).relative_to(repo_dir)).replace("\\", "/")
            sev_raw = r.get("issue_severity", "MEDIUM").upper()
            severity = "CRITICAL" if sev_raw == "HIGH" and "B6" in r.get("test_id", "") else sev_raw
            
            findings.append(FindingSchema(
                id=str(uuid.uuid4()),
                file_path=rel_file,
                line=r.get("line_number", 1),
                col=1,
                category="security",
                severity=severity,
                title=f"Bandit [{r.get('test_id')}]: {r.get('issue_text')}",
                description=r.get("issue_text", ""),
                technical_explanation=f"Confidence: {r.get('issue_confidence')}. More info: {r.get('more_info')}",
                evidence=r.get("code", "").strip(),
                recommendation="Review the identified security issue and sanitize inputs or adopt safe alternatives.",
                tool_source="bandit"
            ))
        return findings
    except Exception:
        return []


def run_ruff_static_analysis(repo_dir: Path, timeout: int = 15) -> List[FindingSchema]:
    """Runs Ruff linter if available and returns normalized findings."""
    ruff_path = shutil.which("ruff")
    if not ruff_path:
        venv_ruff = Path(sys.prefix) / "Scripts" / "ruff.exe"
        if venv_ruff.exists():
            ruff_path = str(venv_ruff)
            
    if not ruff_path:
        return []

    try:
        cmd = [ruff_path, "check", str(repo_dir), "--output-format=json"]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if not proc.stdout:
            return []
            
        items = json.loads(proc.stdout)
        findings = []
        for item in items:
            raw_path = item.get("filename", "")
            try:
                rel_file = str(Path(raw_path).relative_to(repo_dir)).replace("\\", "/")
            except ValueError:
                rel_file = raw_path
                
            code = item.get("code", "")
            # Categorize severity based on rule code prefix
            category = "code_smell"
            severity = "LOW"
            if code.startswith("S"):  # flake8-bandit security rules
                category = "security"
                severity = "HIGH"
            elif code.startswith("E9") or code.startswith("F"):  # syntax or undefined names
                severity = "HIGH"
            elif code.startswith("C9"):  # complexity
                category = "complexity"
                severity = "MEDIUM"

            findings.append(FindingSchema(
                id=str(uuid.uuid4()),
                file_path=rel_file,
                line=item.get("location", {}).get("row", 1),
                col=item.get("location", {}).get("column", 1),
                end_line=item.get("end_location", {}).get("row", 1),
                category=category,
                severity=severity,
                title=f"Ruff [{code}]: {item.get('message')}",
                description=item.get("message", ""),
                technical_explanation=f"Ruff static analysis rule violation '{code}'.",
                evidence=item.get("fix", {}).get("applicability") or f"Rule {code}",
                recommendation="Adhere to PEP 8 standards or fix identified security/syntax anomaly.",
                tool_source="ruff"
            ))
        return findings
    except Exception:
        return []


def run_ast_security_analysis(file_path: str, source_code: str) -> List[FindingSchema]:
    """Runs built-in AST security analysis."""
    try:
        tree = ast.parse(source_code, filename=file_path)
    except Exception:
        return []
        
    visitor = AstSecurityVisitor(file_path, source_code)
    visitor.visit(tree)
    return visitor.findings
