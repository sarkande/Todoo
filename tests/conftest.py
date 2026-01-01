"""Pytest fixtures for Odoo Test Runner tests."""
import pytest
from datetime import datetime

from odoo_test_runner.core.models import (
    Container, TestParams, TestResult, TestRun, TestStatus
)


@pytest.fixture
def sample_container():
    """Sample Docker container."""
    return Container(
        id="abc123def456",
        name="odoo_test",
        image="odoo:16.0",
        status="Up 2 hours",
        created="2024-01-15 08:00:00"
    )


@pytest.fixture
def sample_params():
    """Sample test parameters."""
    return TestParams(
        test_tags="/my_module",
        db_name="odoo",
        db_host="db",
        db_password="odoo",
        http_port=8070,
        with_coverage=False
    )


@pytest.fixture
def sample_test_result_passed():
    """Sample passed test result."""
    return TestResult(
        module="my_module",
        test_class="TestFeature",
        test_method="test_create",
        status=TestStatus.PASSED,
        timestamp="2024-01-15 10:00:05",
        log_lines=["Starting TestFeature.test_create ..."]
    )


@pytest.fixture
def sample_test_result_failed():
    """Sample failed test result."""
    return TestResult(
        module="my_module",
        test_class="TestFeature",
        test_method="test_delete",
        status=TestStatus.FAILED,
        timestamp="2024-01-15 10:00:10",
        error_message="AssertionError: Expected True but got False",
        log_lines=[
            "Starting TestFeature.test_delete ...",
            "FAIL: TestFeature.test_delete",
            "AssertionError: Expected True but got False"
        ]
    )


@pytest.fixture
def sample_test_result_error():
    """Sample error test result."""
    return TestResult(
        module="my_module",
        test_class="TestFeature",
        test_method="test_update",
        status=TestStatus.ERROR,
        timestamp="2024-01-15 10:00:15",
        error_message="UndefinedTable: relation 'my_table' does not exist",
        log_lines=[
            "Starting TestFeature.test_update ...",
            "ERROR: TestFeature.test_update",
            "psycopg2.errors.UndefinedTable: relation 'my_table' does not exist"
        ]
    )


@pytest.fixture
def sample_test_run(sample_test_result_passed, sample_test_result_failed):
    """Sample test run with mixed results."""
    return TestRun(
        id="abc12345",
        container="odoo_test",
        test_tags="/my_module",
        started_at=datetime(2024, 1, 15, 10, 0, 0),
        finished_at=datetime(2024, 1, 15, 10, 5, 30),
        status=TestStatus.FAILED,
        results=[sample_test_result_passed, sample_test_result_failed],
        raw_logs=[]
    )


@pytest.fixture
def sample_odoo_logs():
    """Sample Odoo test log output."""
    return [
        "2024-01-15 10:00:00,123 7375 INFO odoo odoo.addons.my_module.tests.test_main: Starting TestFeature.test_create ...",
        "2024-01-15 10:00:01,234 7375 INFO odoo odoo.addons.my_module.tests.test_main: Test running...",
        "2024-01-15 10:00:02,345 7375 INFO odoo odoo.addons.my_module.tests.test_main: ======================================================================",
        "2024-01-15 10:00:02,346 7375 INFO odoo odoo.addons.my_module.tests.test_main: Starting TestFeature.test_delete ...",
        "2024-01-15 10:00:03,456 7375 INFO odoo odoo.addons.my_module.tests.test_main: ======================================================================",
        "2024-01-15 10:00:03,457 7375 ERROR odoo odoo.addons.my_module.tests.test_main: FAIL: TestFeature.test_delete",
        "Traceback (most recent call last):",
        "  File '/mnt/extra-addons/my_module/tests/test_main.py', line 42",
        "AssertionError: Expected True but got False",
        "2024-01-15 10:00:04,567 7375 INFO odoo odoo.addons.my_module.tests.test_main: 1 failed, 0 error(s) of 2 tests",
    ]


@pytest.fixture
def sample_odoo_logs_with_psycopg2_error():
    """Sample Odoo logs with psycopg2 error."""
    return [
        "2024-01-15 10:00:00,123 7375 INFO odoo odoo.addons.my_module.tests.test_main: Starting TestDb.test_query ...",
        "2024-01-15 10:00:01,234 7375 ERROR odoo odoo.sql_db: bad query: SELECT * FROM undefined_table",
        "2024-01-15 10:00:01,235 7375 ERROR odoo odoo.addons.my_module.tests.test_main: ERROR: TestDb.test_query",
        "Traceback (most recent call last):",
        "  File '/mnt/extra-addons/my_module/tests/test_main.py', line 100",
        "psycopg2.errors.UndefinedTable: relation 'undefined_table' does not exist",
        "2024-01-15 10:00:02,345 7375 INFO odoo odoo.addons.my_module.tests.test_main: 0 failed, 1 error(s) of 1 tests",
    ]
