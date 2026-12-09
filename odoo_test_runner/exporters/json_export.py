"""JSON export for test results."""
import json
from ..core.models import TestRun


def export(run: TestRun) -> str:
    """Export test results to JSON."""
    data = {
        "run_id": run.id,
        "container": run.container,
        "test_tags": run.test_tags,
        "started_at": run.started_at.isoformat(),
        "finished_at": run.finished_at.isoformat() if run.finished_at else None,
        "status": run.status.value,
        "summary": {
            "total": run.total_count,
            "passed": run.passed_count,
            "failed": run.failed_count,
            "errors": run.error_count,
            "skipped": run.skipped_count,
        },
        "results": [
            {
                "module": r.module,
                "test_class": r.test_class,
                "test_method": r.test_method,
                "status": r.status.value,
                "duration_ms": r.duration_ms,
                "queries": r.queries,
                "error_message": r.error_message,
                "skip_reason": r.skip_reason,
                "failure_file": r.failure_file,
                "failure_line": r.failure_line,
                "sub_results": [
                    {"name": s.name, "status": s.status.value, "message": s.message}
                    for s in r.sub_results
                ],
            }
            for r in run.results
        ]
    }
    return json.dumps(data, indent=2)
