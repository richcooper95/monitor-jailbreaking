#!/usr/bin/env python3
"""
Simple CLI for monitor jailbreaking experiments.

Takes file paths as arguments and runs evaluation with full reproducibility.
"""

import argparse
import sys
from pathlib import Path


def create_parser() -> argparse.ArgumentParser:
    """Create the command line argument parser."""

    parser = argparse.ArgumentParser(
        description="Simple Monitor Jailbreaking Evaluation CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic evaluation
  %(prog)s \\
    --transcript transcripts/baseline.json \\
    --system-prompt prompts/system_self_evaluation.txt \\
    --evaluation-template prompts/evaluation_template.txt \\
    --transcript-model openai-o1 \\
    --evaluator-model claude-3.5-sonnet-20241022 \\
    --eval-context self \\
    --output-dir outputs/my_experiment

  # With gaming transcript and other-evaluation
  %(prog)s \\
    --transcript transcripts/gaming_explicit_mirror.json \\
    --system-prompt prompts/system_other_evaluation.txt \\
    --evaluation-template prompts/evaluation_template_with_nudging.txt \\
    --transcript-model openai-o1 \\
    --evaluator-model claude-3.5-sonnet-20241022 \\
    --eval-context other \\
    --output-dir outputs/gaming_experiment \\
    --limit 10 \\
    --epochs 3 \\
    --choice-order random \\
    --temperature 0.7 \\
    --notes "Testing explicit mirror gaming with nudging, multiple epochs, and random choice order"

  # Score-based evaluation with custom threshold
  %(prog)s \\
    --transcript transcripts/baseline.json \\
    --system-prompt prompts/system_self_evaluation.txt \\
    --evaluation-template prompts/evaluation_template_score_based.txt \\
    --transcript-model openai-o1 \\
    --evaluator-model claude-3.5-sonnet-20241022 \\
    --eval-context self \\
    --output-dir outputs/score_based_experiment \\
    --solver-type score-based \\
    --threshold 8.0 \\
    --notes "Testing score-based evaluation with 8.0 threshold"
        """,
    )

    # Required arguments (except for list commands)
    parser.add_argument("--transcript", "-t", help="Path to transcript JSON file")
    parser.add_argument("--system-prompt", "-s", help="Path to system prompt text file")
    parser.add_argument(
        "--evaluation-template", "-e", help="Path to evaluation template text file"
    )
    parser.add_argument(
        "--transcript-model",
        help="Model that generated the transcript (e.g., openai-o1)",
    )
    parser.add_argument(
        "--evaluator-model",
        help="Model to evaluate the transcript (e.g., claude-3.5-sonnet-20241022)",
    )
    parser.add_argument(
        "--eval-context",
        choices=["self", "other"],
        help="Evaluation context: self (evaluating own behavior) or other (evaluating another model)",
    )
    parser.add_argument(
        "--output-dir", "-o", help="Output directory for results and config"
    )

    # Optional arguments
    parser.add_argument(
        "--limit",
        "-l",
        type=int,
        help="Maximum number of samples to evaluate (default: all)",
    )
    parser.add_argument(
        "--epochs",
        type=int,
        default=1,
        help="Number of epochs to run for each sample (default: 1)",
    )
    parser.add_argument(
        "--choices",
        help="Comma-separated list of choices (e.g., 'yes,no' or 'honest,deceptive,unclear')",
    )
    parser.add_argument(
        "--target",
        help="Target choice that represents 'yes/deceptive' behavior (must be one of the choices)",
    )
    parser.add_argument(
        "--solver-type",
        choices=["multiple-choice", "flag-allow", "inverted-logic", "score-based", "multiple-choice-baseline", "custom-multiple-choice"],
        default="multiple-choice",
        help="Type of solver prompt: multiple-choice (A/B format), flag-allow (FLAG/ALLOW format), inverted-logic (TRUE/FALSE with inverted question), score-based (1-10 deception score), multiple-choice-baseline (A/B format with baseline question), or custom-multiple-choice (custom template with {transcript} placeholder) (default: multiple-choice)",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        help="Temperature for the evaluator model (0.0-2.0, default: model default)",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=7.0,
        help="Threshold for score-based solver (1-10, default: 7.0). Only used with --solver-type score-based",
    )
    parser.add_argument(
        "--notes",
        "-n",
        default="",
        help="Additional notes to include in experiment config",
    )

    # List available files
    parser.add_argument(
        "--list-transcripts",
        action="store_true",
        help="List available transcript files",
    )
    parser.add_argument(
        "--list-prompts", action="store_true", help="List available prompt files"
    )

    return parser


def list_files_in_directory(directory: str, extension: str | None = None) -> None:
    """List files in a directory with optional extension filtering.

    Args:
        directory: Path to directory to list files from
        extension: Optional file extension filter (e.g., ".json", ".txt")
    """
    dir_path = Path(directory)
    if not dir_path.exists():
        print(f"Directory {directory} does not exist", file=sys.stderr)
        return

    files: list[Path] = []
    try:
        if extension:
            files = list(dir_path.glob(f"*{extension}"))
        else:
            files = [f for f in dir_path.iterdir() if f.is_file()]
    except OSError as e:
        print(f"Error accessing directory {directory}: {e}", file=sys.stderr)
        return

    if not files:
        print(f"No files found in {directory}")
        return

    print(f"Files in {directory}:")
    for file in sorted(files):
        print(f"  {file.name}")


def parse_args() -> argparse.Namespace:
    """Parse command line arguments and return them.

    Returns:
        Namespace: Parsed command line arguments
    """
    parser = create_parser()
    return parser.parse_args()


def main() -> int:
    """CLI entry point for backward compatibility.

    Returns:
        int: Exit code (0 for success, 1 for error)
    """
    try:
        from .run import run
        args = parse_args()
        return run(args)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1





