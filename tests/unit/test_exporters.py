"""Tests for exporters."""
import pytest
import json
from odoo_test_runner.exporters import json_export, csv_export, html_export


class TestJsonExport:
    """Tests for JSON exporter."""

    def test_export_json(self, sample_test_run):
        """Test JSON export."""
        result = json_export.export(sample_test_run)
        data = json.loads(result)

        assert data["run_id"] == sample_test_run.id
        assert data["container"] == sample_test_run.container
        assert data["test_tags"] == sample_test_run.test_tags
        assert data["status"] == "failed"
        assert data["summary"]["total"] == 2
        assert data["summary"]["passed"] == 1
        assert data["summary"]["failed"] == 1
        assert len(data["results"]) == 2

    def test_export_json_results_structure(self, sample_test_run):
        """Test JSON export result structure."""
        result = json_export.export(sample_test_run)
        data = json.loads(result)

        for r in data["results"]:
            assert "module" in r
            assert "test_class" in r
            assert "test_method" in r
            assert "status" in r


class TestCsvExport:
    """Tests for CSV exporter."""

    def test_export_csv(self, sample_test_run):
        """Test CSV export."""
        result = csv_export.export(sample_test_run)
        lines = result.strip().split("\n")

        # Header + 2 results
        assert len(lines) == 3

        # Check header
        header = lines[0]
        assert "Module" in header
        assert "Test Class" in header
        assert "Status" in header

    def test_export_csv_content(self, sample_test_run):
        """Test CSV export content."""
        result = csv_export.export(sample_test_run)
        lines = result.strip().split("\n")

        # Check first result
        assert "my_module" in lines[1]
        assert "TestFeature" in lines[1]
        assert "passed" in lines[1]

        # Check second result
        assert "failed" in lines[2]


class TestHtmlExport:
    """Tests for HTML exporter."""

    def test_export_html(self, sample_test_run):
        """Test HTML export."""
        result = html_export.export(sample_test_run)

        assert "<!DOCTYPE html>" in result
        assert sample_test_run.container in result
        assert sample_test_run.test_tags in result

    def test_export_html_contains_summary(self, sample_test_run):
        """Test HTML contains summary."""
        result = html_export.export(sample_test_run)

        # Should contain summary counts
        assert "Total" in result
        assert "Passed" in result
        assert "Failed" in result

    def test_export_html_contains_results(self, sample_test_run):
        """Test HTML contains test results."""
        result = html_export.export(sample_test_run)

        assert "TestFeature" in result
        assert "test_create" in result
        assert "test_delete" in result

    def test_export_html_status_badges(self, sample_test_run):
        """Test HTML has status badges."""
        result = html_export.export(sample_test_run)

        # Check for status badges (using Tailwind classes)
        assert "bg-green" in result  # Passed
        assert "bg-red" in result    # Failed
