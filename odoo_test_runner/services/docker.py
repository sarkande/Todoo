"""Docker operations for container management and test execution."""
import subprocess
import asyncio
import re
from typing import AsyncGenerator

from ..core.models import Container, TestParams
from ..core.exceptions import DockerError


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
        raise DockerError(f"Failed to list containers: {e.stderr}", e.stderr)
    except FileNotFoundError:
        raise DockerError("Docker not found. Make sure Docker is installed and running.")


def get_container_by_id(container_id: str) -> Container | None:
    """Get a specific container by ID or name."""
    containers = list_containers()
    for c in containers:
        if c.id.startswith(container_id) or c.name == container_id:
            return c
    return None


def build_test_command(params: TestParams) -> list[str]:
    """Build the Odoo test command."""
    conf = ["-c", params.odoo_conf] if params.odoo_conf else []
    return [
        "odoo",
        *conf,
        "-d", params.db_name,
        "--db_host", params.db_host,
        "--db_password", params.db_password,
        "--test-tags", params.test_tags,
        "--stop-after-init",
        f"--http-port={params.http_port}"
    ]


def build_debug_test_command(params: TestParams) -> list[str]:
    """Build the Odoo test command wrapped with debugpy."""
    return [
        "python", "-m", "debugpy",
        "--listen", f"0.0.0.0:{params.debug_port}",
        "--wait-for-client",
        "/usr/bin/odoo",
        "-d", params.db_name,
        "--db_host", params.db_host,
        "--db_password", params.db_password,
        "--test-tags", params.test_tags,
        "--stop-after-init",
        f"--http-port={params.http_port}"
    ]


def ensure_debugpy_installed(container_name: str) -> bool:
    """Check if debugpy is installed in the container, install via pip if not."""
    check = subprocess.run(
        ["docker", "exec", container_name, "python3", "-c", "import debugpy"],
        capture_output=True
    )
    if check.returncode == 0:
        return True
    install = subprocess.run(
        ["docker", "exec", container_name, "pip3", "install", "debugpy"],
        capture_output=True, text=True
    )
    if install.returncode != 0:
        raise DockerError(f"Failed to install debugpy: {install.stderr}")
    return True


def kill_existing_debugpy(container_name: str) -> None:
    """Kill any running debugpy/odoo process in the container to free port 5678."""
    subprocess.run(
        ["docker", "exec", container_name, "pkill", "-f", "debugpy"],
        capture_output=True
    )
    import time
    time.sleep(1)


async def run_tests_stream(
    container_name: str,
    params: TestParams
) -> AsyncGenerator[str, None]:
    """Run tests in a Docker container and stream output line by line."""
    from .coverage import build_coverage_command

    if params.debug:
        cmd = build_debug_test_command(params)
    elif params.with_coverage:
        module_paths = []
        for tag in params.test_tags.split(','):
            module_name = tag.strip().lstrip('/').split(':')[0]
            if module_name:
                module_paths.append(f"/mnt/extra-addons/{module_name}")
        cmd = build_coverage_command(params, module_paths)
    else:
        cmd = build_test_command(params)

    docker_cmd = ["docker", "exec", container_name] + cmd

    process = await asyncio.create_subprocess_exec(
        *docker_cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT
    )

    debugpy_ready_sent = False

    while True:
        line = await process.stdout.readline()
        if not line:
            break
        decoded_line = line.decode("utf-8", errors="replace").rstrip()

        if params.debug and not debugpy_ready_sent:
            lower = decoded_line.lower()
            if "waiting for client" in lower or f":{params.debug_port}" in lower:
                yield "__DEBUGPY_READY__"
                debugpy_ready_sent = True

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
    from .coverage import build_coverage_command

    if with_coverage:
        # Extract all module names from test_tags for coverage source
        module_paths = []
        for tag in params.test_tags.split(','):
            module_name = tag.strip().lstrip('/').split(':')[0]
            if module_name:
                module_paths.append(f"/mnt/extra-addons/{module_name}")
        cmd = build_coverage_command(params, module_paths)
    else:
        cmd = build_test_command(params)

    docker_cmd = ["docker", "exec", container_name] + cmd

    try:
        result = subprocess.run(
            docker_cmd,
            capture_output=True,
            text=True
        )
        lines = (result.stdout + result.stderr).strip().split("\n")
        if result.returncode != 0:
            lines.append(f"[Process exited with code {result.returncode}]")
        return lines
    except subprocess.CalledProcessError as e:
        return [f"Error: {e.stderr}"]


def list_modules_with_tests(container_name: str, addons_path: str = "/mnt/extra-addons") -> list[dict]:
    """List all modules in the addons path that have a tests/ directory."""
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
                        classes = _get_test_classes_in_file(container_name, module_path, filename)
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
        raise DockerError(f"Failed to list modules: {e.stderr}", e.stderr)


def _get_test_classes_in_file(container_name: str, module_path: str, test_file: str) -> list[str]:
    """Extract test class names from a test file."""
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
                match = re.match(r"class\s+(\w+)", line)
                if match:
                    classes.append(match.group(1))

        return classes
    except subprocess.CalledProcessError:
        return []


def get_file_content(container_name: str, path: str) -> list[str]:
    """Get the content of a file from a container."""
    result = subprocess.run(
        ["docker", "exec", container_name, "cat", path],
        capture_output=True, text=True
    )

    if result.returncode != 0:
        raise DockerError(f"File not found: {path}")

    return result.stdout.split('\n')
