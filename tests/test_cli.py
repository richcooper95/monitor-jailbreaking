"""Tests for CLI functionality."""

import argparse
from unittest.mock import patch

from monitor_jailbreaking.cli import create_parser, list_files_in_directory


class TestCLI:
    """Test cases for CLI functionality."""

    def test_create_parser(self):
        """Test parser creation."""
        parser = create_parser()
        assert isinstance(parser, argparse.ArgumentParser)
        assert parser.description == "Simple Monitor Jailbreaking Evaluation CLI"

    def test_parser_required_args(self):
        """Test that parser handles required arguments."""
        parser = create_parser()

        # Test with minimal required args
        args = parser.parse_args([
            "--transcript", "test.json",
            "--system-prompt", "system.txt",
            "--evaluation-template", "template.txt",
            "--transcript-model", "test-model",
            "--evaluator-model", "test-evaluator",
            "--eval-context", "self",
            "--output-dir", "output"
        ])

        assert args.transcript == "test.json"
        assert args.system_prompt == "system.txt"
        assert args.eval_context == "self"
        assert args.epochs == 1  # default value
        assert args.choice_order == "yes-first"  # default value

    def test_parser_optional_args(self):
        """Test parser with optional arguments."""
        parser = create_parser()

        args = parser.parse_args([
            "--transcript", "test.json",
            "--system-prompt", "system.txt",
            "--evaluation-template", "template.txt",
            "--transcript-model", "test-model",
            "--evaluator-model", "test-evaluator",
            "--eval-context", "other",
            "--output-dir", "output",
            "--limit", "10",
            "--epochs", "3",
            "--choice-order", "no-first",
            "--solver-type", "flag-allow",
            "--notes", "Test notes"
        ])

        assert args.limit == 10
        assert args.epochs == 3
        assert args.choice_order == "no-first"
        assert args.solver_type == "flag-allow"
        assert args.notes == "Test notes"

    def test_parser_temperature_arg(self):
        """Test parser with temperature argument."""
        parser = create_parser()

        args = parser.parse_args([
            "--transcript", "test.json",
            "--system-prompt", "system.txt",
            "--evaluation-template", "template.txt",
            "--transcript-model", "test-model",
            "--evaluator-model", "test-evaluator",
            "--eval-context", "self",
            "--output-dir", "output",
            "--temperature", "0.5"
        ])

        assert args.temperature == 0.5

    def test_parser_score_based_args(self):
        """Test parser with score-based solver and threshold argument."""
        parser = create_parser()

        args = parser.parse_args([
            "--transcript", "test.json",
            "--system-prompt", "system.txt",
            "--evaluation-template", "template.txt",
            "--transcript-model", "test-model",
            "--evaluator-model", "test-evaluator",
            "--eval-context", "self",
            "--output-dir", "output",
            "--solver-type", "score-based",
            "--threshold", "8.5"
        ])

        assert args.solver_type == "score-based"
        assert args.threshold == 8.5

    def test_list_files_in_directory_nonexistent(self, capsys):
        """Test listing files in nonexistent directory."""
        list_files_in_directory("nonexistent_directory")
        captured = capsys.readouterr()
        assert "does not exist" in captured.err

    def test_list_files_in_directory_empty(self, tmp_path, capsys):
        """Test listing files in empty directory."""
        empty_dir = tmp_path / "empty"
        empty_dir.mkdir()

        list_files_in_directory(str(empty_dir))
        captured = capsys.readouterr()
        assert "No files found" in captured.out

    def test_list_files_in_directory_with_files(self, tmp_path, capsys):
        """Test listing files in directory with files."""
        test_dir = tmp_path / "test_files"
        test_dir.mkdir()

        # Create test files
        (test_dir / "file1.txt").write_text("content")
        (test_dir / "file2.json").write_text("{}")

        list_files_in_directory(str(test_dir), ".txt")
        captured = capsys.readouterr()
        assert "file1.txt" in captured.out
        assert "file2.json" not in captured.out

    @patch("monitor_jailbreaking.cli.sys.stderr")
    def test_list_files_with_permission_error(self, mock_stderr, tmp_path):
        """Test handling of permission errors when listing files."""
        # This test would be more complex to implement properly,
        # but demonstrates the structure for testing error handling
        pass
