"""CSV export for test results."""
import csv
import io
from ..core.models import TestRun


def export(run: TestRun) -> str:
    """Export test results to CSV."""
    output = io.StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow([
        "Module", "Test Class", "Test Method", "Status",
        "Duration (ms)", "Queries", "Error Message"
    ])

    # Data
    for r in run.results:
        writer.writerow([
            r.module,
            r.test_class,
            r.test_method,
            r.status.value,
            r.duration_ms or "",
            r.queries or "",
            r.error_message or ""
        ])

    return output.getvalue()
