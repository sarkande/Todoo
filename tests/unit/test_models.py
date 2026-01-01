"""Tests for data models."""
import pytest
from datetime import datetime
from odoo_test_runner.core.models import (
    TestStatus, Container, TestParams, TestResult, TestRun
)


class TestTestStatus:
    """Tests for TestStatus enum."""

    def test_status_values(self):
        """Test status enum values."""
        assert TestStatus.PASSED.value == "passed"
        assert TestStatus.FAILED.value == "failed"
        assert TestStatus.ERROR.value == "error"
        assert TestStatus.RUNNING.value == "running"


class TestContainer:
    """Tests for Container model."""

    def test_container_creation(self, sample_container):
        """Test container creation."""
        assert sample_container.id == "abc123def456"
        assert sample_container.name == "odoo_test"
        assert sample_container.image == "odoo:16.0"

    def test_container_optional_created(self):
        """Test container with optional created field."""
        c = Container(id="x", name="y", image="z", status="Up")
        assert c.created is None


class TestTestParams:
    """Tests for TestParams model."""

    def test_params_defaults(self):
        """Test default parameter values."""
        params = TestParams(test_tags="/my_module")

        assert params.db_name == "odoo"
        assert params.db_host == "db"
        assert params.db_password == "odoo"
        assert params.http_port == 8070
        assert params.with_coverage is False

    def test_params_custom(self):
        """Test custom parameter values."""
        params = TestParams(
            test_tags="/custom",
            db_name="mydb",
            db_host="localhost",
            db_password="secret",
            http_port=8080,
            with_coverage=True
        )

        assert params.test_tags == "/custom"
        assert params.db_name == "mydb"
        assert params.with_coverage is True


class TestTestResult:
    """Tests for TestResult model."""

    def test_result_minimal(self):
        """Test minimal result creation."""
        result = TestResult(
            module="m",
            test_class="T",
            test_method="t",
            status=TestStatus.PASSED
        )

        assert result.timestamp is None
        assert result.error_message is None
        assert result.log_lines == []

    def test_result_with_error(self, sample_test_result_failed):
        """Test result with error message."""
        assert sample_test_result_failed.status == TestStatus.FAILED
        assert "AssertionError" in sample_test_result_failed.error_message

    def test_result_log_lines(self, sample_test_result_failed):
        """Test result log lines."""
        assert len(sample_test_result_failed.log_lines) > 0


class TestTestRun:
    """Tests for TestRun model."""

    def test_run_counts(self, sample_test_run):
        """Test result count properties."""
        assert sample_test_run.passed_count == 1
        assert sample_test_run.failed_count == 1
        assert sample_test_run.error_count == 0
        assert sample_test_run.total_count == 2

    def test_run_empty(self):
        """Test empty test run."""
        run = TestRun(
            id="test",
            container="c",
            test_tags="/m",
            started_at=datetime.now()
        )

        assert run.total_count == 0
        assert run.passed_count == 0
        assert run.status == TestStatus.RUNNING

    def test_run_with_all_statuses(self):
        """Test run with all status types."""
        run = TestRun(
            id="test",
            container="c",
            test_tags="/m",
            started_at=datetime.now(),
            results=[
                TestResult(module="m", test_class="T", test_method="t1", status=TestStatus.PASSED),
                TestResult(module="m", test_class="T", test_method="t2", status=TestStatus.PASSED),
                TestResult(module="m", test_class="T", test_method="t3", status=TestStatus.FAILED),
                TestResult(module="m", test_class="T", test_method="t4", status=TestStatus.ERROR),
            ]
        )

        assert run.passed_count == 2
        assert run.failed_count == 1
        assert run.error_count == 1
        assert run.total_count == 4
