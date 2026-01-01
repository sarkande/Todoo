import subprocess
import asyncio
import re
from dataclasses import dataclass, field
from typing import AsyncGenerator
from .models import Container, TestParams


@dataclass
class CoverageResult:
    """Coverage report data."""
    total_statements: int = 0
    total_missing: int = 0
    total_coverage: float = 0.0
    files: list = field(default_factory=list)  # [{name, statements, missing, coverage, missing_lines}]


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
        return False


def build_coverage_command(params: TestParams, module_path: str) -> list[str]:
    """Build the coverage run command."""
    return [
        "python3-coverage", "run",
        "--data-file=/tmp/.coverage",
        f"--source={module_path}",
        "--omit=*/tests/*,*/static/*,*/__pycache__/*,*/__manifest__.py,*/__init__.py",
        "/usr/bin/odoo",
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


def list_containers() -> list[Container]:
    """List all running Docker containers."""
    try:
        result = subprocess.run(
            ["docker", "ps", "--format", "{{.ID}}\t{{.Names}}\t{{.Image}}\t{{.Status}}\t{{.CreatedAt}}"],
            capture_output=True,
            text=True,
            check=True
        )
        containers = []
        for line in result.stdout.strip().split("\n"):
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) >= 4:
                containers.append(Container(
                    id=parts[0],
                    name=parts[1],
                    image=parts[2],
                    status=parts[3],
                    created=parts[4] if len(parts) > 4 else None
                ))
        return containers
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Failed to list containers: {e.stderr}")
    except FileNotFoundError:
        raise RuntimeError("Docker not found. Make sure Docker is installed and running.")


def get_container_by_id(container_id: str) -> Container | None:
    """Get a specific container by ID or name."""
    containers = list_containers()
    for c in containers:
        if c.id.startswith(container_id) or c.name == container_id:
            return c
    return None


def build_test_command(params: TestParams) -> list[str]:
    """Build the Odoo test command."""
    return [
        "odoo",
        "-d", params.db_name,
        "--db_host", params.db_host,
        "--db_password", params.db_password,
        "--test-tags", params.test_tags,
        "--stop-after-init",
        f"--http-port={params.http_port}"
    ]


async def run_tests_stream(
    container_name: str,
    params: TestParams
) -> AsyncGenerator[str, None]:
    """Run tests in a Docker container and stream output line by line."""
    if params.with_coverage:
        # Extract first module name from test_tags for coverage source
        first_tag = params.test_tags.split(',')[0]
        module_name = first_tag.lstrip('/').split(':')[0]
        module_path = f"/mnt/extra-addons/{module_name}"
        cmd = build_coverage_command(params, module_path)
    else:
        cmd = build_test_command(params)

    docker_cmd = ["docker", "exec", container_name] + cmd

    process = await asyncio.create_subprocess_exec(
        *docker_cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT
    )

    while True:
        line = await process.stdout.readline()
        if not line:
            break
        decoded_line = line.decode("utf-8", errors="replace").rstrip()
        yield decoded_line

    await process.wait()

    if process.returncode != 0:
        yield f"[Process exited with code {process.returncode}]"


def run_tests_sync(
    container_name: str,
    params: TestParams,
    with_coverage: bool = False
) -> list[str]:
    """Run tests synchronously and return all output lines."""
    if with_coverage:
        # Extract module name from test_tags (e.g., /CMSark -> CMSark)
        module_name = params.test_tags.lstrip('/')
        module_path = f"/mnt/extra-addons/{module_name}"
        cmd = build_coverage_command(params, module_path)
    else:
        cmd = build_test_command(params)

    docker_cmd = ["docker", "exec", container_name] + cmd

    try:
        result = subprocess.run(
            docker_cmd,
            capture_output=True,
            text=True
        )
        output = result.stdout + result.stderr
        return output.strip().split("\n")
    except subprocess.CalledProcessError as e:
        return [f"Error: {e.stderr}"]


def list_modules_with_tests(container_name: str, addons_path: str = "/mnt/extra-addons") -> list[dict]:
    """
    List all modules in the addons path that have a tests/ directory.
    Returns list of dicts with module name, test files and test classes.
    """
    try:
        # Find all modules with tests/ directory
        result = subprocess.run(
            ["docker", "exec", container_name, "find", addons_path,
             "-maxdepth", "2", "-type", "d", "-name", "tests"],
            capture_output=True,
            text=True
        )

        modules = []
        for tests_path in result.stdout.strip().split("\n"):
            if not tests_path:
                continue

            # Extract module name from path like /mnt/extra-addons/module_name/tests
            parts = tests_path.split("/")
            if len(parts) >= 2:
                module_name = parts[-2]  # Parent of tests/
                module_path = tests_path.replace("/tests", "")

                # List test files in this module
                test_files_result = subprocess.run(
                    ["docker", "exec", container_name, "find", tests_path,
                     "-maxdepth", "1", "-name", "test_*.py", "-type", "f"],
                    capture_output=True,
                    text=True
                )

                test_files = []
                all_classes = []
                for f in test_files_result.stdout.strip().split("\n"):
                    if f:
                        filename = f.split("/")[-1]
                        # Get classes from this file
                        classes = get_test_classes_in_file(container_name, module_path, filename)
                        test_files.append({
                            "name": filename,
                            "classes": classes
                        })
                        all_classes.extend(classes)

                if test_files:  # Only add if there are actual test files
                    modules.append({
                        "name": module_name,
                        "path": module_path,
                        "test_files": sorted(test_files, key=lambda x: x["name"]),
                        "test_count": len(test_files),
                        "class_count": len(all_classes)
                    })

        return sorted(modules, key=lambda x: x["name"])

    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Failed to list modules: {e.stderr}")


def get_test_classes_in_file(container_name: str, module_path: str, test_file: str) -> list[str]:
    """
    Extract test class names from a test file.
    """
    try:
        file_path = f"{module_path}/tests/{test_file}"
        result = subprocess.run(
            ["docker", "exec", container_name, "grep", "-E", "^class\\s+Test", file_path],
            capture_output=True,
            text=True
        )

        classes = []
        for line in result.stdout.strip().split("\n"):
            if line:
                # Extract class name from "class TestSomething(...):"
                import re
                match = re.match(r"class\s+(\w+)", line)
                if match:
                    classes.append(match.group(1))

        return classes
    except subprocess.CalledProcessError:
        return []
