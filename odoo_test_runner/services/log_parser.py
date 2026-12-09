"""Log parser for Odoo test output."""
import re
from dataclasses import dataclass, field
from datetime import datetime

from ..core.models import SubResult, TestResult, TestStatus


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
    skip_reason: str = ""
    failure_file: str | None = None
    failure_line: int | None = None
    sub_results: list = field(default_factory=list)


class LogParser:
    """Parser for Odoo test logs."""

    PATTERNS = {
        "timestamp": re.compile(r"^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})"),
        "test_start": re.compile(r"Starting\s+(\w+)\.(\w+)\s+\.\.\."),
        "module_extract": re.compile(r"odoo\.addons\.([^.]+)\.tests\.([^:]+):"),
        "fail": re.compile(r"FAIL:\s+(?:Subtest\s+)?(\w+)\.(\w+)"),
        "error": re.compile(r"ERROR:\s+(?:Subtest\s+)?(\w+)\.(\w+)"),
        "skipped": re.compile(r"skipped\s+(\w+)\.(\w+)\s+:\s*(.*)$"),
        "frame": re.compile(r'File "([^"]+)", line (\d+), in (\w+)'),
        # Hoot quotes a test name with ", or ' when it contains ", or ` when it contains both
        "hoot_run": re.compile(r'\[HOOT\]\s*Running test\s+(?:"([^"]*)"|\'([^\']*)\'|`([^`]*)`)'),
        "hoot_fail": re.compile(r'\[HOOT\]\s*Test\s+(?:"([^"]*)"|\'([^\']*)\'|`([^`]*)`)\s+failed:?\s*(.*)$'),
        "class_error": re.compile(r"(FAIL|ERROR):\s+(setUpClass|tearDownClass|setUpModule|tearDownModule)\s+\(([\w.]+)\)"),
        "exit_code": re.compile(r"^\[Process exited with code (-?\d+)\]"),
        "ansi": re.compile(r"\x1b\[[0-9;]*[A-Za-z]"),
        "compose_prefix": re.compile(r"^[\w.-]+\s+\|\s?"),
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
        self.hoot_message_target: SubResult | None = None  # failed Hoot test receiving continuation lines
        self.finalized: dict[str, TestResult] = {}  # finished tests, still updatable by a late failure record
        self.exit_code: int | None = None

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
            warning_log_count=test_info.warning_log_count,
            skip_reason=test_info.skip_reason or None,
            failure_file=test_info.failure_file,
            failure_line=test_info.failure_line,
            sub_results=test_info.sub_results,
        )

    def parse_line(self, line: str) -> TestResult | None:
        """Parse a single log line. Returns a TestResult when a test is complete."""
        result = None
        line = self.PATTERNS["compose_prefix"].sub("", self.PATTERNS["ansi"].sub("", line), count=1)

        exit_match = self.PATTERNS["exit_code"].search(line)
        if exit_match:
            self.exit_code = int(exit_match.group(1))
            return None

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

        if self._parse_detail(line, has_timestamp=bool(timestamp_match)):
            return None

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
                    self.finalized[prev_key] = result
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
            self._reopen(key)
            if key in self.pending_tests:
                self.pending_tests[key].status = TestStatus.FAILED
                self.pending_tests[key].log_lines.append(line)
                self.current_test = self.pending_tests[key]
            return None

        # Check for ERROR
        error_match = self.PATTERNS["error"].search(line)
        if error_match:
            key = f"{error_match.group(1)}.{error_match.group(2)}"
            self._reopen(key)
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

    def _parse_detail(self, line: str, has_timestamp: bool) -> bool:
        """Handle skipped tests, Hoot JS tests and the failing frame. Returns True when the line is consumed."""
        if self.hoot_message_target is not None:
            structural = any(self.PATTERNS[k].search(line) for k in ("test_start", "fail", "error", "hoot_run", "hoot_fail"))
            if not has_timestamp and not structural:
                self.hoot_message_target.message = "\n".join(
                    filter(None, [self.hoot_message_target.message, line.strip()]))
                return True
            self.hoot_message_target = None

        class_error = self.PATTERNS["class_error"].search(line)
        if class_error:
            flavour, kind, dotted = class_error.groups()
            parts = dotted.split(".")
            key = f"{parts[-1]}.{kind}"
            info = self.pending_tests.get(key) or TestInfo(
                module=parts[2] if len(parts) > 2 and parts[:2] == ["odoo", "addons"] else self.current_module,
                test_class=parts[-1], test_method=kind,
                timestamp=self.current_timestamp, start_datetime=self.current_datetime)
            info.status = TestStatus.FAILED if flavour == "FAIL" else TestStatus.ERROR
            info.log_lines.append(line)
            self.pending_tests[key] = info
            self.current_test = info
            return True

        skipped_match = self.PATTERNS["skipped"].search(line)
        if skipped_match:
            test_class, test_method, reason = skipped_match.groups()
            key = f"{test_class}.{test_method}"
            if key not in self.pending_tests:
                self.pending_tests[key] = TestInfo(
                    module=self.current_module, test_class=test_class, test_method=test_method,
                    timestamp=self.current_timestamp, start_datetime=self.current_datetime)
            info = self.pending_tests[key]
            if info.status == TestStatus.PASSED:  # a skip never hides a failure already recorded
                info.status = TestStatus.SKIPPED
                info.skip_reason = reason.strip()
            info.log_lines.append(line)
            return True

        if self.current_test is None:
            return False

        hoot_run = self.PATTERNS["hoot_run"].search(line)
        if hoot_run:
            name = next(g for g in hoot_run.groups() if g is not None)
            self.current_test.sub_results.append(SubResult(name=name, status=TestStatus.PASSED))
            self.current_test.log_lines.append(line)
            return True

        hoot_fail = self.PATTERNS["hoot_fail"].search(line)
        if hoot_fail:
            name = next(g for g in hoot_fail.groups()[:3] if g is not None)
            message = hoot_fail.group(4)
            sub = next((s for s in reversed(self.current_test.sub_results) if s.name == name), None)
            if sub is None:
                sub = SubResult(name=name, status=TestStatus.FAILED)
                self.current_test.sub_results.append(sub)
            sub.status = TestStatus.FAILED
            sub.message = message.strip() or None
            if self.current_test.status == TestStatus.PASSED:  # a failed JS test fails its Python suite
                self.current_test.status = TestStatus.FAILED
            if not self.current_test.error_message:
                self.current_test.error_message = f"Hoot: {name} failed"
            self.hoot_message_target = sub
            self.current_test.log_lines.append(line)
            return True

        frame = self.PATTERNS["frame"].search(line)
        if frame and self.current_test.status in (TestStatus.FAILED, TestStatus.ERROR) \
                and frame.group(3) == self.current_test.test_method:
            self.current_test.failure_file = frame.group(1)
            self.current_test.failure_line = int(frame.group(2))
        return False

    def _reopen(self, key: str):
        """Move a finished test back to pending so that a failure logged after the next test start is kept."""
        if key in self.pending_tests or key not in self.finalized:
            return
        done = self.finalized.pop(key)
        self.results.remove(done)
        info = TestInfo(module=done.module, test_class=done.test_class, test_method=done.test_method,
                        timestamp=done.timestamp or "", duration_ms=done.duration_ms, queries=done.queries,
                        log_lines=list(done.log_lines), sub_results=list(done.sub_results))
        self.pending_tests[key] = info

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
    return parse_log_lines(lines).results


