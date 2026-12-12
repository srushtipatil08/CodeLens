from typing import Dict, List, Any
from app.analyzer.ast_parser import AstParseResult
from app.schemas import WorkloadScenarioResult, ScalabilitySimulationResponse

SCENARIO_LOADS = [100, 1000, 10000, 100000]

def simulate_scalability_workloads(
    parsed_files: Dict[str, AstParseResult],
    file_complexities: Dict[str, Dict[str, Any]]
) -> ScalabilitySimulationResponse:
    """
    Evaluates static workload scenarios (100, 1k, 10k, 100k requests) against detected code bottlenecks.
    Transparently models O(N) database-in-loop calls, file I/O operations, and branching complexity.
    """
    total_db_in_loops = sum(len(res.db_in_loop_operations) for res in parsed_files.values())
    total_io_in_loops = sum(len(res.io_in_loop_operations) for res in parsed_files.values())
    total_db_ops = sum(len(res.db_operations) for res in parsed_files.values())
    total_io_ops = sum(len(res.io_operations) for res in parsed_files.values())
    
    avg_complexity = 1.0
    if file_complexities:
        avg_complexity = sum(c["cyclomatic_complexity"] for c in file_complexities.values()) / len(file_complexities)

    # Heuristic average loop item batch size = 8 items per request
    batch_multiplier = 8 if total_db_in_loops > 0 or total_io_in_loops > 0 else 1

    scenarios: List[WorkloadScenarioResult] = []
    primary_bottleneck = "None"

    if total_db_in_loops > 0:
        primary_bottleneck = f"O(N) Database Queries Inside Iteration ({total_db_in_loops} occurrence(s))"
    elif total_io_in_loops > 0:
        primary_bottleneck = f"Synchronous Disk / Network I/O Inside Iteration ({total_io_in_loops} occurrence(s))"
    elif avg_complexity > 10:
        primary_bottleneck = f"High Cyclomatic Branching (Average Complexity {avg_complexity:.1f})"

    for reqs in SCENARIO_LOADS:
        # DB operations projection
        est_db_ops = (reqs * total_db_ops) + (reqs * batch_multiplier * total_db_in_loops)
        # I/O operations projection
        est_io_ops = (reqs * total_io_ops) + (reqs * batch_multiplier * total_io_in_loops)

        # Compute latency risk score (0.0 to 1.0)
        # 10k DB ops begins straining a standard 50-connection pool
        pool_strain = est_db_ops / 20000.0
        io_strain = est_io_ops / 30000.0
        cpu_strain = (avg_complexity / 25.0) * (reqs / 50000.0)

        total_strain = (pool_strain * 0.5) + (io_strain * 0.3) + (cpu_strain * 0.2)
        latency_risk = round(min(max(total_strain, 0.05), 1.0), 3)

        # Categorize tier
        if latency_risk < 0.20:
            tier = "NOMINAL"
            degradation = "Sub-100ms response times expected under typical concurrency."
        elif latency_risk < 0.45:
            tier = "MILD DRIFT"
            degradation = "Minor p95 latency increase (+100-300ms); connection pool absorbs load."
        elif latency_risk < 0.70:
            tier = "MODERATE BACKPRESSURE"
            degradation = "Noticeable thread queuing; p99 latency degrades significantly (+1-3s)."
        elif latency_risk < 0.88:
            tier = "HIGH SATURATION"
            degradation = "Database connection pool saturated; requests queue and start timing out."
        else:
            tier = "CRITICAL FAILURE"
            degradation = "Severe cascading collapse; widespread HTTP 504 gateway timeouts and worker crash."

        bottlenecks = []
        if total_db_in_loops > 0 and reqs >= 1000:
            bottlenecks.append(f"DB in Loop: ~{est_db_ops:,} discrete queries generated across {reqs:,} requests")
        if total_io_in_loops > 0 and reqs >= 10000:
            bottlenecks.append(f"I/O in Loop: ~{est_io_ops:,} file/socket operations saturate file descriptors")
        if avg_complexity > 10 and reqs >= 10000:
            bottlenecks.append(f"High CPU Branching: complexity {avg_complexity:.1f} impedes request throughput")

        notes = (
            f"At {reqs:,} requests, estimated operations scale to {est_db_ops:,} DB queries and {est_io_ops:,} I/O calls. "
            f"Risk Tier: {tier}."
        )

        scenarios.append(WorkloadScenarioResult(
            request_count=reqs,
            estimated_db_operations=est_db_ops,
            estimated_io_operations=est_io_ops,
            latency_risk_score=latency_risk,
            risk_tier=tier,
            projected_degradation=degradation,
            bottlenecks=bottlenecks,
            notes=notes
        ))

    rec_summary = (
        "Replace synchronous in-loop operations with bulk SQL queries or an asynchronous job queue "
        "to flatten operation growth from O(N) to O(1) per request batch."
        if (total_db_in_loops > 0 or total_io_in_loops > 0) else
        "Current architecture scales predictably with no major O(N) iterative I/O bottlenecks detected."
    )

    return ScalabilitySimulationResponse(
        scenarios=scenarios,
        primary_bottleneck=primary_bottleneck,
        recommendation_summary=rec_summary,
        is_heuristic_simulation=True
    )
