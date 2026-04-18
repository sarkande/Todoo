"""Data models for Odoo Test Runner."""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum


class TestStatus(str, Enum):
    """Status of a test execution."""
    PASSED = "passed"
    FAILED = "failed"
    ERROR = "error"
    RUNNING = "running"


class Container(BaseModel):
    """Docker container information."""
    id: str
    name: str
    image: str
    status: str
    created: Optional[str] = None


class TestParams(BaseModel):
    """Parameters for running tests."""
    test_tags: str
    db_name: str = "odoo"
    db_host: str = "db"
    db_password: str = "odoo"
    http_port: int = 8070
    with_coverage: bool = False
    debug: bool = False
    debug_port: int = 5678


class TestResult(BaseModel):
    """Result of a single test."""
    module: str
    test_class: str
    test_method: str
    status: TestStatus
    timestamp: Optional[str] = None
    duration_ms: Optional[float] = None
    queries: Optional[int] = None
    error_message: Optional[str] = None
    log_lines: list[str] = []
    # Track ERROR/WARNING logs during test execution (not test result markers)
    error_log_count: int = 0
    warning_log_count: int = 0

    @property
    def has_error_logs(self) -> bool:
        """Returns True if test has ERROR logs despite passing."""
        return self.status == TestStatus.PASSED and self.error_log_count > 0


class TestRun(BaseModel):
    """A complete test run with multiple results."""
    id: str
    container: str
    test_tags: str
    started_at: datetime
    finished_at: Optional[datetime] = None
    status: TestStatus = TestStatus.RUNNING
    results: list[TestResult] = []
    raw_logs: list[str] = []

    @property
    def passed_count(self) -> int:
        return sum(1 for r in self.results if r.status == TestStatus.PASSED)

    @property
    def failed_count(self) -> int:
        return sum(1 for r in self.results if r.status == TestStatus.FAILED)

    @property
    def error_count(self) -> int:
        return sum(1 for r in self.results if r.status == TestStatus.ERROR)

    @property
    def total_count(self) -> int:
        return len(self.results)


class SelectContainerRequest(BaseModel):
    """Request to select a container."""
    container_id: str
