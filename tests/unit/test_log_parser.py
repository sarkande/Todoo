"""Tests for the log parser."""
import pytest
from odoo_test_runner.services.log_parser import LogParser, parse_logs, extract_summary
from odoo_test_runner.core.models import TestStatus


class TestLogParser:
    """Tests for LogParser class."""

    def test_parse_test_start(self):
        """Test parsing a test start line."""
        parser = LogParser()
        line = "2024-01-15 10:00:00,123 7375 INFO odoo odoo.addons.my_module.tests.test_main: Starting TestFeature.test_create ..."

        result = parser.parse_line(line)

        # First test start doesn't return a result (no previous test to finalize)
        assert result is None
        assert "TestFeature.test_create" in parser.pending_tests
        assert parser.current_test is not None
        assert parser.current_test.test_class == "TestFeature"
        assert parser.current_test.test_method == "test_create"

    def test_parse_test_fail(self):
        """Test parsing a FAIL line."""
        parser = LogParser()
        # Start a test first
        parser.parse_line("2024-01-15 10:00:00 INFO: Starting TestFeature.test_create ...")
        # Mark it as failed
        parser.parse_line("FAIL: TestFeature.test_create")

        assert parser.current_test.status == TestStatus.FAILED

    def test_parse_test_error(self):
        """Test parsing an ERROR line."""
        parser = LogParser()
        parser.parse_line("2024-01-15 10:00:00 INFO: Starting TestFeature.test_create ...")
        parser.parse_line("ERROR: TestFeature.test_create")

        assert parser.current_test.status == TestStatus.ERROR

    def test_parse_assertion_error(self):
        """Test parsing AssertionError."""
        parser = LogParser()
        parser.parse_line("2024-01-15 10:00:00 INFO: Starting TestFeature.test_check ...")
        parser.parse_line("AssertionError: Expected 5 but got 3")

        assert parser.current_test.error_message == "AssertionError: Expected 5 but got 3"

    def test_parse_psycopg2_error(self):
        """Test parsing psycopg2 database errors."""
        parser = LogParser()
        parser.parse_line("2024-01-15 10:00:00 INFO: Starting TestDb.test_query ...")
        parser.parse_line("psycopg2.errors.UndefinedTable: relation 'foo' does not exist")

        assert "UndefinedTable" in parser.current_test.error_message
        assert "foo" in parser.current_test.error_message

    def test_parse_traceback_then_error(self):
        """Test parsing a traceback followed by error."""
        parser = LogParser()
        parser.parse_line("2024-01-15 10:00:00 INFO: Starting TestFeature.test_fail ...")
        parser.parse_line("Traceback (most recent call last):")
        parser.parse_line("  File 'test.py', line 42")
        parser.parse_line("ValueError: invalid value")

        assert parser.current_test.error_message == "ValueError: invalid value"
        assert parser.current_test.in_traceback is False

    def test_finalize_returns_remaining_tests(self):
        """Test that finalize returns remaining pending tests."""
        parser = LogParser()
        parser.parse_line("2024-01-15 10:00:00 INFO: Starting TestA.test_1 ...")
        parser.parse_line("2024-01-15 10:00:01 INFO: Starting TestA.test_2 ...")
        parser.parse_line("2024-01-15 10:00:02 INFO: Starting TestA.test_3 ...")

        # At this point, test_1 and test_2 should be finalized, test_3 pending
        remaining = parser.finalize()

        # Only test_3 should be in remaining (test_1 and test_2 were emitted earlier)
        assert len(remaining) == 1
        assert remaining[0].test_method == "test_3"

    def test_real_time_emission(self):
        """Test that results are emitted when a new test starts."""
        parser = LogParser()

        # Start first test - no result yet
        result1 = parser.parse_line("Starting TestA.test_1 ...")
        assert result1 is None

        # Start second test - should emit first test result
        result2 = parser.parse_line("Starting TestA.test_2 ...")
        assert result2 is not None
        assert result2.test_method == "test_1"
        assert result2.status == TestStatus.PASSED  # Default status

    def test_extract_module_from_log(self):
        """Test module extraction from log line."""
        parser = LogParser()
        parser.parse_line("2024-01-15 10:00:00 INFO odoo odoo.addons.sale_module.tests.test_sale: Starting TestSale.test_order ...")

        assert parser.current_module == "sale_module"

    def test_log_lines_accumulated(self):
        """Test that log lines are accumulated for each test."""
        parser = LogParser()
        parser.parse_line("Starting TestA.test_1 ...")
        parser.parse_line("Line 1")
        parser.parse_line("Line 2")
        parser.parse_line("Line 3")

        results = parser.finalize()
        assert len(results[0].log_lines) == 4  # Including the Starting line

    def test_error_log_count_tracked(self):
        """Test that ERROR log lines are counted during test execution."""
        parser = LogParser()
        # Start a test
        parser.parse_line("2024-01-15 10:00:00,123 7375 INFO odoo odoo.addons.my_module.tests.test_main: Starting TestFeature.test_create ...")
        # Add some ERROR logs (Odoo format)
        parser.parse_line("2024-01-15 10:00:01,234 7375 ERROR odoo odoo.sql_db: bad query: SELECT * FROM foo")
        parser.parse_line("2024-01-15 10:00:01,235 7375 ERROR odoo odoo.sql_db: another error")
        # Add a WARNING log
        parser.parse_line("2024-01-15 10:00:01,236 7375 WARNING odoo odoo.fields: deprecated field")
        # Test completes successfully (no FAIL/ERROR marker)

        results = parser.finalize()

        assert len(results) == 1
        assert results[0].status == TestStatus.PASSED  # Test still passes
        assert results[0].error_log_count == 2  # But has 2 ERROR logs
        assert results[0].warning_log_count == 1  # And 1 WARNING log

    def test_error_log_count_not_affected_by_test_error_marker(self):
        """Test that ERROR: TestClass.method markers don't affect error_log_count."""
        parser = LogParser()
        parser.parse_line("2024-01-15 10:00:00,123 7375 INFO odoo odoo.addons.my_module.tests.test_main: Starting TestFeature.test_fail ...")
        # This is a test result marker, not a regular ERROR log
        parser.parse_line("2024-01-15 10:00:01,234 7375 INFO odoo odoo.addons.my_module.tests.test_main: ERROR: TestFeature.test_fail")

        results = parser.finalize()

        assert results[0].status == TestStatus.ERROR  # Test has error status
        assert results[0].error_log_count == 0  # But no ERROR logs in Odoo format

    def test_has_error_logs_property(self):
        """Test the has_error_logs property on TestResult."""
        from odoo_test_runner.core.models import TestResult

        # PASSED test with error logs
        result_unstable = TestResult(
            module="m", test_class="T", test_method="t",
            status=TestStatus.PASSED,
            error_log_count=2
        )
        assert result_unstable.has_error_logs is True

        # PASSED test without error logs
        result_clean = TestResult(
            module="m", test_class="T", test_method="t",
            status=TestStatus.PASSED,
            error_log_count=0
        )
        assert result_clean.has_error_logs is False

        # FAILED test with error logs (should return False - only for PASSED)
        result_failed = TestResult(
            module="m", test_class="T", test_method="t",
            status=TestStatus.FAILED,
            error_log_count=2
        )
        assert result_failed.has_error_logs is False


