"""Coverage operations for test code coverage analysis."""
import subprocess
import re
from dataclasses import dataclass, field

from ..core.models import TestParams
from ..core.exceptions import CoverageInstallError


@dataclass
class CoverageResult:
    """Coverage report data."""
    total_statements: int = 0
    total_missing: int = 0
    total_coverage: float = 0.0
    files: list = field(default_factory=list)  # [{name, path, statements, missing, coverage, missing_lines}]


def ensure_coverage_installed(container_name: str) -> bool:
    """Check if coverage is installed, install if not. Returns True if available."""
    # Check if python3-coverage is available
    check = subprocess.run(
        ["docker", "exec", container_name, "which", "python3-coverage"],
        capture_output=True
    )
    if check.returncode == 0:
        return True

    # Try to install it (requires root)
    print("Installing coverage in container...")
    try:
        subprocess.run(
            ["docker", "exec", "-u", "root", container_name, "apt-get", "update", "-qq"],
            capture_output=True, check=True
        )
        subprocess.run(
            ["docker", "exec", "-u", "root", container_name,
             "apt-get", "install", "-y", "-qq", "python3-coverage"],
            capture_output=True, check=True
        )
        return True
    except subprocess.CalledProcessError:
        raise CoverageInstallError(container_name)


def build_coverage_command(params: TestParams, module_paths: list[str]) -> list[str]:
    """Build the coverage run command.

    Args:
        params: Test parameters
        module_paths: List of module paths to include in coverage source
    """
    # Join all module paths with comma for --source
    source_paths = ",".join(module_paths)
    return [
        "python3-coverage", "run",
        "--data-file=/tmp/.coverage",
        f"--source={source_paths}",
        "--omit=*/tests/*,*/static/*,*/__pycache__/*,*/__manifest__.py,*/__init__.py",
        "/usr/bin/odoo",
        *(["-c", params.odoo_conf] if params.odoo_conf else []),
        "-d", params.db_name,
        "--db_host", params.db_host,
        "--db_password", params.db_password,
        "--test-tags", params.test_tags,
        "--stop-after-init",
        f"--http-port={params.http_port}"
    ]


def get_coverage_report(container_name: str) -> CoverageResult:
    """Get coverage report from container."""
    result = subprocess.run(
        ["docker", "exec", container_name, "python3-coverage", "report",
         "--data-file=/tmp/.coverage", "--show-missing"],
        capture_output=True, text=True
    )

    coverage = CoverageResult()
    lines = result.stdout.strip().split("\n")

    # Parse coverage output format:
    # Name                          Stmts   Miss  Cover   Missing
    # -----------------------------------------------------------
    # mnt/extra-addons/file.py        100     20    80%   1-5, 10
    for line in lines:
        # Match file lines (path with .py extension)
        match = re.match(r'^(\S+\.py)\s+(\d+)\s+(\d+)\s+(\d+)%\s*(.*)?$', line)
        if match:
            coverage.files.append({
                'name': match.group(1).split('/')[-1],  # Just filename
                'path': match.group(1),
                'statements': int(match.group(2)),
                'missing': int(match.group(3)),
                'coverage': int(match.group(4)),
                'missing_lines': match.group(5) or ''
            })

        # Match TOTAL line
        total_match = re.match(r'^TOTAL\s+(\d+)\s+(\d+)\s+(\d+)%', line)
        if total_match:
            coverage.total_statements = int(total_match.group(1))
            coverage.total_missing = int(total_match.group(2))
            coverage.total_coverage = int(total_match.group(3))

    return coverage


def generate_coverage_html(container_name: str) -> str:
    """Generate HTML coverage report and return the path."""
    subprocess.run(
        ["docker", "exec", container_name, "python3-coverage", "html",
         "--data-file=/tmp/.coverage", "--directory=/tmp/htmlcov"],
        capture_output=True
    )
    return "/tmp/htmlcov"


def copy_coverage_html(container_name: str, local_path: str = "./coverage_report"):
    """Copy HTML coverage report from container to local filesystem."""
    subprocess.run(
        ["docker", "cp", f"{container_name}:/tmp/htmlcov", local_path],
        capture_output=True
    )
