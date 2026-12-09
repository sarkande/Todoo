"""Tests for parsing an existing Odoo log from the CLI and for the Odoo config option."""
import json

import pytest

from odoo_test_runner.cli.main import main_beta
from odoo_test_runner.core.models import TestParams
from odoo_test_runner.services.coverage import build_coverage_command
from odoo_test_runner.services.docker import build_test_command

PREFIX = "2026-12-09 08:50:43,018 3560 INFO odoo odoo.addons.kits.tests.test_cart: "
LOG = "\n".join([
    PREFIX + "Starting TestCart.test_ok ...",
    PREFIX + "Starting TestCart.test_ko ...",
    "2026-12-09 08:50:43,100 3560 ERROR odoo odoo.addons.kits.tests.test_cart: FAIL: TestCart.test_ko",
    "Traceback (most recent call last):",
    '  File "/mnt/extra-addons/kits/tests/test_cart.py", line 12, in test_ko',
    "AssertionError: 7 != 9",
    PREFIX + "skipped TestCart.test_tour : Chrome not found",
])


class TestOdooConf:

    def test_run_command_uses_given_config(self):
        cmd = build_test_command(TestParams(test_tags="/kits", odoo_conf="/etc/odoo/odoo-runner.conf"))
        assert cmd[:3] == ["odoo", "-c", "/etc/odoo/odoo-runner.conf"]

    def test_run_command_without_config_is_unchanged(self):
        assert "-c" not in build_test_command(TestParams(test_tags="/kits"))

    def test_coverage_command_uses_given_config(self):
        cmd = build_coverage_command(TestParams(test_tags="/kits", odoo_conf="/etc/odoo/odoo-runner.conf"), ["/mnt/kits"])
        assert cmd[cmd.index("-c") + 1] == "/etc/odoo/odoo-runner.conf"


class TestParseLog:

    def _run(self, monkeypatch, argv):
        monkeypatch.setattr("sys.argv", ["todoo"] + argv)
        with pytest.raises(SystemExit) as exit_info:
            main_beta()
        return exit_info.value.code

    def test_parse_log_exports_json_to_stdout(self, tmp_path, monkeypatch, capsys):
        log = tmp_path / "odoo.log"
        log.write_text(LOG)
        code = self._run(monkeypatch, ["--parse-log", str(log), "--export", "json", "--output", "-"])
        data = json.loads(capsys.readouterr().out)
        statuses = {r["test_method"]: r["status"] for r in data["results"]}
        assert statuses == {"test_ok": "passed", "test_ko": "failed", "test_tour": "skipped"}
        assert data["test_tags"] == str(log)
        assert code == 1

    def test_parse_log_reads_stdin(self, monkeypatch, capsys):
        import io
        monkeypatch.setattr("sys.stdin", io.StringIO(PREFIX + "Starting TestCart.test_ok ...\n"))
        code = self._run(monkeypatch, ["--parse-log", "-", "--export", "json", "--output", "-"])
        data = json.loads(capsys.readouterr().out)
        assert [r["status"] for r in data["results"]] == ["passed"]
        assert code == 0

    def test_export_written_to_output_file(self, tmp_path, monkeypatch):
        log = tmp_path / "odoo.log"
        log.write_text(LOG)
        out = tmp_path / "res.json"
        self._run(monkeypatch, ["--parse-log", str(log), "--export", "json", "--output", str(out)])
        assert json.loads(out.read_text())["summary"]["skipped"] == 1
