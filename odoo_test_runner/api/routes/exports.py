"""Export routes for test results."""
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from ...exporters import json_export, csv_export, html_export, pdf_export
from ..state import state

router = APIRouter(prefix="/api", tags=["exports"])


@router.get("/export/{format}")
async def export_results(format: str):
    """Export test results in various formats."""
    if not state.current_run:
        raise HTTPException(status_code=404, detail="No test results available")

    if format == "json":
        content = json_export.export(state.current_run)
        return Response(
            content=content,
            media_type="application/json",
            headers={"Content-Disposition": "attachment; filename=test_results.json"}
        )
    elif format == "csv":
        content = csv_export.export(state.current_run)
        return Response(
            content=content,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=test_results.csv"}
        )
    elif format == "html":
        content = html_export.export(state.current_run)
        return Response(
            content=content,
            media_type="text/html",
            headers={"Content-Disposition": "attachment; filename=test_results.html"}
        )
    elif format == "pdf":
        content = pdf_export.export(state.current_run)
        return Response(
            content=content,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=test_results.pdf"}
        )
    else:
        raise HTTPException(status_code=400, detail=f"Unknown format: {format}")
