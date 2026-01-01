"""Coverage report routes."""
import io
import zipfile
import subprocess

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from ...services.coverage import get_coverage_report, generate_coverage_html
from ...services.docker import get_file_content
from ..state import state

router = APIRouter(prefix="/api", tags=["coverage"])


@router.get("/coverage")
async def get_coverage():
    """Get the last coverage report."""
    if not state.current_container:
        raise HTTPException(status_code=400, detail="No container selected")

    try:
        coverage = get_coverage_report(state.current_container.name)
        state.last_coverage = coverage
        return {
            "total_statements": coverage.total_statements,
            "total_missing": coverage.total_missing,
            "total_coverage": coverage.total_coverage,
            "files": coverage.files
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/coverage/html")
async def get_coverage_html():
    """Generate and download HTML coverage report as a zip file."""
    if not state.current_container:
        raise HTTPException(status_code=400, detail="No container selected")

    try:
        # Generate HTML coverage report in container
        generate_coverage_html(state.current_container.name)

        # Get list of files in htmlcov directory
        result = subprocess.run(
            ["docker", "exec", state.current_container.name,
             "find", "/tmp/htmlcov", "-type", "f"],
            capture_output=True, text=True
        )

        if result.returncode != 0:
            raise HTTPException(status_code=500, detail="No HTML coverage report available")

        files = [f.strip() for f in result.stdout.strip().split("\n") if f.strip()]

        # Create zip in memory
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
            for file_path in files:
                content_result = subprocess.run(
                    ["docker", "exec", state.current_container.name, "cat", file_path],
                    capture_output=True
                )
                if content_result.returncode == 0:
                    arc_name = file_path.replace("/tmp/htmlcov/", "")
                    zf.writestr(arc_name, content_result.stdout)

        zip_buffer.seek(0)

        return StreamingResponse(
            zip_buffer,
            media_type="application/zip",
            headers={"Content-Disposition": "attachment; filename=coverage_report.zip"}
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/coverage/source")
async def get_coverage_source(path: str):
    """Get source code of a file for coverage viewing."""
    if not state.current_container:
        raise HTTPException(status_code=400, detail="No container selected")

    try:
        lines = get_file_content(state.current_container.name, path)
        return {"path": path, "lines": lines}
    except Exception as e:
        if "File not found" in str(e):
            raise HTTPException(status_code=404, detail=f"File not found: {path}")
        raise HTTPException(status_code=500, detail=str(e))
