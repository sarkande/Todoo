"""Tests for coverage service."""
import pytest
from odoo_test_runner.core.models import TestParams
from odoo_test_runner.services.coverage import build_coverage_command


class TestBuildCoverageCommand:
    """Tests for build_coverage_command function."""

    def test_single_module(self):
        """Test coverage command with a single module."""
        params = TestParams(test_tags="/sale_callvin")
        module_paths = ["/mnt/extra-addons/sale_callvin"]

        cmd = build_coverage_command(params, module_paths)

        assert "python3-coverage" in cmd
        assert "--source=/mnt/extra-addons/sale_callvin" in cmd
        assert "--test-tags" in cmd
        assert "/sale_callvin" in cmd

    def test_multiple_modules(self):
        """Test coverage command with multiple modules (bug fix test).

        This test ensures that when multiple modules are specified,
        all of them are included in the --source parameter.
        Previously, only the first module was included.
        """
        params = TestParams(test_tags="/sale_callvin,/website_callvin")
        module_paths = [
            "/mnt/extra-addons/sale_callvin",
            "/mnt/extra-addons/website_callvin"
        ]

        cmd = build_coverage_command(params, module_paths)

        # Check that --source contains ALL modules, not just the first one
        source_arg = [arg for arg in cmd if arg.startswith("--source=")][0]
        assert "/mnt/extra-addons/sale_callvin" in source_arg
        assert "/mnt/extra-addons/website_callvin" in source_arg
        assert source_arg == "--source=/mnt/extra-addons/sale_callvin,/mnt/extra-addons/website_callvin"

    def test_three_modules(self):
        """Test coverage command with three modules."""
        params = TestParams(test_tags="/mod1,/mod2,/mod3")
        module_paths = [
            "/mnt/extra-addons/mod1",
            "/mnt/extra-addons/mod2",
            "/mnt/extra-addons/mod3"
        ]

        cmd = build_coverage_command(params, module_paths)

        source_arg = [arg for arg in cmd if arg.startswith("--source=")][0]
        assert source_arg == "--source=/mnt/extra-addons/mod1,/mnt/extra-addons/mod2,/mnt/extra-addons/mod3"

    def test_omit_patterns(self):
        """Test that omit patterns are correctly set."""
        params = TestParams(test_tags="/mymodule")
        module_paths = ["/mnt/extra-addons/mymodule"]

        cmd = build_coverage_command(params, module_paths)

        omit_arg = [arg for arg in cmd if arg.startswith("--omit=")][0]
        assert "*/tests/*" in omit_arg
        assert "*/static/*" in omit_arg
        assert "*/__manifest__.py" in omit_arg
        assert "*/__init__.py" in omit_arg

    def test_database_params(self):
        """Test that database parameters are correctly passed."""
        params = TestParams(
            test_tags="/mymodule",
            db_name="mydb",
            db_host="localhost",
            db_password="secret"
        )
        module_paths = ["/mnt/extra-addons/mymodule"]

        cmd = build_coverage_command(params, module_paths)

        assert "-d" in cmd
        db_index = cmd.index("-d")
        assert cmd[db_index + 1] == "mydb"

        assert "--db_host" in cmd
        host_index = cmd.index("--db_host")
        assert cmd[host_index + 1] == "localhost"

        assert "--db_password" in cmd
        pass_index = cmd.index("--db_password")
        assert cmd[pass_index + 1] == "secret"

    def test_http_port(self):
        """Test that HTTP port is correctly set."""
        params = TestParams(test_tags="/mymodule", http_port=8071)
        module_paths = ["/mnt/extra-addons/mymodule"]

        cmd = build_coverage_command(params, module_paths)

        assert "--http-port=8071" in cmd

    def test_stop_after_init(self):
        """Test that --stop-after-init is included."""
        params = TestParams(test_tags="/mymodule")
        module_paths = ["/mnt/extra-addons/mymodule"]

        cmd = build_coverage_command(params, module_paths)

        assert "--stop-after-init" in cmd
