import ast
import re
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field

@dataclass
class FunctionInfo:
    name: str
    line: int
    end_line: int
    arg_count: int
    loc: int
    complexity: int
    nesting_depth: int
    has_db_call: bool = False
    has_io_call: bool = False
    is_method: bool = False
    calls: List[str] = field(default_factory=list)

@dataclass
class ClassInfo:
    name: str
    line: int
    end_line: int
    loc: int
    method_count: int
    methods: List[FunctionInfo] = field(default_factory=list)

@dataclass
class AstParseResult:
    file_path: str
    is_valid: bool
    error_message: Optional[str] = None
    
    loc: int = 0
    lloc: int = 0
    blank_lines: int = 0
    comment_lines: int = 0
    
    classes: List[ClassInfo] = field(default_factory=list)
    functions: List[FunctionInfo] = field(default_factory=list)
    
    imports: List[str] = field(default_factory=list)
    internal_imports: List[str] = field(default_factory=list)
    external_imports: List[str] = field(default_factory=list)
    
    loop_count: int = 0
    conditional_count: int = 0
    try_except_count: int = 0
    call_count: int = 0
    
    max_nesting_depth: int = 0
    cyclomatic_complexity: int = 1
    
    io_operations: List[Dict[str, Any]] = field(default_factory=list)
    db_operations: List[Dict[str, Any]] = field(default_factory=list)
    db_in_loop_operations: List[Dict[str, Any]] = field(default_factory=list)
    io_in_loop_operations: List[Dict[str, Any]] = field(default_factory=list)
    
    global_mutations: List[Dict[str, Any]] = field(default_factory=list)
    broad_exceptions: List[Dict[str, Any]] = field(default_factory=list)

# Common I/O indicators
IO_CALL_PATTERNS = {
    "open", "read", "write", "readline", "readlines",
    "os.system", "os.popen", "subprocess.run", "subprocess.Popen", "subprocess.call",
    "socket.socket", "send", "recv"
}

# Common Database / Network API indicators
DB_API_PATTERNS = {
    "execute", "executemany", "cursor", "commit", "rollback",
    "query", "filter", "filter_by", "all", "first",
    "session.add", "session.delete", "session.commit",
    "requests.get", "requests.post", "requests.put", "requests.delete", "requests.patch",
    "httpx.get", "httpx.post", "aiohttp.get", "aiohttp.post", "urllib.request.urlopen"
}

