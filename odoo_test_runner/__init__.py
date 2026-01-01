"""Odoo Test Runner - Run and monitor Odoo tests via Docker."""

__version__ = "2.0.0"

# Re-export main components for backwards compatibility
from .core.models import (
    TestStatus, Container, TestParams, TestResult, TestRun, SelectContainerRequest
)
from .core.exceptions import (
    TodooError, ContainerNotFoundError, NoContainerSelectedError,
    CoverageInstallError, DockerError
)
from .services.docker import (
    list_containers, get_container_by_id, run_tests_stream, run_tests_sync,
    list_modules_with_tests
)
from .services.coverage import (
    CoverageResult, ensure_coverage_installed, get_coverage_report,
    generate_coverage_html, copy_coverage_html
)
from .services.log_parser import LogParser, parse_logs, extract_summary
from .api import app, app_v2, state
from .cli import main, main_beta

__all__ = [
    # Version
    '__version__',
    # Models
    'TestStatus', 'Container', 'TestParams', 'TestResult', 'TestRun',
    'SelectContainerRequest',
    # Exceptions
    'TodooError', 'ContainerNotFoundError', 'NoContainerSelectedError',
    'CoverageInstallError', 'DockerError',
    # Docker services
    'list_containers', 'get_container_by_id', 'run_tests_stream', 'run_tests_sync',
    'list_modules_with_tests',
    # Coverage
    'CoverageResult', 'ensure_coverage_installed', 'get_coverage_report',
    'generate_coverage_html', 'copy_coverage_html',
    # Log parser
    'LogParser', 'parse_logs', 'extract_summary',
    # API
    'app', 'app_v2', 'state',
    # CLI
    'main', 'main_beta'
]
