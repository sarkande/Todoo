import uuid
import io
import zipfile
import subprocess
from datetime import datetime
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, Response, StreamingResponse

from .models import Container, TestParams, TestRun, TestStatus, SelectContainerRequest
from .docker_service import (
    list_containers, get_container_by_id, run_tests_stream, list_modules_with_tests,
    get_coverage_report, generate_coverage_html, ensure_coverage_installed, CoverageResult
)
from .log_parser import LogParser, extract_summary
from . import exporters


# Application state
class AppState:
    def __init__(self):
        self.current_container: Container | None = None
        self.current_run: TestRun | None = None
        self.runs_history: list[TestRun] = []
        self.last_coverage: CoverageResult | None = None


state = AppState()


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(title="Odoo Test Runner", lifespan=lifespan)

# Mount static files
static_path = Path(__file__).parent / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=static_path), name="static")


@app.get("/")
async def index():
    return FileResponse(static_path / "index.html")


@app.get("/api/containers")
async def get_containers() -> list[Container]:
    """List all running Docker containers."""
    try:
        return list_containers()
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/select-container")
async def select_container(request: SelectContainerRequest) -> Container:
    """Select a container for testing."""
    container = get_container_by_id(request.container_id)
    if not container:
        raise HTTPException(status_code=404, detail="Container not found")
    state.current_container = container
    return container


@app.get("/api/current-container")
async def get_current_container() -> Container | None:
    """Get the currently selected container."""
    return state.current_container


@app.delete("/api/current-container")
async def clear_current_container():
    """Clear the current container selection."""
    state.current_container = None
    return {"status": "ok"}


@app.get("/api/modules")
async def get_modules(addons_path: str = "/mnt/extra-addons"):
    """List all modules with tests in the current container."""
    if not state.current_container:
        raise HTTPException(status_code=400, detail="No container selected")
    try:
        modules = list_modules_with_tests(state.current_container.name, addons_path)
        return {"modules": modules, "addons_path": addons_path}
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/results")
async def get_results() -> TestRun | None:
    """Get the results of the last test run."""
    return state.current_run


@app.get("/api/results/summary")
async def get_results_summary():
    """Get summary of the last test run."""
    if not state.current_run:
        return None
    return extract_summary(state.current_run.results)


@app.get("/api/export/{format}")
async def export_results(format: str):
    """Export test results in various formats."""
    if not state.current_run:
        raise HTTPException(status_code=404, detail="No test results available")

    if format == "json":
        content = exporters.export_json(state.current_run)
        return Response(
            content=content,
            media_type="application/json",
            headers={"Content-Disposition": "attachment; filename=test_results.json"}
        )
    elif format == "csv":
        content = exporters.export_csv(state.current_run)
        return Response(
            content=content,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=test_results.csv"}
        )
    elif format == "html":
        content = exporters.export_html(state.current_run)
        return Response(
            content=content,
            media_type="text/html",
            headers={"Content-Disposition": "attachment; filename=test_results.html"}
        )
    elif format == "pdf":
        content = exporters.export_pdf(state.current_run)
        return Response(
            content=content,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=test_results.pdf"}
        )
    else:
        raise HTTPException(status_code=400, detail=f"Unknown format: {format}")


@app.get("/api/coverage")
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


@app.get("/api/coverage/html")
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
                # Read file content from container
                content_result = subprocess.run(
                    ["docker", "exec", state.current_container.name, "cat", file_path],
                    capture_output=True
                )
                if content_result.returncode == 0:
                    # Remove /tmp/htmlcov/ prefix for archive name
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


@app.get("/api/coverage/source")
async def get_coverage_source(path: str):
    """Get source code of a file for coverage viewing."""
    if not state.current_container:
        raise HTTPException(status_code=400, detail="No container selected")

    try:
        result = subprocess.run(
            ["docker", "exec", state.current_container.name, "cat", path],
            capture_output=True, text=True
        )

        if result.returncode != 0:
            raise HTTPException(status_code=404, detail=f"File not found: {path}")

        lines = result.stdout.split('\n')
        return {"path": path, "lines": lines}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/ws/run-tests")
async def websocket_run_tests(websocket: WebSocket):
    """WebSocket endpoint for running tests with real-time log streaming."""
    await websocket.accept()

    try:
        # Receive test parameters
        data = await websocket.receive_json()
        params = TestParams(**data)

        if not state.current_container:
            await websocket.send_json({
                "type": "error",
                "message": "No container selected"
            })
            await websocket.close()
            return

        # Ensure coverage is installed if needed
        if params.with_coverage:
            await websocket.send_json({
                "type": "log",
                "line": "[Installing coverage if needed...]"
            })
            if not ensure_coverage_installed(state.current_container.name):
                await websocket.send_json({
                    "type": "error",
                    "message": "Failed to install coverage in container"
                })
                await websocket.close()
                return

        # Create new test run
        run_id = str(uuid.uuid4())[:8]
        state.current_run = TestRun(
            id=run_id,
            container=state.current_container.name,
            test_tags=params.test_tags,
            started_at=datetime.now(),
            status=TestStatus.RUNNING
        )

        await websocket.send_json({
            "type": "start",
            "run_id": run_id,
            "container": state.current_container.name,
            "test_tags": params.test_tags
        })

        # Run tests and stream logs
        parser = LogParser()
        async for line in run_tests_stream(state.current_container.name, params):
            state.current_run.raw_logs.append(line)

            # Parse the line
            result = parser.parse_line(line)
            if result:
                state.current_run.results.append(result)
                await websocket.send_json({
                    "type": "test_result",
                    "result": result.model_dump()
                })

            # Send log line
            await websocket.send_json({
                "type": "log",
                "line": line
            })

        # Finalize parsing
        final_results = parser.finalize()
        for result in final_results:
            if result not in state.current_run.results:
                state.current_run.results.append(result)
                await websocket.send_json({
                    "type": "test_result",
                    "result": result.model_dump()
                })

        # Determine overall status
        state.current_run.finished_at = datetime.now()
        if any(r.status in (TestStatus.FAILED, TestStatus.ERROR) for r in state.current_run.results):
            state.current_run.status = TestStatus.FAILED
        else:
            state.current_run.status = TestStatus.PASSED

        # Send completion
        summary = extract_summary(state.current_run.results)
        await websocket.send_json({
            "type": "complete",
            "status": state.current_run.status.value,
            "summary": summary
        })

        # Save to history
        state.runs_history.append(state.current_run)

    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "message": str(e)
        })
    finally:
        if state.current_run and state.current_run.status == TestStatus.RUNNING:
            state.current_run.status = TestStatus.ERROR
            state.current_run.finished_at = datetime.now()
