"""Log parser for Odoo test output."""
import re
from dataclasses import dataclass, field
from datetime import datetime

from ..core.models import TestResult, TestStatus


@dataclass
class TestInfo:
    """Holds information about a test being parsed."""
    module: str
    test_class: str
    test_method: str
    timestamp: str = ""
    start_datetime: datetime | None = None
    status: TestStatus = TestStatus.PASSED
    error_message: str = ""
    log_lines: list = field(default_factory=list)
    in_traceback: bool = False
    duration_ms: float | None = None
    queries: int | None = None
    # Track ERROR/WARNING logs during test execution
    error_log_count: int = 0
    warning_log_count: int = 0


class LogParser:
    """Parser for Odoo test logs."""

    PATTERNS = {
        "timestamp": re.compile(r"^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})"),
        "test_start": re.compile(r"Starting\s+(\w+)\.(\w+)\s+\.\.\."),
        "module_extract": re.compile(r"odoo\.addons\.([^.]+)\.tests\.([^:]+):"),
        "fail": re.compile(r"FAIL:\s+(\w+)\.(\w+)"),
        "error": re.compile(r"ERROR:\s+(\w+)\.(\w+)"),
        "traceback_start": re.compile(r"Traceback \(most recent call last\):"),
        "assertion_error": re.compile(r"AssertionError:\s*(.+)"),
        "other_error": re.compile(r"(?:[\w.]+\.)?(\w+Error):\s*(.+)"),
        "psycopg2_error": re.compile(r"psycopg2\.errors\.(\w+):\s*(.+)"),
        "exception": re.compile(r"(?:[\w.]+\.)?(\w+(?:Denied|Exception|Warning|Violation)):\s*(.+)"),
        "generic_exception": re.compile(r"^(?:[\w.]+\.)?([A-Z]\w+):\s+(.+)$"),
        "summary": re.compile(r"(\d+)\s+failed,\s+(\d+)\s+error\(s?\)\s+of\s+(\d+)\s+tests"),
        "test_stats": re.compile(r"(\w+):\s+(\d+)\s+tests?\s+([\d.]+)s\s+(\d+)\s+queries"),
        # Odoo log level pattern: "2026-01-01 18:23:26,775 1709 ERROR odoo ..."
        "odoo_log_level": re.compile(r"\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2},\d+\s+\d+\s+(ERROR|WARNING)\s+odoo\s"),
    }

    def __init__(self):
        self.results: list[TestResult] = []
        self.current_test: TestInfo | None = None
        self.current_module: str = ""
        self.current_timestamp: str = ""
        self.current_datetime: datetime | None = None
        self.pending_tests: dict[str, TestInfo] = {}
        self.summary: dict = {}
        self.query_count: int = 0  # Track SQL queries per test

    def _finalize_test(self, test_info: TestInfo, end_datetime: datetime | None = None) -> TestResult:
        """Convert a TestInfo to a TestResult."""
        # Calculate duration if we have start time
        duration_ms = test_info.duration_ms
        if duration_ms is None and test_info.start_datetime and end_datetime:
            delta = end_datetime - test_info.start_datetime
            duration_ms = delta.total_seconds() * 1000

        return TestResult(
            module=test_info.module,
            test_class=test_info.test_class,
            test_method=test_info.test_method,
            status=test_info.status,
            timestamp=test_info.timestamp if test_info.timestamp else None,
            duration_ms=duration_ms,
            queries=test_info.queries,
            error_message=test_info.error_message if test_info.error_message else None,
            log_lines=test_info.log_lines,
            error_log_count=test_info.error_log_count,
            warning_log_count=test_info.warning_log_count
        )

    def parse_line(self, line: str) -> TestResult | None:
        """Parse a single log line. Returns a TestResult when a test is complete."""
        result = None

        # Extract timestamp
        timestamp_match = self.PATTERNS["timestamp"].search(line)
        if timestamp_match:
            self.current_timestamp = timestamp_match.group(1)
            try:
                self.current_datetime = datetime.strptime(self.current_timestamp, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                pass

        # Count SQL queries (detect sql_db lines)
        if "odoo.sql_db" in line or "execute query" in line.lower():
            self.query_count += 1

        # Count ERROR/WARNING log lines during test execution
        log_level_match = self.PATTERNS["odoo_log_level"].search(line)
        if log_level_match and self.current_test:
            level = log_level_match.group(1)
            if level == "ERROR":
                self.current_test.error_log_count += 1
            elif level == "WARNING":
                self.current_test.warning_log_count += 1

        # Extract module
        module_match = self.PATTERNS["module_extract"].search(line)
        if module_match:
            self.current_module = module_match.group(1)

        # Check for test start
        start_match = self.PATTERNS["test_start"].search(line)
        if start_match:
            test_class = start_match.group(1)
            test_method = start_match.group(2)
            key = f"{test_class}.{test_method}"

            # Finalize previous test if any
            if self.current_test:
                self.current_test.in_traceback = False
                self.current_test.queries = self.query_count  # Save query count
                prev_key = f"{self.current_test.test_class}.{self.current_test.test_method}"
                if prev_key in self.pending_tests:
                    result = self._finalize_test(self.pending_tests[prev_key], self.current_datetime)
                    self.results.append(result)
                    del self.pending_tests[prev_key]

            # Reset query counter for new test
            self.query_count = 0

            # Create new test
            self.pending_tests[key] = TestInfo(
                module=self.current_module,
                test_class=test_class,
                test_method=test_method,
                timestamp=self.current_timestamp,
                start_datetime=self.current_datetime,
                log_lines=[line]
            )
            self.current_test = self.pending_tests[key]
            return result

        # Check for FAIL
        fail_match = self.PATTERNS["fail"].search(line)
        if fail_match:
            key = f"{fail_match.group(1)}.{fail_match.group(2)}"
            if key in self.pending_tests:
                self.pending_tests[key].status = TestStatus.FAILED
                self.pending_tests[key].log_lines.append(line)
                self.current_test = self.pending_tests[key]
            return None

        # Check for ERROR
        error_match = self.PATTERNS["error"].search(line)
        if error_match:
            key = f"{error_match.group(1)}.{error_match.group(2)}"
            if key in self.pending_tests:
                self.pending_tests[key].status = TestStatus.ERROR
                self.pending_tests[key].log_lines.append(line)
                self.current_test = self.pending_tests[key]
            return None

        # Check for traceback start
        if self.PATTERNS["traceback_start"].search(line):
            if self.current_test:
                self.current_test.in_traceback = True
                self.current_test.log_lines.append(line)
            return None

        # Check for psycopg2 errors
        psycopg2_match = self.PATTERNS["psycopg2_error"].search(line)
        if psycopg2_match and self.current_test:
            self.current_test.error_message = f"{psycopg2_match.group(1)}: {psycopg2_match.group(2)}"
            self.current_test.in_traceback = False
            self.current_test.log_lines.append(line)
            return None

        # Check for AssertionError
        assertion_match = self.PATTERNS["assertion_error"].search(line)
        if assertion_match and self.current_test:
            self.current_test.error_message = f"AssertionError: {assertion_match.group(1)}"
            self.current_test.in_traceback = False
            self.current_test.log_lines.append(line)
            return None

        # Check for other errors
        other_error_match = self.PATTERNS["other_error"].search(line)
        if other_error_match and self.current_test and not self.current_test.error_message:
            self.current_test.error_message = f"{other_error_match.group(1)}: {other_error_match.group(2)}"
            self.current_test.in_traceback = False
            self.current_test.log_lines.append(line)
            return None

        # Check for exceptions
        exception_match = self.PATTERNS["exception"].search(line)
        if exception_match and self.current_test and not self.current_test.error_message:
            self.current_test.error_message = f"{exception_match.group(1)}: {exception_match.group(2)}"
            self.current_test.in_traceback = False
            self.current_test.log_lines.append(line)
            return None

        # Generic exception in traceback
        if self.current_test and self.current_test.in_traceback and not self.current_test.error_message:
            generic_match = self.PATTERNS["generic_exception"].search(line)
            if generic_match:
                exc_type = generic_match.group(1)
                if exc_type not in ("INFO", "DEBUG", "WARNING", "ERROR", "CRITICAL"):
                    self.current_test.error_message = f"{exc_type}: {generic_match.group(2)}"
                    self.current_test.in_traceback = False
                    self.current_test.log_lines.append(line)
                    return None

        # Check for summary
        summary_match = self.PATTERNS["summary"].search(line)
        if summary_match:
            self.summary = {
                "failed": int(summary_match.group(1)),
                "errors": int(summary_match.group(2)),
                "total": int(summary_match.group(3)),
            }
            return None

        # Add line to current test
        if self.current_test:
            self.current_test.log_lines.append(line)

        return None

    def finalize(self) -> list[TestResult]:
        """Finalize parsing and return remaining test results."""
        remaining = []
        for key, test_info in self.pending_tests.items():
            # Save final query count for last test
            if test_info.queries is None:
                test_info.queries = self.query_count
            result = self._finalize_test(test_info, self.current_datetime)
            self.results.append(result)
            remaining.append(result)
        self.pending_tests.clear()
        return remaining

    def get_summary(self) -> dict:
        """Get the parsed summary."""
        return self.summary


def parse_logs(lines: list[str]) -> list[TestResult]:
    """Parse a list of log lines and return test results."""
    parser = LogParser()
    for line in lines:
        parser.parse_line(line)
    parser.finalize()  # Finalize remaining tests
    return parser.results  # Return all results


def extract_summary(results: list[TestResult]) -> dict:
    """Extract summary statistics from test results."""
    passed = sum(1 for r in results if r.status == TestStatus.PASSED)
    failed = sum(1 for r in results if r.status == TestStatus.FAILED)
    errors = sum(1 for r in results if r.status == TestStatus.ERROR)
    total = len(results)

    modules = {}
    for r in results:
        if r.module not in modules:
            modules[r.module] = {"passed": 0, "failed": 0, "error": 0, "tests": []}
        if r.status == TestStatus.PASSED:
            modules[r.module]["passed"] += 1
        elif r.status == TestStatus.FAILED:
            modules[r.module]["failed"] += 1
        else:
            modules[r.module]["error"] += 1
        modules[r.module]["tests"].append({
            "name": f"{r.test_class}.{r.test_method}",
            "status": r.status.value,
            "error": r.error_message
        })

    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "errors": errors,
        "modules": modules
    }
