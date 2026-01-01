"""Backwards compatibility - imports from api module."""
from .api.app import app, app_v2, lifespan, create_app
from .api.state import state, AppState

# Re-export route handlers for backwards compatibility
from .api.routes.containers import (
    get_containers, select_container, get_current_container,
    clear_current_container, get_modules
)
from .api.routes.tests import get_results, get_results_summary
from .api.routes.coverage import get_coverage, get_coverage_html, get_coverage_source
from .api.routes.exports import export_results
from .api.websocket import websocket_run_tests

__all__ = [
    'app', 'app_v2', 'lifespan', 'create_app', 'state', 'AppState',
    'get_containers', 'select_container', 'get_current_container',
    'clear_current_container', 'get_modules', 'get_results', 'get_results_summary',
    'get_coverage', 'get_coverage_html', 'get_coverage_source', 'export_results',
    'websocket_run_tests'
]
