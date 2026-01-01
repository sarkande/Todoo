"""PDF export for test results."""
from ..core.models import TestRun
from . import html_export


def export(run: TestRun) -> bytes:
    """Export test results to PDF using WeasyPrint."""
    try:
        from weasyprint import HTML
        html_content = html_export.export(run)
        return HTML(string=html_content).write_pdf()
    except ImportError:
        raise RuntimeError(
            "WeasyPrint is not installed. Install it with: pip install weasyprint\n"
            "Note: WeasyPrint requires system dependencies (cairo, pango). "
            "On macOS: brew install cairo pango gdk-pixbuf libffi"
        )