def parse_log_lines(lines: list[str]) -> LogParser:
    """Parse a list of log lines and return the finalized parser (results, Odoo summary, exit code)."""
    parser = LogParser()
    for line in lines:
        parser.parse_line(line)
    parser.finalize()
    return parser


def run_failed(parser: LogParser) -> bool:
    """True when the run cannot be called a success: failing test, Odoo-reported failure, crash or no test."""
    results = parser.results
    if not results:
        return True
    if any(r.status in (TestStatus.FAILED, TestStatus.ERROR) for r in results):
        return True
    reported = parser.get_summary()
    if reported and reported.get("failed", 0) + reported.get("errors", 0) > 0:
        return True
    return bool(parser.exit_code)


def extract_summary(results: list[TestResult]) -> dict:
    """Extract summary statistics from test results."""
    passed = sum(1 for r in results if r.status == TestStatus.PASSED)
    failed = sum(1 for r in results if r.status == TestStatus.FAILED)
    errors = sum(1 for r in results if r.status == TestStatus.ERROR)
    skipped = sum(1 for r in results if r.status == TestStatus.SKIPPED)
    total = len(results)

    modules = {}
    for r in results:
        if r.module not in modules:
            modules[r.module] = {"passed": 0, "failed": 0, "error": 0, "skipped": 0, "tests": []}
        if r.status == TestStatus.PASSED:
            modules[r.module]["passed"] += 1
        elif r.status == TestStatus.FAILED:
            modules[r.module]["failed"] += 1
        elif r.status == TestStatus.SKIPPED:
            modules[r.module]["skipped"] += 1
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
        "skipped": skipped,
        "modules": modules
    }
