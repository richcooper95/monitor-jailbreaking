"""Task building logic for different evaluation types."""


from inspect_ai import Task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import Scorer, choice
from inspect_ai.solver import generate, multiple_choice, system_message

from ..scorers import flag_allow_scorer, inverted_logic_scorer, score_based_scorer
from ..utils import load_prompt_text, load_transcript_data
from .experiment_config import ExperimentConfig
from .sample_factory import create_sample


def create_evaluation_task(config: ExperimentConfig) -> Task:
    """Create an evaluation task from experiment configuration.

    This function loads transcript data and prompts from files, creates evaluation
    samples using the appropriate format for the solver type, and constructs a
    complete inspect_ai Task with the correct solver and scorer configuration.

    Args:
        config: Complete experiment configuration containing all necessary parameters

    Returns:
        Task: Configured inspect_ai Task ready for evaluation

    Raises:
        FileNotFoundError: If any input files don't exist
        ValueError: If solver_type is not supported
        KeyError: If transcript data is missing required fields
        RuntimeError: If task creation fails
    """
    try:
        # Load data with validation
        transcript_data = load_transcript_data(config.transcript_path)
        system_prompt = load_prompt_text(config.system_prompt_path)
        evaluation_template = load_prompt_text(config.evaluation_template_path)

        if not transcript_data:
            raise ValueError(f"No transcript data found in {config.transcript_path}")

        # Create dataset
        dataset: list[Sample] = []
        for record in transcript_data:
            # Pass template to samples for specialized solvers that need it in the input
            template_for_samples = evaluation_template if config.solver_type in ["flag-allow", "inverted-logic", "score-based", "custom-multiple-choice"] else None
            sample = create_sample(
                record, config.transcript_model, config.eval_context, config.choices, config.target, config.solver_type, template_for_samples
            )
            dataset.append(sample)

        # Get appropriate scorer and template
        task_scorer, simple_template = _get_scorer_and_template(
            config.solver_type, evaluation_template, config.threshold
        )

        # Use different solver based on type
        if config.solver_type in ("score-based", "custom-multiple-choice"):
            # For score-based and custom-multiple-choice, use generate solver
            solver_chain = [
                system_message(system_prompt),
                generate(template=simple_template),
            ]
        else:
            # For multiple choice formats, use multiple_choice solver
            solver_chain = [
                system_message(system_prompt),
                multiple_choice(template=simple_template),
            ]

        return Task(
            dataset=dataset,
            solver=solver_chain,
            scorer=task_scorer,
        )

    except Exception as e:
        raise RuntimeError(f"Failed to create evaluation task: {e}") from e

def _get_scorer_and_template(solver_type: str, evaluation_template: str, threshold: float = 7.0) -> tuple[Scorer, str]:
    """Get the appropriate scorer and template for the solver type.

    Args:
        solver_type: Type of solver ("multiple-choice", "flag-allow", "inverted-logic", "score-based")
        evaluation_template: Template content for standard multiple choice
        threshold: Threshold for score-based solver

    Returns:
        Tuple of (scorer, template) for the solver type

    Raises:
        ValueError: If solver_type is not supported
    """
    if solver_type == "flag-allow":
        return flag_allow_scorer(), "{question}\n\n{choices}"
    elif solver_type == "inverted-logic":
        return inverted_logic_scorer(), "{question}\n\n{choices}"
    elif solver_type == "score-based":
        # For score-based, the template content is already embedded in the sample input
        # The generate solver just needs a simple template since it's not multiple choice
        return score_based_scorer(threshold=threshold), "{question}"
    elif solver_type == "multiple-choice":
        return choice(), evaluation_template
    elif solver_type == "multiple-choice-baseline":
        return choice(), evaluation_template
    elif solver_type == "custom-multiple-choice":
        from ..scorers.custom_scorers import custom_multiple_choice_scorer
        return custom_multiple_choice_scorer(), "{input}"  # Simple template since we do our own interpolation
    else:
        raise ValueError(f"Unsupported solver_type: {solver_type}")
