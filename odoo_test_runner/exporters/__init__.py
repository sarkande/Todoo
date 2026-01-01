"""Export functionality for test results."""
from . import json_export, csv_export, html_export, pdf_export

# Backwards compatibility aliases
def export_json(run):
    return json_export.export(run)

def export_csv(run):
    return csv_export.export(run)

def export_html(run):
    return html_export.export(run)

def export_pdf(run):
    return pdf_export.export(run)

__all__ = [
    'json_export', 'csv_export', 'html_export', 'pdf_export',
    'export_json', 'export_csv', 'export_html', 'export_pdf'
]
