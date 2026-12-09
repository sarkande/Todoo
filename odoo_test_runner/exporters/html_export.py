"""HTML export for test results."""
from datetime import datetime
from ..core.models import TestRun, TestStatus
from ..services.log_parser import extract_summary


def export(run: TestRun) -> str:
    """Export test results to standalone HTML."""
    summary = extract_summary(run.results)

    # Build results rows
    results_html = ""
    for r in run.results:
        status_class = {
            TestStatus.PASSED: "bg-green-100 text-green-800",
            TestStatus.FAILED: "bg-red-100 text-red-800",
            TestStatus.ERROR: "bg-orange-100 text-orange-800",
            TestStatus.SKIPPED: "bg-gray-100 text-gray-600",
        }.get(r.status, "bg-gray-100")

        status_icon = {
            TestStatus.PASSED: "&#10003;",
            TestStatus.FAILED: "&#10007;",
            TestStatus.ERROR: "&#9888;",
            TestStatus.SKIPPED: "&#9675;",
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

    status_color = 'text-green-600' if run.status == TestStatus.PASSED else 'text-red-600'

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
                    <span class="{status_color} font-medium">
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
