import uuid
from typing import List, Dict, Any
from app.analyzer.ast_parser import AstParseResult

def generate_failure_paths(
    parsed_files: Dict[str, AstParseResult],
    file_complexities: Dict[str, Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Generates realistic, static heuristic-based failure propagation chains
    formatted as React Flow nodes and edges.
    """
    failure_paths = []

    # 1. Check for DB in Loop (N+1 Failure Path)
    db_loop_files = [f for f, res in parsed_files.items() if res.db_in_loop_operations]
    if db_loop_files:
        primary_file = db_loop_files[0]
        ops = parsed_files[primary_file].db_in_loop_operations
        op_name = ops[0]["call"]
        op_line = ops[0]["line"]

        nodes = [
            {
                "id": "node-1",
                "type": "input",
                "data": {"label": "Client API Request\n(Concurrent Traffic Spike)", "role": "trigger"},
                "position": {"x": 50, "y": 150},
                "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #3b82f6", "borderRadius": "8px", "padding": "10px"}
            },
            {
                "id": "node-2",
                "data": {"label": f"Service Handler\n{primary_file}:L{op_line}", "role": "handler"},
                "position": {"x": 280, "y": 150},
                "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #64748b", "borderRadius": "8px", "padding": "10px"}
            },
            {
                "id": "node-3",
                "data": {"label": f"Iterative Query Loop\n('{op_name}' x N items)", "role": "bottleneck"},
                "position": {"x": 520, "y": 150},
                "style": {"background": "#451a03", "color": "#fef3c7", "border": "2px solid #f59e0b", "borderRadius": "8px", "padding": "10px"}
            },
            {
                "id": "node-4",
                "data": {"label": "Database Connection Pool\n(Max Connections Exhausted)", "role": "saturation"},
                "position": {"x": 770, "y": 150},
                "style": {"background": "#450a0a", "color": "#fecaca", "border": "2px solid #ef4444", "borderRadius": "8px", "padding": "10px"}
            },
            {
                "id": "node-5",
                "type": "output",
                "data": {"label": "Service Degradation\n(HTTP 504 Gateway Timeout)", "role": "failure"},
                "position": {"x": 1020, "y": 150},
                "style": {"background": "#7f1d1d", "color": "#ffffff", "border": "2px solid #dc2626", "borderRadius": "8px", "padding": "10px"}
            }
        ]

        edges = [
            {"id": "e1-2", "source": "node-1", "target": "node-2", "label": "HTTP POST / Orders", "animated": True, "style": {"stroke": "#94a3b8"}},
            {"id": "e2-3", "source": "node-2", "target": "node-3", "label": "Invokes loop over items", "animated": True, "style": {"stroke": "#f59e0b"}},
            {"id": "e3-4", "source": "node-3", "target": "node-4", "label": "O(N) synchronous socket queries", "animated": True, "style": {"stroke": "#ef4444", "strokeWidth": 2}},
            {"id": "e4-5", "source": "node-4", "target": "node-5", "label": "Connection pool timeout (>30s)", "animated": True, "style": {"stroke": "#dc2626", "strokeWidth": 3}}
        ]

        failure_paths.append({
            "id": str(uuid.uuid4()),
            "title": "Database Connection Exhaustion via Loop Querying",
            "description": f"Potential cascading bottleneck caused by synchronous database execution '{op_name}' inside loop in {primary_file}.",
            "trigger_component": primary_file,
            "bottleneck_type": "N+1 Database Saturation",
            "risk_level": "CRITICAL",
            "nodes": nodes,
            "edges": edges
        })

    # 2. Check for I/O in Loop or Heavy I/O
    io_loop_files = [f for f, res in parsed_files.items() if res.io_in_loop_operations]
    if io_loop_files:
        primary_file = io_loop_files[0]
        ops = parsed_files[primary_file].io_in_loop_operations
        op_name = ops[0]["call"]
        op_line = ops[0]["line"]

        nodes = [
            {
                "id": "io-1",
                "type": "input",
                "data": {"label": "Data Ingestion Batch\n(Large payload upload)", "role": "trigger"},
                "position": {"x": 50, "y": 150},
                "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #3b82f6", "borderRadius": "8px", "padding": "10px"}
            },
            {
                "id": "io-2",
                "data": {"label": f"Processing Pipeline\n{primary_file}:L{op_line}", "role": "handler"},
                "position": {"x": 280, "y": 150},
                "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #64748b", "borderRadius": "8px", "padding": "10px"}
            },
            {
                "id": "io-3",
                "data": {"label": f"Repeated Disk/Network I/O\n('{op_name}' in Loop)", "role": "bottleneck"},
                "position": {"x": 520, "y": 150},
                "style": {"background": "#451a03", "color": "#fef3c7", "border": "2px solid #f59e0b", "borderRadius": "8px", "padding": "10px"}
            },
            {
                "id": "io-4",
                "data": {"label": "Thread Block / Worker Starvation\n(Event Loop Lag)", "role": "saturation"},
                "position": {"x": 770, "y": 150},
                "style": {"background": "#450a0a", "color": "#fecaca", "border": "2px solid #ef4444", "borderRadius": "8px", "padding": "10px"}
            },
            {
                "id": "io-5",
                "type": "output",
                "data": {"label": "Latency Spike / Dropped Requests\n(Queue Overflow)", "role": "failure"},
                "position": {"x": 1020, "y": 150},
                "style": {"background": "#7f1d1d", "color": "#ffffff", "border": "2px solid #dc2626", "borderRadius": "8px", "padding": "10px"}
            }
        ]

        edges = [
            {"id": "eio1-2", "source": "io-1", "target": "io-2", "label": "Submits batch", "animated": True, "style": {"stroke": "#94a3b8"}},
            {"id": "eio2-3", "source": "io-2", "target": "io-3", "label": "Per-item file write/read", "animated": True, "style": {"stroke": "#f59e0b"}},
            {"id": "eio3-4", "source": "io-3", "target": "io-4", "label": "Synchronous I/O blocks worker", "animated": True, "style": {"stroke": "#ef4444"}},
            {"id": "eio4-5", "source": "io-4", "target": "io-5", "label": "Pending backlog exceeds limit", "animated": True, "style": {"stroke": "#dc2626", "strokeWidth": 2}}
        ]

        failure_paths.append({
            "id": str(uuid.uuid4()),
            "title": "Thread Starvation via Repetitive Synchronous I/O",
            "description": f"Repeated file or process I/O '{op_name}' inside loop in {primary_file} causes event loop blocking and request queue overflow.",
            "trigger_component": primary_file,
            "bottleneck_type": "Synchronous I/O Saturation",
            "risk_level": "HIGH",
            "nodes": nodes,
            "edges": edges
        })

    # 3. High Complexity / CPU Hotspot Path
    high_comp_files = [f for f, c in file_complexities.items() if c["cyclomatic_complexity"] >= 10]
    if high_comp_files:
        primary_file = high_comp_files[0]
        comp_val = file_complexities[primary_file]["cyclomatic_complexity"]

        nodes = [
            {
                "id": "cpu-1",
                "type": "input",
                "data": {"label": "High Throughput Workload\n(Complex Requests)", "role": "trigger"},
                "position": {"x": 50, "y": 150},
                "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #3b82f6", "borderRadius": "8px", "padding": "10px"}
            },
            {
                "id": "cpu-2",
                "data": {"label": f"Complex Computation\n{primary_file} (CC: {comp_val})", "role": "handler"},
                "position": {"x": 280, "y": 150},
                "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #f59e0b", "borderRadius": "8px", "padding": "10px"}
            },
            {
                "id": "cpu-3",
                "data": {"label": "Branch Misprediction & CPU Saturation\n(100% Core Utilization)", "role": "bottleneck"},
                "position": {"x": 520, "y": 150},
                "style": {"background": "#451a03", "color": "#fef3c7", "border": "2px solid #f59e0b", "borderRadius": "8px", "padding": "10px"}
            },
            {
                "id": "cpu-4",
                "data": {"label": "Thread Pool Saturation\n(Worker Backpressure)", "role": "saturation"},
                "position": {"x": 770, "y": 150},
                "style": {"background": "#450a0a", "color": "#fecaca", "border": "2px solid #ef4444", "borderRadius": "8px", "padding": "10px"}
            },
            {
                "id": "cpu-5",
                "type": "output",
                "data": {"label": "Unresponsive Healthcheck\n(Container Restart / Pod Eviction)", "role": "failure"},
                "position": {"x": 1020, "y": 150},
                "style": {"background": "#7f1d1d", "color": "#ffffff", "border": "2px solid #dc2626", "borderRadius": "8px", "padding": "10px"}
            }
        ]

        edges = [
            {"id": "ecpu1-2", "source": "cpu-1", "target": "cpu-2", "label": "High request volume", "animated": True, "style": {"stroke": "#94a3b8"}},
            {"id": "ecpu2-3", "source": "cpu-2", "target": "cpu-3", "label": "High branch entropy", "animated": True, "style": {"stroke": "#f59e0b"}},
            {"id": "ecpu3-4", "source": "cpu-3", "target": "cpu-4", "label": "Exhausts CPU time slices", "animated": True, "style": {"stroke": "#ef4444"}},
            {"id": "ecpu4-5", "source": "cpu-4", "target": "cpu-5", "label": "Liveness probe fails", "animated": True, "style": {"stroke": "#dc2626", "strokeWidth": 2}}
        ]

        failure_paths.append({
            "id": str(uuid.uuid4()),
            "title": "CPU Exhaustion & Pod Eviction via Complex Branching",
            "description": f"High cyclomatic complexity ({comp_val}) in {primary_file} causes high CPU utilization under concurrent load, threatening liveness probe timeouts.",
            "trigger_component": primary_file,
            "bottleneck_type": "CPU Branching Saturation",
            "risk_level": "HIGH",
            "nodes": nodes,
            "edges": edges
        })

    # Default baseline failure path if code is very clean
    if not failure_paths:
        nodes = [
            {
                "id": "base-1",
                "type": "input",
                "data": {"label": "Client Traffic\n(Standard Operation)", "role": "trigger"},
                "position": {"x": 50, "y": 150},
                "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #3b82f6", "borderRadius": "8px", "padding": "10px"}
            },
            {
                "id": "base-2",
                "data": {"label": "Application Handlers\n(Modular Architecture)", "role": "handler"},
                "position": {"x": 350, "y": 150},
                "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #10b981", "borderRadius": "8px", "padding": "10px"}
            },
            {
                "id": "base-3",
                "type": "output",
                "data": {"label": "Stable Execution\n(No Severe Failure Chain Detected)", "role": "success"},
                "position": {"x": 650, "y": 150},
                "style": {"background": "#064e3b", "color": "#a7f3d0", "border": "2px solid #10b981", "borderRadius": "8px", "padding": "10px"}
            }
        ]
        edges = [
            {"id": "eb1-2", "source": "base-1", "target": "base-2", "label": "Handles requests", "animated": True, "style": {"stroke": "#10b981"}},
            {"id": "eb2-3", "source": "base-2", "target": "base-3", "label": "Clean execution flow", "animated": True, "style": {"stroke": "#10b981"}}
        ]
        failure_paths.append({
            "id": str(uuid.uuid4()),
            "title": "Healthy Execution Flow (Low Failure Risk)",
            "description": "Static code analysis detected no severe N+1 database queries, unbounded loops, or thread-blocking anti-patterns.",
            "trigger_component": "All Modules",
            "bottleneck_type": "None Detected",
            "risk_level": "LOW",
            "nodes": nodes,
            "edges": edges
        })

    return failure_paths
