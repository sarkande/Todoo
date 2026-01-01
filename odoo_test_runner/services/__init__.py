"""Business services for Odoo Test Runner."""
from .docker import (
    list_containers, get_container_by_id, run_tests_stream, run_tests_sync,
    list_modules_with_tests, build_test_command
)
from .coverage import (
    CoverageResult, ensure_coverage_installed, get_coverage_report,
    generate_coverage_html, copy_coverage_html, build_coverage_command
)
from .log_parser import LogParser, parse_logs, extract_summary

__all__ = [
    # Docker
    'list_containers', 'get_container_by_id', 'run_tests_stream', 'run_tests_sync',
    'list_modules_with_tests', 'build_test_command',
    # Coverage
    'CoverageResult', 'ensure_coverage_installed', 'get_coverage_report',
    'generate_coverage_html', 'copy_coverage_html', 'build_coverage_command',
    # Log parser
    'LogParser', 'parse_logs', 'extract_summary'
]