class CodeAstVisitor(ast.NodeVisitor):
    def __init__(self, source_code: str, file_path: str):
        self.source_code = source_code
        self.file_path = file_path
        self.lines = source_code.splitlines()
        
        self.classes: List[ClassInfo] = []
        self.functions: List[FunctionInfo] = []
        self.imports: List[str] = []
        
        self.loop_count = 0
        self.conditional_count = 0
        self.try_except_count = 0
        self.call_count = 0
        
        self.max_nesting_depth = 0
        self.current_nesting = 0
        
        self.cyclomatic_complexity = 1
        
        self.io_operations: List[Dict[str, Any]] = []
        self.db_operations: List[Dict[str, Any]] = []
        self.db_in_loop_operations: List[Dict[str, Any]] = []
        self.io_in_loop_operations: List[Dict[str, Any]] = []
        
        self.global_mutations: List[Dict[str, Any]] = []
        self.broad_exceptions: List[Dict[str, Any]] = []
        
        # State tracking during traversal
        self.loop_depth = 0
        self.current_class: Optional[ClassInfo] = None
        self.current_function: Optional[FunctionInfo] = None

    def _get_call_name(self, node: ast.Call) -> str:
        if isinstance(node.func, ast.Name):
            return node.func.id
        elif isinstance(node.func, ast.Attribute):
            val = ""
            if isinstance(node.func.value, ast.Name):
                val = node.func.value.id + "."
            elif isinstance(node.func.value, ast.Attribute):
                val = "... "
            return val + node.func.attr
        return ""

    def visit_ClassDef(self, node: ast.ClassDef):
        loc = (getattr(node, 'end_lineno', node.lineno) - node.lineno) + 1
        class_info = ClassInfo(
            name=node.name,
            line=node.lineno,
            end_line=getattr(node, 'end_lineno', node.lineno),
            loc=loc,
            method_count=0
        )
        prev_class = self.current_class
        self.current_class = class_info
        
        self.current_nesting += 1
        self.max_nesting_depth = max(self.max_nesting_depth, self.current_nesting)
        
        self.generic_visit(node)
        
        self.current_nesting -= 1
        self.current_class = prev_class
        self.classes.append(class_info)

    def visit_FunctionDef(self, node: ast.FunctionDef):
        self._handle_function(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        self._handle_function(node)

    def _handle_function(self, node):
        func_loc = (getattr(node, 'end_lineno', node.lineno) - node.lineno) + 1
        func_complexity = 1
        
        # Count branching constructs inside this function for function-level complexity
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor, ast.ExceptHandler, ast.With, ast.Assert)):
                func_complexity += 1
            elif isinstance(child, ast.BoolOp):
                func_complexity += len(child.values) - 1

        func_info = FunctionInfo(
            name=node.name,
            line=node.lineno,
            end_line=getattr(node, 'end_lineno', node.lineno),
            arg_count=len(node.args.args),
            loc=func_loc,
            complexity=func_complexity,
            nesting_depth=self.current_nesting + 1,
            is_method=self.current_class is not None
        )
        
        if self.current_class:
            self.current_class.method_count += 1
            self.current_class.methods.append(func_info)
        else:
            self.functions.append(func_info)

        prev_func = self.current_function
        self.current_function = func_info
        
        self.current_nesting += 1
        self.max_nesting_depth = max(self.max_nesting_depth, self.current_nesting)
        
        self.generic_visit(node)
        
        self.current_nesting -= 1
        self.current_function = prev_func

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            self.imports.append(alias.name)
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom):
        mod = node.module or ""
        for alias in node.names:
            full = f"{mod}.{alias.name}" if mod else alias.name
            self.imports.append(full)
        self.generic_visit(node)

    def visit_For(self, node: ast.For):
        self.loop_count += 1
        self.cyclomatic_complexity += 1
        self.loop_depth += 1
        self.current_nesting += 1
        self.max_nesting_depth = max(self.max_nesting_depth, self.current_nesting)
        
        self.generic_visit(node)
        
        self.loop_depth -= 1
        self.current_nesting -= 1

    def visit_AsyncFor(self, node: ast.AsyncFor):
        self.loop_count += 1
        self.cyclomatic_complexity += 1
        self.loop_depth += 1
        self.current_nesting += 1
        self.max_nesting_depth = max(self.max_nesting_depth, self.current_nesting)
        
        self.generic_visit(node)
        
        self.loop_depth -= 1
        self.current_nesting -= 1

    def visit_While(self, node: ast.While):
        self.loop_count += 1
        self.cyclomatic_complexity += 1
        self.loop_depth += 1
        self.current_nesting += 1
        self.max_nesting_depth = max(self.max_nesting_depth, self.current_nesting)
        
        self.generic_visit(node)
        
        self.loop_depth -= 1
        self.current_nesting -= 1

    def visit_If(self, node: ast.If):
        self.conditional_count += 1
        self.cyclomatic_complexity += 1
        self.current_nesting += 1
        self.max_nesting_depth = max(self.max_nesting_depth, self.current_nesting)
        
        self.generic_visit(node)
        
        self.current_nesting -= 1

    def visit_ExceptHandler(self, node: ast.ExceptHandler):
        self.try_except_count += 1
        self.cyclomatic_complexity += 1
        
        # Check broad exceptions: except: or except Exception:
        is_broad = False
        if node.type is None:
            is_broad = True
        elif isinstance(node.type, ast.Name) and node.type.id in ("Exception", "BaseException"):
            is_broad = True
            
        if is_broad:
            self.broad_exceptions.append({
                "line": node.lineno,
                "col": getattr(node, 'col_offset', 1),
                "type": "bare_except" if node.type is None else "generic_exception"
            })
            
        self.generic_visit(node)

    def visit_BoolOp(self, node: ast.BoolOp):
        # Each boolean 'and' / 'or' adds an execution path
        self.cyclomatic_complexity += len(node.values) - 1
        self.generic_visit(node)

    def visit_Global(self, node: ast.Global):
        for name in node.names:
            self.global_mutations.append({
                "line": node.lineno,
                "name": name,
                "function": self.current_function.name if self.current_function else "module"
            })
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call):
        self.call_count += 1
        call_name = self._get_call_name(node)
        
        if self.current_function:
            self.current_function.calls.append(call_name)
            
        # Detect I/O call
        is_io = any(pattern in call_name for pattern in IO_CALL_PATTERNS)
        if is_io:
            item = {"call": call_name, "line": node.lineno, "in_loop": self.loop_depth > 0}
            self.io_operations.append(item)
            if self.loop_depth > 0:
                self.io_in_loop_operations.append(item)
            if self.current_function:
                self.current_function.has_io_call = True

        # Detect DB / API call
        is_db = any(pattern in call_name for pattern in DB_API_PATTERNS)
        if is_db:
            item = {"call": call_name, "line": node.lineno, "in_loop": self.loop_depth > 0}
            self.db_operations.append(item)
            if self.loop_depth > 0:
                self.db_in_loop_operations.append(item)
            if self.current_function:
                self.current_function.has_db_call = True

        self.generic_visit(node)


