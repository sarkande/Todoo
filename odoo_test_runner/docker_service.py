"""Backwards compatibility - imports from services."""
# Re-export all from new locations
from .services.docker import (
    list_containers, get_container_by_id, run_tests_stream, run_tests_sync,
    list_modules_with_tests, build_test_command, get_file_content
)
from .services.coverage import (
    CoverageResult, ensure_coverage_installed, get_coverage_report,
    generate_coverage_html, copy_coverage_html, build_coverage_command
)

# Legacy function name
get_test_classes_in_file = None  # Removed, now private

__all__ = [
    'list_containers', 'get_container_by_id', 'run_tests_stream', 'run_tests_sync',
    'list_modules_with_tests', 'build_test_command', 'get_file_content',
    'CoverageResult', 'ensure_coverage_installed', 'get_coverage_report',
    'generate_coverage_html', 'copy_coverage_html', 'build_coverage_command'
]
