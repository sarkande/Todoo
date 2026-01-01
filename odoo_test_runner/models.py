from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum


class TestStatus(str, Enum):
    PASSED = "passed"
    FAILED = "failed"
    ERROR = "error"
    RUNNING = "running"


class Container(BaseModel):
    id: str
    name: str
    image: str
    status: str
    created: Optional[str] = None


class TestParams(BaseModel):
    test_tags: str
    db_name: str = "odoo"
    db_host: str = "db"
    db_password: str = "odoo"
    http_port: int = 8070
    with_coverage: bool = False


class TestResult(BaseModel):
    module: str
    test_class: str
    test_method: str
    status: TestStatus
    timestamp: Optional[str] = None  # Date/heure du test (ex: "2024-01-15 10:00:00")
    duration_ms: Optional[float] = None
    queries: Optional[int] = None
    error_message: Optional[str] = None
    log_lines: list[str] = []


class TestRun(BaseModel):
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
    container_id: str
