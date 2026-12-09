"""Tests for log cases that must never be reported as passed."""
import json

import pytest

from odoo_test_runner.cli.main import main_beta
from odoo_test_runner.core.models import TestStatus
from odoo_test_runner.services.log_parser import LogParser, parse_logs

PREFIX = "2026-12-09 08:50:43,018 3560 INFO odoo odoo.addons.kits.tests.test_cart: "
ERR = "2026-12-09 08:50:43,500 3560 ERROR odoo odoo.addons.kits.tests.test_cart: "
BROWSER = "2026-12-09 08:51:00,000 3560 INFO odoo odoo.addons.web.tests.test_js.browser: "
WEB_START = "2026-12-09 08:50:59,000 3560 INFO odoo odoo.addons.web.tests.test_js: Starting WebSuite.test_unit_desktop ..."


def _by_method(results):
    return {r.test_method: r for r in results}


def test_skip_never_hides_a_failure():
    results = parse_logs([
        PREFIX + "Starting TestCart.test_x ...",
        ERR + "FAIL: TestCart.test_x",
        "AssertionError: 7 != 9",
        PREFIX + "skipped TestCart.test_x : skipped in tearDown",
    ])
    assert _by_method(results)["test_x"].status == TestStatus.FAILED


def test_docker_compose_prefix_and_colours_are_ignored():
    results = parse_logs([
        "odoo-1  | " + WEB_START,
        "odoo-1  | " + BROWSER + '[HOOT] Running test "@kits/a"',
        "odoo-1  | \x1b[31m" + ERR + 'FAIL: TestCart.test_x\x1b[0m',
        "odoo-1  | " + PREFIX + "Starting TestCart.test_y ...",
    ])
    methods = _by_method(results)
    assert methods["test_unit_desktop"].status == TestStatus.PASSED
    assert "test_y" in methods


def test_hoot_message_stops_at_next_record():
    results = parse_logs([
        WEB_START,
        BROWSER + '[HOOT] Test "@kits/a" failed:',
        "expected 1",
        PREFIX + "Starting TestCart.test_y ...",
    ])
    methods = _by_method(results)
    assert methods["test_unit_desktop"].sub_results[0].message == "expected 1"
    assert "test_y" in methods


def test_failed_hoot_test_fails_its_suite():
    results = parse_logs([WEB_START, BROWSER + '[HOOT] Test "@kits/a" failed:', "expected 1"])
    suite = _by_method(results)["test_unit_desktop"]
    assert suite.status == TestStatus.FAILED
    assert suite.error_message


@pytest.mark.parametrize("quoted", ["'@kits/say \"hi\"'", '`@kits/say "hi" it\'s`'])
def test_hoot_names_with_other_quotes(quoted):
    results = parse_logs([WEB_START, BROWSER + "[HOOT] Running test " + quoted,
                          BROWSER + "[HOOT] Test " + quoted + " failed:"])
    subs = _by_method(results)["test_unit_desktop"].sub_results
    assert [s.status for s in subs] == [TestStatus.FAILED]
    assert subs[0].name == quoted[1:-1]


def test_class_level_error_is_kept():
    results = parse_logs([
        ERR + "ERROR: setUpClass (odoo.addons.kits.tests.test_cart.TestCart)",
        "Traceback (most recent call last):",
        "ValueError: boom",
    ])
    assert [(r.test_class, r.test_method, r.status) for r in results] == [("TestCart", "setUpClass", TestStatus.ERROR)]
    assert results[0].error_message == "ValueError: boom"


def test_failure_reported_after_next_test_started():
    results = parse_logs([
        PREFIX + "Starting TestCart.test_a ...",
        PREFIX + "Starting TestCart.test_b ...",
        ERR + "FAIL: TestCart.test_a",
    ])
    assert _by_method(results)["test_a"].status == TestStatus.FAILED


def test_odoo_summary_and_exit_code_are_read():
    parser = LogParser()
    for line in [
        "2026-12-09 08:50:47,101 3560 INFO odoo odoo.tests.result: 0 failed, 1 error(s) of 0 tests when loading database 'odoo'",
        "[Process exited with code 2]",
    ]:
        parser.parse_line(line)
    assert parser.get_summary() == {"failed": 0, "errors": 1, "total": 0}
    assert parser.exit_code == 2


class TestCliVerdict:

    def _run(self, monkeypatch, tmp_path, text, extra=()):
        log = tmp_path / "odoo.log"
        log.write_text(text)
        monkeypatch.setattr("sys.argv", ["todoo", "--parse-log", str(log), *extra])
        with pytest.raises(SystemExit) as exit_info:
            main_beta()
        return exit_info.value.code

    def test_odoo_reported_errors_fail_the_run(self, monkeypatch, tmp_path, capsys):
        text = "\n".join([PREFIX + "Starting TestCart.test_ok ...",
                          "2026-12-09 08:50:47,101 3560 INFO odoo odoo.tests.result: 0 failed, 1 error(s) of 1 tests"])
        assert self._run(monkeypatch, tmp_path, text, ["-e", "json", "-o", "-"]) == 1
        assert json.loads(capsys.readouterr().out)["status"] == "failed"

    def test_crashed_process_fails_the_run(self, monkeypatch, tmp_path):
        text = PREFIX + "Starting TestCart.test_ok ...\n[Process exited with code 2]"
        assert self._run(monkeypatch, tmp_path, text) == 1

    def test_empty_log_fails_the_run(self, monkeypatch, tmp_path):
        assert self._run(monkeypatch, tmp_path, "") == 1

    def test_output_cannot_overwrite_the_log(self, monkeypatch, tmp_path):
        log = tmp_path / "odoo.log"
        log.write_text(PREFIX + "Starting TestCart.test_ok ...")
        monkeypatch.setattr("sys.argv", ["todoo", "--parse-log", str(log), "-e", "json", "-o", str(log)])
        with pytest.raises(SystemExit) as exit_info:
            main_beta()
        assert exit_info.value.code == 2
        assert "Starting" in log.read_text()

    def test_output_requires_export(self, monkeypatch, tmp_path):
        log = tmp_path / "odoo.log"
        log.write_text(PREFIX + "Starting TestCart.test_ok ...")
        monkeypatch.setattr("sys.argv", ["todoo", "--parse-log", str(log), "-o", "-"])
        with pytest.raises(SystemExit) as exit_info:
            main_beta()
        assert exit_info.value.code == 2


def test_cli_run_sends_human_output_to_stderr(monkeypatch, capsys):
    import importlib
    cli_main = importlib.import_module("odoo_test_runner.cli.main")
    from odoo_test_runner.core.models import Container
    monkeypatch.setattr("odoo_test_runner.services.docker.get_container_by_id",
                        lambda c: Container(id="1", name="odoo", image="odoo", status="up"))
    monkeypatch.setattr("odoo_test_runner.services.docker.run_tests_sync",
                        lambda *a, **k: [PREFIX + "Starting TestCart.test_ok ..."])
    with pytest.raises(SystemExit):
        cli_main.run_cli(container="odoo", test_tags="/kits", db_name="odoo", db_host="db", db_password="odoo",
                         odoo_port=8070, export_format="json", output="-")
    assert json.loads(capsys.readouterr().out)["summary"]["passed"] == 1


def test_sync_runner_reports_exit_code(monkeypatch):
    import subprocess
    from odoo_test_runner.core.models import TestParams
    from odoo_test_runner.services import docker

    monkeypatch.setattr(subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a, 2, "out", "err"))
    lines = docker.run_tests_sync("odoo", TestParams(test_tags="/kits"))
    assert lines[-1] == "[Process exited with code 2]"
