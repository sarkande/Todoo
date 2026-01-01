"""FastAPI application factory."""
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from .routes import containers, tests, coverage, exports
from .websocket import websocket_run_tests


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    yield


def create_app(v2: bool = False) -> FastAPI:
    """Create and configure the FastAPI application."""
    title = "Odoo Test Runner v2" if v2 else "Odoo Test Runner"
    app = FastAPI(title=title, lifespan=lifespan)

    # CORS middleware for dev mode (frontend on different port)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(containers.router)
    app.include_router(tests.router)
    app.include_router(coverage.router)
    app.include_router(exports.router)

    # WebSocket
    app.websocket("/ws/run-tests")(websocket_run_tests)

    # Static files
    base_path = Path(__file__).parent.parent

    if v2:
        static_path = base_path / "static-v2"
        if static_path.exists():
            # Mount Next.js static files
            next_static = static_path / "_next"
            if next_static.exists():
                app.mount("/_next", StaticFiles(directory=next_static), name="next_static")

            @app.get("/")
            async def index_v2():
                return FileResponse(static_path / "index.html")

            @app.get("/dashboard")
            @app.get("/dashboard/")
            async def dashboard_v2():
                dashboard_path = static_path / "dashboard" / "index.html"
                if dashboard_path.exists():
                    return FileResponse(dashboard_path)
                return FileResponse(static_path / "index.html")
    else:
        static_path = base_path / "static"
        if static_path.exists():
            app.mount("/static", StaticFiles(directory=static_path), name="static")

            @app.get("/")
            async def index():
                return FileResponse(static_path / "index.html")

    return app


# Pre-built app instances
app = create_app(v2=False)
app_v2 = create_app(v2=True)
