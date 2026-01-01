import re
from .models import TestResult, TestStatus
from dataclasses import dataclass, field


@dataclass
class TestInfo:
    """Holds information about a test being parsed."""
    module: str
    test_class: str
    test_method: str
    timestamp: str = ""  # Date/heure du test
    status: TestStatus = TestStatus.PASSED  # Assume passed until we see FAIL/ERROR
    error_message: str = ""
    log_lines: list = field(default_factory=list)
    in_traceback: bool = False  # Are we currently parsing a traceback?


class LogParser:
    """Parser for Odoo test logs."""

    # Patterns based on actual Odoo test output
    PATTERNS = {
        # Timestamp at start of log line: 2024-01-15 10:00:00,123
        "timestamp": re.compile(
            r"^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})"
        ),
        # Starting TestClass.test_method ...
        "test_start": re.compile(
            r"Starting\s+(\w+)\.(\w+)\s+\.\.\."
        ),
        # Extract module from log line: odoo.addons.MODULE.tests.test_file:
        "module_extract": re.compile(
            r"odoo\.addons\.([^.]+)\.tests\.([^:]+):"
        ),
        # FAIL: TestClass.test_method
        "fail": re.compile(
            r"FAIL:\s+(\w+)\.(\w+)"
        ),
        # ERROR: TestClass.test_method
        "error": re.compile(
            r"ERROR:\s+(\w+)\.(\w+)"
        ),
        # Traceback start
        "traceback_start": re.compile(
            r"Traceback \(most recent call last\):"
        ),
        # AssertionError: message
        "assertion_error": re.compile(
            r"AssertionError:\s*(.+)"
        ),
        # Other errors: ValueError: message, AttributeError: message, etc.
        # Also matches odoo.exceptions.ValidationError: message
        "other_error": re.compile(
            r"(?:[\w.]+\.)?(\w+Error):\s*(.+)"
        ),
        # psycopg2 errors: UndefinedTable, IntegrityError, UniqueViolation, etc.
        "psycopg2_error": re.compile(
            r"psycopg2\.errors\.(\w+):\s*(.+)"
        ),
        # Exceptions without Error suffix: AccessDenied, UserError, Violation, etc.
        "exception": re.compile(
            r"(?:[\w.]+\.)?(\w+(?:Denied|Exception|Warning|Violation)):\s*(.+)"
        ),
        # Generic exception pattern for end of traceback
        # Matches: ClassName: message or module.ClassName: message
        "generic_exception": re.compile(
            r"^(?:[\w.]+\.)?([A-Z]\w+):\s+(.+)$"
        ),
        # Summary: X failed, Y error(s) of Z tests
        "summary": re.compile(
            r"(\d+)\s+failed,\s+(\d+)\s+error\(s?\)\s+of\s+(\d+)\s+tests"
        ),
        # Test stats: MODULE: X tests Y.YYs Z queries
        "test_stats": re.compile(
            r"(\w+):\s+(\d+)\s+tests?\s+([\d.]+)s\s+(\d+)\s+queries"
        ),
    }

    def __init__(self):
        self.results: list[TestResult] = []
        self.current_test: TestInfo | None = None
        self.current_module: str = ""
        self.current_timestamp: str = ""
        self.pending_tests: dict[str, TestInfo] = {}  # key: "Class.method"
        self.summary: dict = {}

    def _finalize_test(self, test_info: TestInfo) -> TestResult:
        """Convert a TestInfo to a TestResult."""
        return TestResult(
            module=test_info.module,
            test_class=test_info.test_class,
            test_method=test_info.test_method,
            status=test_info.status,
            timestamp=test_info.timestamp if test_info.timestamp else None,
            error_message=test_info.error_message if test_info.error_message else None,
            log_lines=test_info.log_lines
        )

    def parse_line(self, line: str) -> TestResult | None:
        """Parse a single log line. Returns a TestResult when a test is complete."""
        result = None

        # Extract timestamp from log line
        timestamp_match = self.PATTERNS["timestamp"].search(line)
        if timestamp_match:
            self.current_timestamp = timestamp_match.group(1)

        # Extract module from log line if present
        module_match = self.PATTERNS["module_extract"].search(line)
        if module_match:
            self.current_module = module_match.group(1)

        # Check for test start - this ends any current traceback AND finalizes previous test
        start_match = self.PATTERNS["test_start"].search(line)
        if start_match:
            test_class = start_match.group(1)
            test_method = start_match.group(2)
            key = f"{test_class}.{test_method}"

            # Finalize previous test if any (emit result in real-time)
            if self.current_test:
                self.current_test.in_traceback = False
                prev_key = f"{self.current_test.test_class}.{self.current_test.test_method}"
                if prev_key in self.pending_tests:
                    result = self._finalize_test(self.pending_tests[prev_key])
                    self.results.append(result)
                    del self.pending_tests[prev_key]

            # Create new test info
            self.pending_tests[key] = TestInfo(
                module=self.current_module,
                test_class=test_class,
                test_method=test_method,
                timestamp=self.current_timestamp,
                log_lines=[line]
            )
            self.current_test = self.pending_tests[key]
            return result

        # Check for FAIL
        fail_match = self.PATTERNS["fail"].search(line)
        if fail_match:
            test_class = fail_match.group(1)
            test_method = fail_match.group(2)
            key = f"{test_class}.{test_method}"

            if key in self.pending_tests:
                self.pending_tests[key].status = TestStatus.FAILED
                self.pending_tests[key].log_lines.append(line)
                self.current_test = self.pending_tests[key]
            return None

        # Check for ERROR
        error_match = self.PATTERNS["error"].search(line)
        if error_match:
            test_class = error_match.group(1)
            test_method = error_match.group(2)
            key = f"{test_class}.{test_method}"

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

        # Check for psycopg2 errors (database errors like UndefinedTable)
        psycopg2_match = self.PATTERNS["psycopg2_error"].search(line)
        if psycopg2_match and self.current_test:
            error_type = psycopg2_match.group(1)
            error_msg = psycopg2_match.group(2)
            self.current_test.error_message = f"{error_type}: {error_msg}"
            self.current_test.in_traceback = False
            self.current_test.log_lines.append(line)
            return None

        # Check for AssertionError (extract message)
        assertion_match = self.PATTERNS["assertion_error"].search(line)
        if assertion_match and self.current_test:
            self.current_test.error_message = f"AssertionError: {assertion_match.group(1)}"
            self.current_test.in_traceback = False
            self.current_test.log_lines.append(line)
            return None

        # Check for other errors (ending in Error)
        other_error_match = self.PATTERNS["other_error"].search(line)
        if other_error_match and self.current_test and not self.current_test.error_message:
            error_type = other_error_match.group(1)
            error_msg = other_error_match.group(2)
            self.current_test.error_message = f"{error_type}: {error_msg}"
            self.current_test.in_traceback = False
            self.current_test.log_lines.append(line)
            return None

        # Check for exceptions (AccessDenied, etc.)
        exception_match = self.PATTERNS["exception"].search(line)
        if exception_match and self.current_test and not self.current_test.error_message:
            exc_type = exception_match.group(1)
            exc_msg = exception_match.group(2)
            self.current_test.error_message = f"{exc_type}: {exc_msg}"
            self.current_test.in_traceback = False
            self.current_test.log_lines.append(line)
            return None

        # If we're in a traceback and see a generic exception pattern, capture it
        if self.current_test and self.current_test.in_traceback and not self.current_test.error_message:
            generic_match = self.PATTERNS["generic_exception"].search(line)
            if generic_match:
                exc_type = generic_match.group(1)
                exc_msg = generic_match.group(2)
                # Don't capture log lines that look like exceptions (e.g., "INFO: something")
                if exc_type not in ("INFO", "DEBUG", "WARNING", "ERROR", "CRITICAL"):
                    self.current_test.error_message = f"{exc_type}: {exc_msg}"
                    self.current_test.in_traceback = False
                    self.current_test.log_lines.append(line)
                    return None

        # Check for summary line - this means all tests are done
        summary_match = self.PATTERNS["summary"].search(line)
        if summary_match:
            self.summary = {
                "failed": int(summary_match.group(1)),
                "errors": int(summary_match.group(2)),
                "total": int(summary_match.group(3)),
            }
            # Finalize all pending tests
            return None

        # Add line to current test's logs if we have one
        if self.current_test:
            self.current_test.log_lines.append(line)

        return None

    def finalize(self) -> list[TestResult]:
        """Finalize parsing and return remaining test results (not yet emitted)."""
        # Convert remaining pending tests to results
        remaining = []
        for key, test_info in self.pending_tests.items():
            result = self._finalize_test(test_info)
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
    return parser.finalize()


def extract_summary(results: list[TestResult]) -> dict:
    """Extract summary statistics from test results."""
    passed = sum(1 for r in results if r.status == TestStatus.PASSED)
    failed = sum(1 for r in results if r.status == TestStatus.FAILED)
    errors = sum(1 for r in results if r.status == TestStatus.ERROR)
    total = len(results)

    # Group by module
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
