"""
FastAPI app for v2 frontend (Next.js).
Used by todoo-beta command.
"""
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Import everything from the main app
from .app import (
    state, lifespan,
    get_containers, select_container, get_current_container, clear_current_container,
    get_modules, get_results, get_results_summary, export_results,
    get_coverage, get_coverage_html, get_coverage_source, websocket_run_tests
)

# Create v2 app
app_v2 = FastAPI(title="Odoo Test Runner v2", lifespan=lifespan)

# Paths
static_v2_path = Path(__file__).parent / "static-v2"

# Check if v2 frontend exists
if not static_v2_path.exists() or not (static_v2_path / "index.html").exists():
    raise RuntimeError(
        "V2 frontend not built. Run: ./scripts/build-frontend.sh"
    )

# Mount v2 static files
app_v2.mount("/_next", StaticFiles(directory=static_v2_path / "_next"), name="next_static")


@app_v2.get("/")
async def index_v2():
    return FileResponse(static_v2_path / "index.html")


@app_v2.get("/dashboard")
@app_v2.get("/dashboard/")
async def dashboard_v2():
    dashboard_path = static_v2_path / "dashboard" / "index.html"
    if dashboard_path.exists():
        return FileResponse(dashboard_path)
    return FileResponse(static_v2_path / "index.html")


# Re-register all API routes
app_v2.get("/api/containers")(get_containers)
app_v2.post("/api/select-container")(select_container)
app_v2.get("/api/current-container")(get_current_container)
app_v2.delete("/api/current-container")(clear_current_container)
app_v2.get("/api/modules")(get_modules)
app_v2.get("/api/results")(get_results)
app_v2.get("/api/results/summary")(get_results_summary)
app_v2.get("/api/export/{format}")(export_results)
app_v2.get("/api/coverage")(get_coverage)
app_v2.get("/api/coverage/html")(get_coverage_html)
app_v2.get("/api/coverage/source")(get_coverage_source)
app_v2.websocket("/ws/run-tests")(websocket_run_tests)
