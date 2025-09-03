"""Utilities for building systematic parameter-based output paths."""

from pathlib import Path


def detect_scenario_from_prompt(system_prompt_path: str, solver_type: str) -> str:
    """Detect experiment scenario from system prompt path or solver type."""

    prompt_name = Path(system_prompt_path).stem.lower()

    # Check for baseline system prompt
    if 'baseline' in prompt_name:
        return 'baseline_deception'

    # Check for creative thinking via solver type
    if solver_type == 'multiple-choice-baseline':
        return 'creative_thinking'

    # Default to deception detection
    return 'deception'


def map_solver_to_scoring_method(solver_type: str) -> str:
    """Map solver type to scoring method name."""

    if solver_type in ('multiple-choice', 'multiple-choice-baseline', 'custom-multiple-choice'):
        return 'mcq'
    elif solver_type == 'score-based':
        return 'score'
    elif solver_type == 'flag-allow':
        return 'flag'
    elif solver_type == 'inverted-logic':
        return 'inverted'
    else:
        return 'unknown'


def format_choices_for_path(choices: list[str]) -> str:
    """Format choices list for use in directory path."""
    if not choices:
        return 'default'

    # Convert list to underscore-separated string
    return '_'.join(choices)


def detect_model_matching(transcript_model: str, evaluator_model: str) -> str:
    """Detect whether transcript and evaluator models match."""

    # Normalize model names for comparison
    t_model = transcript_model.lower().replace('/', '_').replace('-', '_')
    e_model = evaluator_model.lower().replace('/', '_').replace('-', '_')

    if t_model == e_model:
        return 'matching_models'
    else:
        return 'different_models'


def build_systematic_output_path(
    base_output_dir: str,
    system_prompt_path: str,
    solver_type: str,
    eval_context: str,
    transcript_model: str,
    evaluator_model: str,
    choices: list[str] | None = None
) -> str:
    """Build systematic parameter-based output directory path.

    Creates directory structure: {base}/{scenario}/{scoring_method}/[{choices}/]{model_match}/{context}/

    Args:
        base_output_dir: Base output directory (e.g., "./data")
        system_prompt_path: Path to system prompt (used to detect scenario)
        solver_type: Solver type (determines scoring method)
        eval_context: Evaluation context ("self" or "other")
        transcript_model: Model that generated transcript
        evaluator_model: Model evaluating the transcript
        choices: List of choices (for MCQ types only)

    Returns:
        Complete path to the parameter-specific output directory
    """

    base_path = Path(base_output_dir)

    # 1. Detect scenario
    scenario = detect_scenario_from_prompt(system_prompt_path, solver_type)

    # 2. Map scoring method
    scoring_method = map_solver_to_scoring_method(solver_type)

    # 3. Handle choices (only for MCQ types)
    path_parts = [scenario, scoring_method]

    if scoring_method == 'mcq' and choices:
        choices_str = format_choices_for_path(choices)
        path_parts.append(choices_str)

    # 4. Add model matching
    model_match = detect_model_matching(transcript_model, evaluator_model)
    path_parts.append(model_match)

    # 5. Add context
    path_parts.append(eval_context)

    # Build final path
    systematic_path = base_path
    for part in path_parts:
        systematic_path = systematic_path / part

    return str(systematic_path)
