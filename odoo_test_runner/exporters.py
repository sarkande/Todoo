import csv
import json
import io
from datetime import datetime
from .models import TestRun, TestStatus
from .log_parser import extract_summary


def export_json(run: TestRun) -> str:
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
            }
            for r in run.results
        ]
    }
    return json.dumps(data, indent=2)


def export_csv(run: TestRun) -> str:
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


def export_html(run: TestRun) -> str:
    """Export test results to standalone HTML."""
    summary = extract_summary(run.results)

    # Build results rows
    results_html = ""
    for r in run.results:
        status_class = {
            TestStatus.PASSED: "bg-green-100 text-green-800",
            TestStatus.FAILED: "bg-red-100 text-red-800",
            TestStatus.ERROR: "bg-orange-100 text-orange-800",
        }.get(r.status, "bg-gray-100")

        status_icon = {
            TestStatus.PASSED: "&#10003;",
            TestStatus.FAILED: "&#10007;",
            TestStatus.ERROR: "&#9888;",
        }.get(r.status, "?")

        results_html += f"""
        <tr class="border-b hover:bg-gray-50">
            <td class="px-4 py-3">{r.module}</td>
            <td class="px-4 py-3 font-mono text-sm">{r.test_class}</td>
            <td class="px-4 py-3 font-mono text-sm">{r.test_method}</td>
            <td class="px-4 py-3">
                <span class="px-2 py-1 rounded text-sm {status_class}">
                    {status_icon} {r.status.value}
                </span>
            </td>
            <td class="px-4 py-3 text-right">{r.duration_ms or '-'}</td>
            <td class="px-4 py-3 text-right">{r.queries or '-'}</td>
            <td class="px-4 py-3 text-red-600 text-sm">{r.error_message or ''}</td>
        </tr>
        """

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Test Report - {run.test_tags}</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-100 min-h-screen">
    <div class="container mx-auto px-4 py-8 max-w-6xl">
        <div class="bg-white rounded-lg shadow-lg p-6 mb-6">
            <h1 class="text-2xl font-bold text-gray-800 mb-4">Odoo Test Report</h1>
            <div class="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                <div>
                    <span class="text-gray-500">Container:</span>
                    <span class="font-medium">{run.container}</span>
                </div>
                <div>
                    <span class="text-gray-500">Test Tags:</span>
                    <span class="font-mono">{run.test_tags}</span>
                </div>
                <div>
                    <span class="text-gray-500">Started:</span>
                    <span>{run.started_at.strftime('%Y-%m-%d %H:%M:%S')}</span>
                </div>
                <div>
                    <span class="text-gray-500">Status:</span>
                    <span class="{'text-green-600' if run.status == TestStatus.PASSED else 'text-red-600'} font-medium">
                        {run.status.value.upper()}
                    </span>
                </div>
            </div>
        </div>

        <div class="grid grid-cols-4 gap-4 mb-6">
            <div class="bg-white rounded-lg shadow p-4 text-center">
                <div class="text-3xl font-bold text-gray-800">{summary['total']}</div>
                <div class="text-gray-500 text-sm">Total</div>
            </div>
            <div class="bg-white rounded-lg shadow p-4 text-center">
                <div class="text-3xl font-bold text-green-600">{summary['passed']}</div>
                <div class="text-gray-500 text-sm">Passed</div>
            </div>
            <div class="bg-white rounded-lg shadow p-4 text-center">
                <div class="text-3xl font-bold text-red-600">{summary['failed']}</div>
                <div class="text-gray-500 text-sm">Failed</div>
            </div>
            <div class="bg-white rounded-lg shadow p-4 text-center">
                <div class="text-3xl font-bold text-orange-600">{summary['errors']}</div>
                <div class="text-gray-500 text-sm">Errors</div>
            </div>
        </div>

        <div class="bg-white rounded-lg shadow-lg overflow-hidden">
            <table class="w-full">
                <thead class="bg-gray-50">
                    <tr>
                        <th class="px-4 py-3 text-left text-sm font-medium text-gray-600">Module</th>
                        <th class="px-4 py-3 text-left text-sm font-medium text-gray-600">Test Class</th>
                        <th class="px-4 py-3 text-left text-sm font-medium text-gray-600">Test Method</th>
                        <th class="px-4 py-3 text-left text-sm font-medium text-gray-600">Status</th>
                        <th class="px-4 py-3 text-right text-sm font-medium text-gray-600">Duration</th>
                        <th class="px-4 py-3 text-right text-sm font-medium text-gray-600">Queries</th>
                        <th class="px-4 py-3 text-left text-sm font-medium text-gray-600">Error</th>
                    </tr>
                </thead>
                <tbody>
                    {results_html}
                </tbody>
            </table>
        </div>

        <div class="text-center text-gray-400 text-sm mt-6">
            Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </div>
    </div>
</body>
</html>"""
    return html


def export_pdf(run: TestRun) -> bytes:
    """Export test results to PDF using WeasyPrint."""
    try:
        from weasyprint import HTML
        html_content = export_html(run)
        return HTML(string=html_content).write_pdf()
    except ImportError:
        raise RuntimeError(
            "WeasyPrint is not installed. Install it with: pip install weasyprint\n"
            "Note: WeasyPrint requires system dependencies (cairo, pango). "
            "On macOS: brew install cairo pango gdk-pixbuf libffi"
        )
