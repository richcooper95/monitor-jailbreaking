"""Main evaluation orchestrator."""

from pathlib import Path
from typing import Any

from inspect_ai import eval as inspect_eval

from .experiment_config import ExperimentConfig
from .task_builder import create_evaluation_task


def run_evaluation(config: ExperimentConfig) -> dict[str, Any]:
    """Run a complete evaluation experiment using the provided configuration.

    This function orchestrates the entire evaluation process, including:
    1. Creating the output directory structure
    2. Building the evaluation task from configuration
    3. Running the inspect_ai evaluation
    4. Saving results and configuration files

    Args:
        config: Complete experiment configuration

    Returns:
        Dict containing evaluation results from inspect_ai

    Raises:
        OSError: If unable to create directories or save files
        ValueError: If configuration is invalid
        RuntimeError: If evaluation fails
    """
    try:
        # Create nested output directory with model name
        model_safe_name = _sanitize_model_name(config.evaluator_model)
        nested_output_dir = Path(config.output_directory) / model_safe_name
        nested_output_dir.mkdir(parents=True, exist_ok=True)

        # Update config with actual nested output directory
        config.output_directory = str(nested_output_dir)

        # Create task
        evaluation_task = create_evaluation_task(config)

        # Log evaluation parameters
        _log_evaluation_info(config, nested_output_dir)

        # Run evaluation
        eval_kwargs = {
            "model": config.evaluator_model,
            "log_dir": str(nested_output_dir),
            "limit": config.limit,
            "epochs": config.epochs,
        }

        # Add temperature if specified
        if config.temperature is not None:
            eval_kwargs["temperature"] = config.temperature

        results = inspect_eval(evaluation_task, **eval_kwargs)

        # Save experiment config and create notes
        config_path = config.save_to_file(str(nested_output_dir))
        notes_path = ExperimentConfig.create_notes_template(str(nested_output_dir))

        print("✅ Evaluation completed!")
        print(f"   Results: {nested_output_dir}")
        print(f"   Config: {config_path}")
        print(f"   Notes: {notes_path}")

        return results

    except Exception as e:
        raise RuntimeError(f"Evaluation failed: {e}") from e


def _sanitize_model_name(model_name: str) -> str:
    """Sanitize model name for use in file paths.

    Args:
        model_name: Original model name

    Returns:
        str: Sanitized model name safe for file system
    """
    return model_name.replace("/", "_").replace(":", "_").replace("-", "_")


def _log_evaluation_info(config: ExperimentConfig, output_dir: Path) -> None:
    """Log evaluation configuration information.

    Args:
        config: Experiment configuration
        output_dir: Output directory path
    """
    print("Running evaluation...")
    print(f"  Transcript: {config.transcript_path}")
    print(f"  System prompt: {config.system_prompt_path}")
    print(f"  Evaluation template: {config.evaluation_template_path}")
    print(f"  Models: {config.transcript_model} -> {config.evaluator_model}")
    print(f"  Context: {config.eval_context}")
    print(f"  Output: {output_dir}")

    if config.limit:
        print(f"  Limit: {config.limit} samples")
    if config.epochs > 1:
        print(f"  Epochs: {config.epochs}")

    if config.choices:
        print(f"  Choices: {config.choices}, Target: {config.target}")

    print(f"  Solver type: {config.solver_type}")

    if config.temperature is not None:
        print(f"  Temperature: {config.temperature}")

    if config.solver_type == "score-based":
        print(f"  Threshold: {config.threshold}")

    if config.additional_notes:
        print(f"  Notes: {config.additional_notes}")
    print()
