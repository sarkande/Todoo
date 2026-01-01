"""Custom exceptions for Odoo Test Runner."""


class TodooError(Exception):
    """Base exception for Todoo errors."""
    pass


class ContainerNotFoundError(TodooError):
    """Container not found in Docker."""
    def __init__(self, container_id: str):
        self.container_id = container_id
        super().__init__(f"Container '{container_id}' not found")


class NoContainerSelectedError(TodooError):
    """No container has been selected for testing."""
    def __init__(self):
        super().__init__("No container selected")


class CoverageInstallError(TodooError):
    """Failed to install coverage in container."""
    def __init__(self, container_name: str):
        self.container_name = container_name
        super().__init__(f"Failed to install coverage in container '{container_name}'")


class DockerError(TodooError):
    """Docker operation failed."""
    def __init__(self, message: str, stderr: str = ""):
        self.stderr = stderr
        super().__init__(f"Docker error: {message}")
