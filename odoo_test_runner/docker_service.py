import subprocess
import asyncio
from typing import AsyncGenerator
from .models import Container, TestParams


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
        "--test-enable",
        "--log-level=test",
        "--stop-after-init",
        f"--http-port={params.http_port}",
        "--test-tags", params.test_tags
    ]


async def run_tests_stream(
    container_name: str,
    params: TestParams
) -> AsyncGenerator[str, None]:
    """Run tests in a Docker container and stream output line by line."""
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


def run_tests_sync(container_name: str, params: TestParams) -> list[str]:
    """Run tests synchronously and return all output lines."""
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
    Returns list of dicts with module name and test files.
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

                # List test files in this module
                test_files_result = subprocess.run(
                    ["docker", "exec", container_name, "find", tests_path,
                     "-maxdepth", "1", "-name", "test_*.py", "-type", "f"],
                    capture_output=True,
                    text=True
                )

                test_files = []
                for f in test_files_result.stdout.strip().split("\n"):
                    if f:
                        # Extract just the filename
                        test_files.append(f.split("/")[-1])

                if test_files:  # Only add if there are actual test files
                    modules.append({
                        "name": module_name,
                        "path": tests_path.replace("/tests", ""),
                        "test_files": sorted(test_files),
                        "test_count": len(test_files)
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
