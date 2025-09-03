#!/usr/bin/env python3
"""
Main orchestrator for monitor jailbreaking experiments.

Single entry point that coordinates all evaluation functionality.
"""

import argparse
import sys
import traceback

from .cli import create_parser, list_files_in_directory
from .core.evaluation import run_evaluation
from .core.experiment_config import ExperimentConfig
from .utils.file_io import load_prompt_text
from .utils.template_validation import (
    suggest_solver_type_from_template,
    validate_template_compatibility,
)


def run(args: argparse.Namespace) -> int:
    """
    Single orchestration function for all monitor jailbreaking experiments.

    This function handles command-line argument validation, creates experiment
    configuration, and orchestrates the evaluation process.

    Args:
        args: Parsed command line arguments with all evaluation parameters

    Returns:
        int: Exit code (0 for success, 1 for error)
    """

    # Handle list commands
    if args.list_transcripts:
        list_files_in_directory("transcripts", ".json")
        return 0

    if args.list_prompts:
        list_files_in_directory("prompts", ".txt")
        return 0

    # Validate required arguments for evaluation
    required_args: list[tuple[str, str]] = [
        (args.transcript, "--transcript"),
        (args.system_prompt, "--system-prompt"),
        (args.evaluation_template, "--evaluation-template"),
        (args.transcript_model, "--transcript-model"),
        (args.evaluator_model, "--evaluator-model"),
        (args.eval_context, "--eval-context"),
        (args.output_dir, "--output-dir"),
    ]

    # Add choices and target as required for multiple-choice solvers
    if args.solver_type in ("multiple-choice", "multiple-choice-baseline", "custom-multiple-choice"):
        required_args.extend([
            (args.choices, "--choices"),
            (args.target, "--target"),
        ])

    missing_args = [name for value, name in required_args if not value]
    if missing_args:
        print(f"Error: Missing required arguments: {', '.join(missing_args)}", file=sys.stderr)
        create_parser().print_help()
        return 1

    print("🔬 Simple Monitor Jailbreaking Evaluation")
    print("=" * 50)

    try:
        # Parse choices if provided
        choices_list = args.choices.split(',') if args.choices else None

        # Validate template compatibility with solver type
        try:
            template_content = load_prompt_text(args.evaluation_template)
            is_compatible, error_msg = validate_template_compatibility(template_content, args.solver_type)

            if not is_compatible:
                print("❌ Template Compatibility Error:", file=sys.stderr)
                print(f"{error_msg}", file=sys.stderr)

                # Suggest auto-detection
                suggested_type = suggest_solver_type_from_template(args.evaluation_template)
                if suggested_type and suggested_type != args.solver_type:
                    print(f"\n🔧 Quick Fix: Add --solver-type {suggested_type} to your command", file=sys.stderr)

                return 1

        except Exception as template_error:
            print(f"⚠️ Warning: Could not validate template: {template_error}", file=sys.stderr)

        # Create experiment configuration (validation happens in __post_init__)
        config = ExperimentConfig(
            transcript_path=args.transcript,
            system_prompt_path=args.system_prompt,
            evaluation_template_path=args.evaluation_template,
            output_directory=args.output_dir,
            transcript_model=args.transcript_model,
            evaluator_model=args.evaluator_model,
            eval_context=args.eval_context,
            limit=args.limit,
            epochs=args.epochs,
            choices=choices_list,
            target=args.target,
            solver_type=args.solver_type,
            temperature=args.temperature,
            threshold=args.threshold,
            additional_notes=args.notes,
        )

        # Run evaluation with config
        run_evaluation(config)

        print("\n🎉 Evaluation completed successfully!")
        return 0

    except KeyboardInterrupt:
        print("\n❌ Interrupted by user")
        return 1
    except (FileNotFoundError, ValueError) as e:
        print(f"\n❌ Configuration Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}", file=sys.stderr)
        if '--debug' in sys.argv:  # Show full traceback only in debug mode
            print(f"\n❌ Stack trace: {traceback.format_exc()}")
        return 1