class TestParseLogs:
    """Tests for parse_logs function."""

    def test_parse_logs_basic(self, sample_odoo_logs):
        """Test parsing a complete log."""
        results = parse_logs(sample_odoo_logs)

        assert len(results) == 2
        assert results[0].test_method == "test_create"
        assert results[0].status == TestStatus.PASSED
        assert results[1].test_method == "test_delete"
        assert results[1].status == TestStatus.FAILED

    def test_parse_logs_with_psycopg2(self, sample_odoo_logs_with_psycopg2_error):
        """Test parsing logs with psycopg2 error."""
        results = parse_logs(sample_odoo_logs_with_psycopg2_error)

        assert len(results) == 1
        assert results[0].status == TestStatus.ERROR
        assert "UndefinedTable" in results[0].error_message


class TestExtractSummary:
    """Tests for extract_summary function."""

    def test_extract_summary_basic(self):
        """Test basic summary extraction."""
        from odoo_test_runner.core.models import TestResult

        results = [
            TestResult(module="m", test_class="T", test_method="t1", status=TestStatus.PASSED),
            TestResult(module="m", test_class="T", test_method="t2", status=TestStatus.PASSED),
            TestResult(module="m", test_class="T", test_method="t3", status=TestStatus.FAILED),
            TestResult(module="m", test_class="T", test_method="t4", status=TestStatus.ERROR),
        ]

        summary = extract_summary(results)

        assert summary["total"] == 4
        assert summary["passed"] == 2
        assert summary["failed"] == 1
        assert summary["errors"] == 1

    def test_extract_summary_by_module(self):
        """Test summary grouped by module."""
        from odoo_test_runner.core.models import TestResult

        results = [
            TestResult(module="sale", test_class="T", test_method="t1", status=TestStatus.PASSED),
            TestResult(module="sale", test_class="T", test_method="t2", status=TestStatus.FAILED),
            TestResult(module="purchase", test_class="T", test_method="t3", status=TestStatus.PASSED),
        ]

        summary = extract_summary(results)

        assert "sale" in summary["modules"]
        assert "purchase" in summary["modules"]
        assert summary["modules"]["sale"]["passed"] == 1
        assert summary["modules"]["sale"]["failed"] == 1
        assert summary["modules"]["purchase"]["passed"] == 1