def count_lines(source_code: str) -> Dict[str, int]:
    lines = source_code.splitlines()
    total_loc = len(lines)
    blank_lines = 0
    comment_lines = 0
    lloc = 0
    
    in_multiline_comment = False
    for line in lines:
        stripped = line.strip()
        if not stripped:
            blank_lines += 1
            continue
            
        if stripped.startswith('"""') or stripped.startswith("'''"):
            if stripped.count('"""') == 2 or stripped.count("'''") == 2:
                comment_lines += 1
                continue
            in_multiline_comment = not in_multiline_comment
            comment_lines += 1
            continue
            
        if in_multiline_comment:
            comment_lines += 1
            if '"""' in stripped or "'''" in stripped:
                in_multiline_comment = False
            continue
            
        if stripped.startswith('#'):
            comment_lines += 1
            continue
            
        lloc += 1
        
    return {
        "loc": total_loc,
        "lloc": lloc,
        "blank_lines": blank_lines,
        "comment_lines": comment_lines
    }


def parse_python_file(file_path: str, source_code: str) -> AstParseResult:
    line_counts = count_lines(source_code)
    
    try:
        tree = ast.parse(source_code, filename=file_path)
    except SyntaxError as e:
        return AstParseResult(
            file_path=file_path,
            is_valid=False,
            error_message=f"SyntaxError at line {e.lineno}, col {e.offset}: {e.msg}",
            loc=line_counts["loc"],
            lloc=line_counts["lloc"],
            blank_lines=line_counts["blank_lines"],
            comment_lines=line_counts["comment_lines"]
        )
    except Exception as e:
        return AstParseResult(
            file_path=file_path,
            is_valid=False,
            error_message=f"AST parse failure: {str(e)}",
            loc=line_counts["loc"],
            lloc=line_counts["lloc"],
            blank_lines=line_counts["blank_lines"],
            comment_lines=line_counts["comment_lines"]
        )
        
    visitor = CodeAstVisitor(source_code, file_path)
    visitor.visit(tree)
    
    return AstParseResult(
        file_path=file_path,
        is_valid=True,
        loc=line_counts["loc"],
        lloc=line_counts["lloc"],
        blank_lines=line_counts["blank_lines"],
        comment_lines=line_counts["comment_lines"],
        classes=visitor.classes,
        functions=visitor.functions,
        imports=list(set(visitor.imports)),
        loop_count=visitor.loop_count,
        conditional_count=visitor.conditional_count,
        try_except_count=visitor.try_except_count,
        call_count=visitor.call_count,
        max_nesting_depth=visitor.max_nesting_depth,
        cyclomatic_complexity=visitor.cyclomatic_complexity,
        io_operations=visitor.io_operations,
        db_operations=visitor.db_operations,
        db_in_loop_operations=visitor.db_in_loop_operations,
        io_in_loop_operations=visitor.io_in_loop_operations,
        global_mutations=visitor.global_mutations,
        broad_exceptions=visitor.broad_exceptions
    )
