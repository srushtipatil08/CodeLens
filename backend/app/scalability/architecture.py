import uuid
from typing import Dict, List, Any
from app.analyzer.ast_parser import AstParseResult

def generate_architecture_recommendations(
    parsed_files: Dict[str, AstParseResult],
    dep_analysis: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """
    Analyzes structural and communication patterns in the code to propose
    modern scalable architecture alternatives with interactive React Flow graphs.
    """
    recommendations = []
    
    total_db_in_loops = sum(len(res.db_in_loop_operations) for res in parsed_files.values())
    total_io_in_loops = sum(len(res.io_in_loop_operations) for res in parsed_files.values())
    file_metrics = dep_analysis.get("file_metrics", {})
    high_coupling_files = [f for f, m in file_metrics.items() if (m["efferent_coupling"] + m["afferent_coupling"]) >= 4]

    # Pattern 1: Synchronous Processing Monolith -> Decoupled Asynchronous Queue & Worker Pattern
    if total_db_in_loops > 0 or total_io_in_loops > 0 or len(parsed_files) >= 3:
        current_graph = {
            "nodes": [
                {"id": "c-client", "type": "input", "data": {"label": "Client / Frontend"}, "position": {"x": 50, "y": 100}, "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #3b82f6", "borderRadius": "8px", "padding": "8px"}},
                {"id": "c-api", "data": {"label": "Synchronous API Handler\n(Single Process)"}, "position": {"x": 260, "y": 100}, "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #ef4444", "borderRadius": "8px", "padding": "8px"}},
                {"id": "c-db", "data": {"label": "Relational Database\n(O(N) Loop Queries)"}, "position": {"x": 490, "y": 60}, "style": {"background": "#450a0a", "color": "#fecaca", "border": "2px solid #dc2626", "borderRadius": "8px", "padding": "8px"}},
                {"id": "c-ext", "type": "output", "data": {"label": "External Service / Disk I/O\n(Blocking Calls)"}, "position": {"x": 490, "y": 160}, "style": {"background": "#451a03", "color": "#fef3c7", "border": "2px solid #f59e0b", "borderRadius": "8px", "padding": "8px"}}
            ],
            "edges": [
                {"id": "ce-1", "source": "c-client", "target": "c-api", "label": "HTTP Req", "animated": True},
                {"id": "ce-2", "source": "c-api", "target": "c-db", "label": "Iterative Query", "animated": True, "style": {"stroke": "#ef4444"}},
                {"id": "ce-3", "source": "c-api", "target": "c-ext", "label": "Synchronous Wait", "animated": True, "style": {"stroke": "#f59e0b"}}
            ]
        }

        proposed_graph = {
            "nodes": [
                {"id": "p-client", "type": "input", "data": {"label": "Client / Frontend"}, "position": {"x": 50, "y": 120}, "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #3b82f6", "borderRadius": "8px", "padding": "8px"}},
                {"id": "p-api", "data": {"label": "Stateless API Gateway\n(Fast Ack < 25ms)"}, "position": {"x": 260, "y": 120}, "style": {"background": "#064e3b", "color": "#a7f3d0", "border": "2px solid #10b981", "borderRadius": "8px", "padding": "8px"}},
                {"id": "p-queue", "data": {"label": "Message Broker\n(Redis / RabbitMQ)"}, "position": {"x": 480, "y": 60}, "style": {"background": "#1e293b", "color": "#93c5fd", "border": "2px solid #3b82f6", "borderRadius": "8px", "padding": "8px"}},
                {"id": "p-cache", "data": {"label": "Cache Layer\n(Redis Read-Through)"}, "position": {"x": 480, "y": 180}, "style": {"background": "#1e293b", "color": "#fef08a", "border": "2px solid #eab308", "borderRadius": "8px", "padding": "8px"}},
                {"id": "p-worker", "data": {"label": "Async Worker Pool\n(Celery / Background Tasks)"}, "position": {"x": 700, "y": 60}, "style": {"background": "#064e3b", "color": "#a7f3d0", "border": "2px solid #10b981", "borderRadius": "8px", "padding": "8px"}},
                {"id": "p-db", "type": "output", "data": {"label": "Database Cluster\n(Bulk Batch Writes)"}, "position": {"x": 920, "y": 60}, "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #64748b", "borderRadius": "8px", "padding": "8px"}},
                {"id": "p-ext", "type": "output", "data": {"label": "External I/O / Services\n(Retry with Backoff)"}, "position": {"x": 920, "y": 180}, "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #64748b", "borderRadius": "8px", "padding": "8px"}}
            ],
            "edges": [
                {"id": "pe-1", "source": "p-client", "target": "p-api", "label": "HTTP Request", "animated": True},
                {"id": "pe-2", "source": "p-api", "target": "p-cache", "label": "Cached Lookup", "style": {"stroke": "#eab308"}},
                {"id": "pe-3", "source": "p-api", "target": "p-queue", "label": "Enqueue Job", "animated": True, "style": {"stroke": "#3b82f6"}},
                {"id": "pe-4", "source": "p-queue", "target": "p-worker", "label": "Worker Consumption", "animated": True, "style": {"stroke": "#10b981"}},
                {"id": "pe-5", "source": "p-worker", "target": "p-db", "label": "Batched Bulk SQL", "style": {"stroke": "#10b981"}},
                {"id": "pe-6", "source": "p-worker", "target": "p-ext", "label": "Non-blocking dispatch", "style": {"stroke": "#64748b"}}
            ]
        }

        recommendations.append({
            "id": str(uuid.uuid4()),
            "title": "Decoupled Asynchronous Queue & Worker Architecture",
            "pattern_detected": "Synchronous Monolithic Request-Response with Inline I/O & In-Loop Queries",
            "why_it_matters": (
                "When API handlers synchronously execute intensive operations (database query loops, disk I/O, external network calls), "
                "the web server worker remains blocked until completion. Under sudden traffic spikes, available worker threads become exhausted, "
                "resulting in rapid queue buildup and 504 Gateway Timeouts."
            ),
            "engineering_principle": "Asynchronous Processing & Event-Driven Decoupling",
            "recommendation_text": (
                "1. Offload heavy computation and in-loop queries to asynchronous background tasks (e.g. Celery or ARQ).\n"
                "2. Introduce a high-throughput message queue (Redis / RabbitMQ / SQS) to buffer incoming work.\n"
                "3. Return immediate HTTP 202 Accepted with a task ID to client callers.\n"
                "4. Adopt bulk query operations (SELECT WHERE id IN (...)) in the worker layer to collapse N+1 calls into single queries."
            ),
            "current_graph": current_graph,
            "proposed_graph": proposed_graph
        })

    # Pattern 2: High Coupling -> Modular Clean Architecture / Repository Pattern
    if high_coupling_files:
        current_graph_mod = {
            "nodes": [
                {"id": "cm-router", "type": "input", "data": {"label": "API Router"}, "position": {"x": 50, "y": 100}, "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #3b82f6", "borderRadius": "8px", "padding": "8px"}},
                {"id": "cm-god", "data": {"label": f"Tightly Coupled Module\n{high_coupling_files[0]}"}, "position": {"x": 280, "y": 100}, "style": {"background": "#450a0a", "color": "#fecaca", "border": "2px solid #ef4444", "borderRadius": "8px", "padding": "8px"}},
                {"id": "cm-rawdb", "type": "output", "data": {"label": "Direct Raw SQL / Driver"}, "position": {"x": 520, "y": 100}, "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #64748b", "borderRadius": "8px", "padding": "8px"}}
            ],
            "edges": [
                {"id": "cme-1", "source": "cm-router", "target": "cm-god", "label": "Direct Call", "animated": True},
                {"id": "cme-2", "source": "cm-god", "target": "cm-rawdb", "label": "Hardcoded Query", "style": {"stroke": "#ef4444"}}
            ]
        }

        proposed_graph_mod = {
            "nodes": [
                {"id": "pm-router", "type": "input", "data": {"label": "Controller / Router Layer"}, "position": {"x": 50, "y": 100}, "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #3b82f6", "borderRadius": "8px", "padding": "8px"}},
                {"id": "pm-service", "data": {"label": "Domain Service Layer\n(Pure Business Logic)"}, "position": {"x": 280, "y": 100}, "style": {"background": "#064e3b", "color": "#a7f3d0", "border": "2px solid #10b981", "borderRadius": "8px", "padding": "8px"}},
                {"id": "pm-repo", "data": {"label": "Repository Interface\n(Data Access Layer)"}, "position": {"x": 510, "y": 100}, "style": {"background": "#1e293b", "color": "#93c5fd", "border": "2px solid #3b82f6", "borderRadius": "8px", "padding": "8px"}},
                {"id": "pm-db", "type": "output", "data": {"label": "ORM / Database Driver\n(Unit of Work)"}, "position": {"x": 740, "y": 100}, "style": {"background": "#1e293b", "color": "#f8fafc", "border": "2px solid #64748b", "borderRadius": "8px", "padding": "8px"}}
            ],
            "edges": [
                {"id": "pme-1", "source": "pm-router", "target": "pm-service", "label": "DTO Input", "animated": True},
                {"id": "pme-2", "source": "pm-service", "target": "pm-repo", "label": "Domain Query", "animated": True, "style": {"stroke": "#10b981"}},
                {"id": "pme-3", "source": "pm-repo", "target": "pm-db", "label": "Optimized SQL", "style": {"stroke": "#3b82f6"}}
            ]
        }

        recommendations.append({
            "id": str(uuid.uuid4()),
            "title": "Layered Service-Repository Pattern",
            "pattern_detected": f"High Coupling and Direct Data Access in '{high_coupling_files[0]}'",
            "why_it_matters": (
                "Directly embedding database queries, business rules, and HTTP serialization into a single module creates rigid dependencies. "
                "Modifying schemas or business logic forces code updates across multiple layers and complicates test isolation."
            ),
            "engineering_principle": "Separation of Concerns & Dependency Inversion (Clean Architecture)",
            "recommendation_text": (
                "1. Segregate controllers, domain services, and repository layers.\n"
                "2. Define abstract repository interfaces so data access is swappable and testable with mock implementations.\n"
                "3. Enforce unidirectional dependency flow: Controllers -> Domain Services -> Repositories."
            ),
            "current_graph": current_graph_mod,
            "proposed_graph": proposed_graph_mod
        })

    return recommendations
