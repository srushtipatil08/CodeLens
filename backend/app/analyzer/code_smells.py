import re
import uuid
from typing import List, Dict, Any, Optional
from app.analyzer.ast_parser import AstParseResult
from app.schemas import FindingSchema

# Regex patterns for detecting hardcoded secrets
SECRET_PATTERNS = [
    (re.compile(r"""(?:api[_-]?key|secret|password|auth[_-]?token|access[_-]?token)\s*=\s*['"][a-zA-Z0-9_\-]{16,}['"]""", re.IGNORECASE), "Potential Hardcoded Secret / API Key"),
    (re.compile(r"""AKIA[0-9A-Z]{16}"""), "AWS Access Key ID"),
    (re.compile(r"""-----BEGIN (?:RSA )?PRIVATE KEY-----"""), "Embedded Private Key"),
]

def detect_code_smells(
    file_path: str,
    ast_res: AstParseResult,
    source_code: str,
    coupling_metrics: Optional[Dict[str, Any]] = None
) -> List[FindingSchema]:
    findings: List[FindingSchema] = []
    lines = source_code.splitlines()

    # 1. Database / API Call inside Loop (Critical Scalability & Failure Anti-Pattern)
    for op in ast_res.db_in_loop_operations:
        line_num = op["line"]
        snippet = lines[line_num - 1].strip() if 0 < line_num <= len(lines) else op["call"]
        findings.append(FindingSchema(
            id=str(uuid.uuid4()),
            file_path=file_path,
            line=line_num,
            col=1,
            category="scalability",
            severity="CRITICAL",
            title="Database / API Operation Inside Loop (N+1 Anti-Pattern)",
            description=f"Synchronous database or external network call '{op['call']}' detected inside an iteration block.",
            technical_explanation=(
                "Executing individual synchronous queries or remote HTTP requests inside a loop yields O(N) network round-trips. "
                "Under scaling workloads or large batch sizes, this rapidly consumes database connection pools, "
                "spikes thread blocking, and leads to dramatic latency escalation or gateway timeouts (504)."
            ),
            evidence=f"Line {line_num}: {snippet}",
            recommendation=(
                "Refactor using bulk batch operations (e.g., SELECT ... WHERE id IN (...), executemany(), or bulk_insert()), "
                "eager load relationships via JOINs, or leverage an asynchronous pipeline with local caching."
            ),
            tool_source="smell_detector"
        ))

    # 2. File / Socket I/O inside Loop
    for op in ast_res.io_in_loop_operations:
        line_num = op["line"]
        snippet = lines[line_num - 1].strip() if 0 < line_num <= len(lines) else op["call"]
        findings.append(FindingSchema(
            id=str(uuid.uuid4()),
            file_path=file_path,
            line=line_num,
            col=1,
            category="scalability",
            severity="HIGH",
            title="Repeated I/O Operation Inside Loop",
            description=f"File system or process I/O '{op['call']}' executed inside an iterative loop.",
            technical_explanation=(
                "Disk or IPC I/O calls inside a loop incur repetitive context switching and file descriptor overhead. "
                "This creates disk I/O bottlenecks and prevents CPU pipelining under moderate request loads."
            ),
            evidence=f"Line {line_num}: {snippet}",
            recommendation="Read the necessary data into memory or a buffer prior to iteration, or batch file writes together using a buffered writer.",
            tool_source="smell_detector"
        ))

    # 3. Long Functions / Methods (> 50 LOC)
    all_funcs = list(ast_res.functions)
    for cls in ast_res.classes:
        all_funcs.extend(cls.methods)

    for fn in all_funcs:
        if fn.loc > 50:
            severity = "CRITICAL" if fn.loc > 120 else "HIGH" if fn.loc > 80 else "MEDIUM"
            findings.append(FindingSchema(
                id=str(uuid.uuid4()),
                file_path=file_path,
                line=fn.line,
                col=1,
                end_line=fn.end_line,
                category="code_smell",
                severity=severity,
                title=f"Long Function: '{fn.name}' ({fn.loc} lines)",
                description=f"Function '{fn.name}' is {fn.loc} lines long, exceeding clean code thresholds.",
                technical_explanation=(
                    "Long methods violate Single Responsibility Principle (SRP). They exhibit high cognitive complexity, "
                    "are prone to regression during bug fixes, and are extremely challenging to unit test thoroughly."
                ),
                evidence=f"Function defined at line {fn.line} spans {fn.loc} lines up to line {fn.end_line}.",
                recommendation="Decompose the function into smaller, single-purpose helper functions using the Extract Method refactoring pattern.",
                tool_source="smell_detector"
            ))

        # 4. Excessive Parameters (> 5 arguments)
        if fn.arg_count > 5:
            findings.append(FindingSchema(
                id=str(uuid.uuid4()),
                file_path=file_path,
                line=fn.line,
                col=1,
                end_line=fn.end_line,
                category="code_smell",
                severity="MEDIUM",
                title=f"Excessive Function Parameters: '{fn.name}' ({fn.arg_count} params)",
                description=f"Function '{fn.name}' accepts {fn.arg_count} parameters.",
                technical_explanation=(
                    "Methods with many parameters indicate high coupling and lack of conceptual abstraction. "
                    "Call sites become error-prone due to positional argument confusion."
                ),
                evidence=f"Function '{fn.name}' defined with {fn.arg_count} positional/keyword arguments.",
                recommendation="Group related parameters into a dedicated domain object, Pydantic model, or dataclass (Introduce Parameter Object).",
                tool_source="smell_detector"
            ))

        # 5. Excessive Cyclomatic Complexity per Function (> 10)
        if fn.complexity > 10:
            severity = "CRITICAL" if fn.complexity > 20 else "HIGH"
            findings.append(FindingSchema(
                id=str(uuid.uuid4()),
                file_path=file_path,
                line=fn.line,
                col=1,
                end_line=fn.end_line,
                category="complexity",
                severity=severity,
                title=f"High Cyclomatic Complexity in '{fn.name}' (Complexity: {fn.complexity})",
                description=f"Function '{fn.name}' has a McCabe cyclomatic complexity of {fn.complexity}.",
                technical_explanation=(
                    f"A cyclomatic complexity of {fn.complexity} implies at least {fn.complexity} linearly independent paths through the code. "
                    "Achieving adequate branch coverage in automated unit testing requires an unmanageable matrix of test cases."
                ),
                evidence=f"Function '{fn.name}' has {fn.complexity} control flow branches.",
                recommendation="Replace nested conditional branches with polymorphism, strategy pattern, lookup tables, or guard clauses.",
                tool_source="ast"
            ))

    # 6. Deep Nesting (> 4 levels)
    if ast_res.max_nesting_depth > 4:
        severity = "HIGH" if ast_res.max_nesting_depth >= 6 else "MEDIUM"
        findings.append(FindingSchema(
            id=str(uuid.uuid4()),
            file_path=file_path,
            line=1,
            col=1,
            category="code_smell",
            severity=severity,
            title=f"Excessive Control Flow Nesting (Max Depth: {ast_res.max_nesting_depth})",
            description=f"File contains code blocks nested {ast_res.max_nesting_depth} levels deep.",
            technical_explanation=(
                "Deeply nested control structures (the 'Arrow Anti-Pattern') severely increase mental tax for developers, "
                "leading to edge-case bugs and untested logic branches."
            ),
            evidence=f"Max nesting level detected: {ast_res.max_nesting_depth}",
            recommendation="Invert conditions and use early returns/guard clauses to flatten control flow.",
            tool_source="smell_detector"
        ))

    # 7. Large Classes (> 300 LOC or > 12 methods)
    for cls in ast_res.classes:
        if cls.loc > 250 or cls.method_count > 12:
            findings.append(FindingSchema(
                id=str(uuid.uuid4()),
                file_path=file_path,
                line=cls.line,
                col=1,
                end_line=cls.end_line,
                category="code_smell",
                severity="HIGH",
                title=f"Large Class / God Class Candidate: '{cls.name}' ({cls.loc} LOC, {cls.method_count} methods)",
                description=f"Class '{cls.name}' contains {cls.loc} lines and {cls.method_count} methods.",
                technical_explanation=(
                    "God classes aggregate disproportionate domain responsibilities. They centralize logic and create tight coupling across the entire codebase, "
                    "reducing modularity and testability."
                ),
                evidence=f"Class '{cls.name}' at line {cls.line} spans {cls.loc} lines with {cls.method_count} methods.",
                recommendation="Split the class into specialized collaborators following SRP and composition over inheritance.",
                tool_source="smell_detector"
            ))

    # 8. Broad Exception Handling (except: or except Exception:)
    for exc in ast_res.broad_exceptions:
        findings.append(FindingSchema(
            id=str(uuid.uuid4()),
            file_path=file_path,
            line=exc["line"],
            col=exc["col"],
            category="code_smell",
            severity="MEDIUM",
            title="Broad Exception Handling ('except Exception:' or bare 'except:')",
            description="Catching generic Exception or using a bare except clause suppresses all errors indiscriminately.",
            technical_explanation=(
                "Broad catch blocks obscure unexpected bugs, including SystemExit, KeyboardInterrupt, or logic faults. "
                "They frequently result in silent failures, corrupted internal state, or untraceable production bugs."
            ),
            evidence=f"Line {exc['line']}: {exc['type']}",
            recommendation="Catch specific, expected exception classes (e.g. ValueError, KeyError, IOError) and log the stack trace with logger.exception().",
            tool_source="smell_detector"
        ))

    # 9. Global Mutable State
    for gm in ast_res.global_mutations:
        findings.append(FindingSchema(
            id=str(uuid.uuid4()),
            file_path=file_path,
            line=gm["line"],
            col=1,
            category="code_smell",
            severity="HIGH",
            title=f"Global State Mutation: Variable '{gm['name']}'",
            description=f"Function '{gm['function']}' modifies global variable '{gm['name']}'.",
            technical_explanation=(
                "Modifying global state introduces non-deterministic side effects, violates idempotency, "
                "and makes concurrent/multithreaded execution hazardous due to race conditions."
            ),
            evidence=f"Line {gm['line']}: 'global {gm['name']}' inside function '{gm['function']}'",
            recommendation="Encapsulate mutable state in class instances, session contexts, or pass values explicitly as parameters and return values.",
            tool_source="smell_detector"
        ))

    # 10. Hardcoded Secrets Detection
    for line_idx, line in enumerate(lines, start=1):
        for pattern, pattern_name in SECRET_PATTERNS:
            if pattern.search(line):
                findings.append(FindingSchema(
                    id=str(uuid.uuid4()),
                    file_path=file_path,
                    line=line_idx,
                    col=1,
                    category="security",
                    severity="CRITICAL",
                    title=f"Hardcoded Credential / Secret Detected ({pattern_name})",
                    description=f"Found potential plaintext secret or API key matching pattern '{pattern_name}'.",
                    technical_explanation=(
                        "Committing hardcoded secrets or API credentials into source code allows unauthorized access, "
                        "data breaches, and potential infrastructure compromise when repositories are pushed to version control."
                    ),
                    evidence=f"Line {line_idx}: {line.strip()[:60]}...",
                    recommendation="Remove the hardcoded secret immediately. Store credentials in environment variables or a dedicated secrets manager (e.g., Vault, AWS Secrets Manager).",
                    tool_source="security_scanner"
                ))

    # 11. High Coupling (> 15 imports or instability extremes)
    if len(ast_res.imports) > 15:
        findings.append(FindingSchema(
            id=str(uuid.uuid4()),
            file_path=file_path,
            line=1,
            col=1,
            category="architecture",
            severity="MEDIUM",
            title=f"High Efferent Coupling: {len(ast_res.imports)} Module Imports",
            description=f"Module imports {len(ast_res.imports)} external/internal modules.",
            technical_explanation=(
                "Modules with an excessive number of dependencies are brittle; any breaking change in any dependency "
                "cascades into this file. It often signals a lack of cohesive boundary."
            ),
            evidence=f"File contains {len(ast_res.imports)} distinct import statements.",
            recommendation="Decouple logic by introducing interfaces, facade patterns, or event-driven messages.",
            tool_source="smell_detector"
        ))

    return findings
