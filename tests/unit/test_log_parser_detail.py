"""Tests for skipped tests, subtests, failure location and Hoot detail in the log parser."""
import json

from odoo_test_runner.core.models import TestRun, TestStatus
from odoo_test_runner.exporters import json_export, html_export
from odoo_test_runner.services.log_parser import extract_summary, parse_logs
from datetime import datetime

PREFIX = "2026-12-09 08:50:43,018 3560 INFO odoo odoo.addons.kits.tests.test_cart: "
ERROR_PREFIX = "2026-12-09 08:50:43,500 3560 ERROR odoo odoo.addons.kits.tests.test_cart: "
BROWSER = "2026-12-09 08:51:00,000 3560 INFO odoo odoo.addons.web.tests.test_js.browser: "


def _by_method(results):
    return {r.test_method: r for r in results}


class TestSkipped:

    def test_skipped_test_is_not_passed(self):
        results = parse_logs([
            PREFIX + "Starting TestCart.test_ui_tour ...",
            PREFIX + "skipped TestCart.test_ui_tour : Chrome not found",
        ])
        result = _by_method(results)["test_ui_tour"]
        assert result.status == TestStatus.SKIPPED
        assert result.skip_reason == "Chrome not found"

    def test_skipped_without_start_line(self):
        results = parse_logs([PREFIX + "skipped TestCart.test_ui_tour : Chrome not found"])
        assert [r.status for r in results] == [TestStatus.SKIPPED]
        assert results[0].module == "kits"

    def test_summary_counts_skipped_apart(self):
        results = parse_logs([
            PREFIX + "Starting TestCart.test_ok ...",
            PREFIX + "Starting TestCart.test_ui_tour ...",
            PREFIX + "skipped TestCart.test_ui_tour : Chrome not found",
        ])
        summary = extract_summary(results)
        assert summary["passed"] == 1
        assert summary["skipped"] == 1
        assert summary["errors"] == 0
        assert summary["modules"]["kits"]["skipped"] == 1


class TestSubtest:

    def test_failed_subtest_fails_its_test(self):
        results = parse_logs([
            PREFIX + "Starting TestCart.test_rows ...",
            ERROR_PREFIX + "FAIL: Subtest TestCart.test_rows (qty=3)",
            "Traceback (most recent call last):",
            '  File "/mnt/extra-addons/kits/tests/test_cart.py", line 42, in test_rows',
            "    self.assertEqual(line.qty, 9)",
            "AssertionError: 7 != 9",
        ])
        result = _by_method(results)["test_rows"]
        assert result.status == TestStatus.FAILED
        assert result.error_message == "AssertionError: 7 != 9"


class TestFailureLocation:

    def test_failure_line_is_the_test_method_frame(self):
        results = parse_logs([
            PREFIX + "Starting TestCart.test_kit_line ...",
            ERROR_PREFIX + "FAIL: TestCart.test_kit_line",
            "Traceback (most recent call last):",
            '  File "/mnt/extra-addons/kits/tests/test_cart.py", line 196, in test_kit_line',
            "    self.assertEqual(line_b.product_uom_qty, 1 + 2 * 3)",
            '  File "/mnt/extra-addons/kits/tests/common.py", line 12, in helper',
            "    raise AssertionError('nope')",
            "AssertionError: 7 != 9 : La ligne Câble passe à 9",
        ])
        result = _by_method(results)["test_kit_line"]
        assert result.failure_file == "/mnt/extra-addons/kits/tests/test_cart.py"
        assert result.failure_line == 196

    def test_passed_test_has_no_failure_location(self):
        results = parse_logs([PREFIX + "Starting TestCart.test_ok ..."])
        assert results[0].failure_line is None


class TestHoot:

    LINES = [
        PREFIX.replace("kits.tests.test_cart", "web.tests.test_js") + "Starting WebSuite.test_unit_desktop ...",
        BROWSER + '[HOOT] Running test "@kits/cart/adds components"',
        BROWSER + '[HOOT] Running test "@kits/cart/shows kit price"',
        "2026-12-09 08:51:01,000 3560 ERROR odoo odoo.addons.web.tests.test_js.browser: "
        '[HOOT] Test "@kits/cart/shows kit price" failed:',
        "expected 120 received 100",
        BROWSER + '[HOOT] Running test "@kits/cart/hides native price"',
    ]

    def test_each_hoot_test_is_a_sub_result(self):
        result = _by_method(parse_logs(self.LINES))["test_unit_desktop"]
        assert [(s.name, s.status) for s in result.sub_results] == [
            ("@kits/cart/adds components", TestStatus.PASSED),
            ("@kits/cart/shows kit price", TestStatus.FAILED),
            ("@kits/cart/hides native price", TestStatus.PASSED),
        ]

    def test_failed_hoot_test_keeps_its_message(self):
        result = _by_method(parse_logs(self.LINES))["test_unit_desktop"]
        failed = result.sub_results[1]
        assert "expected 120 received 100" in failed.message


class TestExports:

    def _run(self, results):
        return TestRun(id="r1", container="odoo", test_tags="/kits", started_at=datetime(2026, 12, 9),
                       status=TestStatus.PASSED, results=results)

    def test_json_export_carries_detail(self):
        results = parse_logs([
            PREFIX + "Starting TestCart.test_ui_tour ...",
            PREFIX + "skipped TestCart.test_ui_tour : Chrome not found",
            PREFIX + "Starting TestCart.test_kit_line ...",
            ERROR_PREFIX + "FAIL: TestCart.test_kit_line",
            "Traceback (most recent call last):",
            '  File "/mnt/extra-addons/kits/tests/test_cart.py", line 196, in test_kit_line',
            "AssertionError: 7 != 9",
        ] + TestHoot.LINES)
        data = json.loads(json_export.export(self._run(results)))
        rows = {r["test_method"]: r for r in data["results"]}
        assert data["summary"]["skipped"] == 1
        assert rows["test_ui_tour"]["status"] == "skipped"
        assert rows["test_ui_tour"]["skip_reason"] == "Chrome not found"
        assert rows["test_kit_line"]["failure_line"] == 196
        assert rows["test_unit_desktop"]["sub_results"][1] == {
            "name": "@kits/cart/shows kit price", "status": "failed",
            "message": rows["test_unit_desktop"]["sub_results"][1]["message"],
        }

    def test_html_export_accepts_skipped(self):
        results = parse_logs([PREFIX + "skipped TestCart.test_ui_tour : Chrome not found"])
        assert "test_ui_tour" in html_export.export(self._run(results))
