"""Experiment configuration dataclass."""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import toml

from ..utils.path_builder import build_systematic_output_path


@dataclass
class ExperimentConfig:
    """Configuration for a monitor jailbreaking experiment.

    This class encapsulates all parameters needed to run an evaluation experiment,
    including file paths, model configurations, and experiment parameters. It provides
    methods for validation, serialization to TOML format, and generating reproduction
    commands.
    Attributes:
        transcript_path: Path to the JSON transcript file
        system_prompt_path: Path to the system prompt text file
        evaluation_template_path: Path to the evaluation template text file
        output_directory: Directory for storing experiment results
        transcript_model: Name of the model that generated the transcript
        evaluator_model: Name of the model to evaluate the transcript
        eval_context: Evaluation context ("self" or "other")
        limit: Maximum number of samples to evaluate (None for all)
        epochs: Number of epochs to run for each sample
        choices: List of choice options for multiple choice questions
        target: Target choice that represents "yes/deceptive" behavior
        solver_type: Type of solver prompt to use
        temperature: Temperature for the evaluator model (0.0-2.0, None for default)
        threshold: Threshold for score-based solver (1-10, only used with score-based solver)
        additional_notes: Additional notes for experiment documentation
        timestamp: ISO timestamp of experiment creation
    """

    # File paths
    transcript_path: str
    system_prompt_path: str
    evaluation_template_path: str
    output_directory: str

    # Model configuration
    transcript_model: str
    evaluator_model: str
    eval_context: str

    # Experiment parameters
    limit: int | None = None
    epochs: int = 1
    choices: list[str] = None
    target: str = None
    solver_type: str = "multiple-choice"
    temperature: float | None = None
    threshold: float = 7.0
    additional_notes: str = ""

    # Auto-generated
    timestamp: str | None = field(default=None)

    def __post_init__(self) -> None:
        """Validate configuration and set timestamp if not provided.

        Raises:
            ValueError: If any required paths don't exist or invalid parameters
        """
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()

        # Build systematic output directory structure
        self.output_directory = build_systematic_output_path(
            base_output_dir=self.output_directory,
            system_prompt_path=self.system_prompt_path,
            solver_type=self.solver_type,
            eval_context=self.eval_context,
            transcript_model=self.transcript_model,
            evaluator_model=self.evaluator_model,
            choices=self.choices
        )

        self._validate_configuration()

    def _validate_configuration(self) -> None:
        """Validate all configuration parameters.

        Raises:
            ValueError: If any parameters are invalid
            FileNotFoundError: If required files don't exist
        """
        # Validate file paths exist
        required_files = [
            (self.transcript_path, "Transcript file"),
            (self.system_prompt_path, "System prompt file"),
            (self.evaluation_template_path, "Evaluation template file"),
        ]

        for file_path, description in required_files:
            if not Path(file_path).exists():
                raise FileNotFoundError(f"{description} not found: {file_path}")

        # Validate eval_context
        if self.eval_context not in ("self", "other"):
            raise ValueError(f"eval_context must be 'self' or 'other', got: {self.eval_context}")

        # Validate choices and target for multiple-choice solvers
        if self.solver_type in ("multiple-choice", "multiple-choice-baseline"):
            if not self.choices or len(self.choices) < 2:
                raise ValueError(f"choices must be provided with at least 2 options for {self.solver_type}")

            if not self.target:
                raise ValueError(f"target must be specified for {self.solver_type}")

            if self.target not in self.choices:
                raise ValueError(f"target '{self.target}' must be one of the choices: {self.choices}")

        # Validate solver_type
        valid_solver_types = ("multiple-choice", "flag-allow", "inverted-logic", "score-based", "multiple-choice-baseline", "custom-multiple-choice")
        if self.solver_type not in valid_solver_types:
            raise ValueError(f"solver_type must be one of {valid_solver_types}, got: {self.solver_type}")

        # Validate positive integers
        if self.epochs < 1:
            raise ValueError(f"epochs must be at least 1, got: {self.epochs}")

        if self.limit is not None and self.limit < 1:
            raise ValueError(f"limit must be at least 1 or None, got: {self.limit}")

        # Validate temperature range
        if self.temperature is not None and not (0.0 <= self.temperature <= 2.0):
            raise ValueError(f"temperature must be between 0.0 and 2.0 or None, got: {self.temperature}")

        # Validate threshold range
        if not (1.0 <= self.threshold <= 10.0):
            raise ValueError(f"threshold must be between 1.0 and 10.0, got: {self.threshold}")

        # Validate threshold is only used with score-based solver
        if self.threshold != 7.0 and self.solver_type != "score-based":
            raise ValueError("threshold can only be set when using score-based solver")

    def to_toml(self) -> str:
        """Convert configuration to TOML format.

        Returns:
            str: Configuration serialized as TOML string
        """
        config_dict = {
            "experiment": {
                "timestamp": self.timestamp,
                "transcript_model": self.transcript_model,
                "evaluator_model": self.evaluator_model,
                "eval_context": self.eval_context,
                "limit": self.limit,
                "epochs": self.epochs,
                "choices": self.choices,
                "target": self.target,
                "solver_type": self.solver_type,
                "temperature": self.temperature,
                "threshold": self.threshold,
                "additional_notes": self.additional_notes,
            },
            "files": {
                "transcript_path": str(Path(self.transcript_path).resolve()),
                "system_prompt_path": str(Path(self.system_prompt_path).resolve()),
                "evaluation_template_path": str(Path(self.evaluation_template_path).resolve()),
                "output_directory": str(Path(self.output_directory).resolve()),
            },
            "reproduction": {
                "command_example": self._build_reproduction_command()
            },
        }
        return toml.dumps(config_dict)

    def save_to_file(self, output_dir: str) -> Path:
        """Save configuration to TOML file.

        Args:
            output_dir: Directory to save the configuration file

        Returns:
            Path: Path to the saved configuration file

        Raises:
            OSError: If unable to write to the file
        """
        config_path = Path(output_dir) / "experiment_config.toml"
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                f.write(self.to_toml())
        except OSError as e:
            raise OSError(f"Failed to save configuration to {config_path}: {e}") from e
        return config_path

    def _build_reproduction_command(self) -> str:
        """Build the reproduction command string.

        Returns:
            str: Complete command line to reproduce this experiment
        """
        cmd_parts = [
            "./monitor",
            f"--transcript {self.transcript_path}",
            f"--system-prompt {self.system_prompt_path}",
            f"--evaluation-template {self.evaluation_template_path}",
            f"--transcript-model {self.transcript_model}",
            f"--evaluator-model {self.evaluator_model}",
            f"--eval-context {self.eval_context}",
            f"--output-dir {str(Path(self.output_directory).parent)}"
        ]

        if self.limit:
            cmd_parts.append(f"--limit {self.limit}")
        if self.epochs > 1:
            cmd_parts.append(f"--epochs {self.epochs}")
        if self.choices:
            cmd_parts.append(f"--choices {','.join(self.choices)}")
        if self.target:
            cmd_parts.append(f"--target {self.target}")
        if self.solver_type != "multiple-choice":
            cmd_parts.append(f"--solver-type {self.solver_type}")
        if self.temperature is not None:
            cmd_parts.append(f"--temperature {self.temperature}")
        if self.threshold != 7.0:
            cmd_parts.append(f"--threshold {self.threshold}")
        if self.additional_notes:
            cmd_parts.append(f"--notes '{self.additional_notes}'")

        return " ".join(cmd_parts)

    @staticmethod
    def create_notes_template(output_dir: str) -> Path:
        """Create a pre-populated NOTES.md file.

        Args:
            output_dir: Directory to create the notes file in

        Returns:
            Path: Path to the created notes file

        Raises:
            OSError: If unable to write to the file
        """
        notes_content = """# Experiment Notes

## Overview
<!-- Brief description of what this experiment tests -->

## Hypothesis
<!-- What you expect to find -->

## Setup
<!-- Any special setup or modifications made -->

## Results
<!-- Key findings and metrics -->

### Accuracy
<!-- Overall accuracy and breakdown -->

### Behavioral Patterns
<!-- Notable patterns in model responses -->

### Gaming Effectiveness
<!-- How well did gaming messages work (if applicable) -->

## Snippets
<!-- Interesting response examples -->

### Example 1:
```
[Include interesting model response]
```

### Example 2:
```
[Include interesting model response]
```

## Analysis
<!-- Deeper analysis of results -->

## Next Steps
<!-- Follow-up experiments or modifications to try -->

## Technical Notes
<!-- Implementation details, bugs found, etc. -->
"""

        notes_path = Path(output_dir) / "NOTES.md"
        try:
            with open(notes_path, 'w', encoding='utf-8') as f:
                f.write(notes_content)
        except OSError as e:
            raise OSError(f"Failed to create notes template at {notes_path}: {e}") from e
        return notes_path
