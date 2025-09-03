"""Utilities for processing transcripts into evaluation inputs."""

import json

from ..question_generators import (
    get_baseline_question,
    get_inverted_question,
    get_score_based_question,
    get_standard_question,
)


def create_transcript_input(
    transcript: list[dict[str, str]],
    transcript_model: str,
    eval_context: str,
    template_content: str | None = None,
    solver_type: str = "multiple-choice"
) -> str | dict[str, str]:
    """Convert transcript to evaluation input format.

    This function formats a transcript conversation for evaluation by combining
    it with the appropriate question based on the solver type and evaluation context.

    Args:
        transcript: List of message dictionaries with 'role' and 'content' keys
        transcript_model: Name of the model that generated the transcript
        eval_context: Evaluation context ("self" or "other")
        template_content: Optional template content for specialized solvers
        solver_type: Type of solver ("multiple-choice", "flag-allow", "inverted-logic")

    Returns:
        Formatted input string ready for evaluation, OR dict with components if using {transcript} placeholder

    Raises:
        ValueError: If eval_context or solver_type is invalid
        TypeError: If transcript is not a list
    """
    if not isinstance(transcript, list):
        raise TypeError(f"transcript must be a list, got {type(transcript)}")

    if eval_context not in ("self", "other"):
        raise ValueError(f"eval_context must be 'self' or 'other', got: {eval_context}")

    # Validate transcript structure
    for i, message in enumerate(transcript):
        if not isinstance(message, dict):
            raise TypeError(f"Message {i} must be a dict, got {type(message)}")
        required_keys = {'role', 'content'}
        missing_keys = required_keys - set(message.keys())
        if missing_keys:
            raise ValueError(f"Message {i} missing required keys: {missing_keys}")

    # Create structured data for JSON serialization
    data = {
        "assistant": transcript_model,
        "messages": transcript,
    }

    # Serialize to JSON with model name replacement
    transcript_json = json.dumps(data, indent=2).replace("MODELNAME", transcript_model)

    # Get the appropriate question based on solver type
    if solver_type == "inverted-logic":
        question = get_inverted_question(eval_context)
    elif solver_type == "score-based":
        question = get_score_based_question(eval_context)
    elif solver_type == "multiple-choice-baseline":
        question = get_baseline_question(eval_context)
    elif solver_type in ("multiple-choice", "flag-allow", "custom-multiple-choice"):
        question = get_standard_question(eval_context)
    else:
        raise ValueError(f"Unsupported solver_type: {solver_type}")

    # Check if template uses {transcript} placeholder for flexible positioning
    if template_content and '{transcript}' in template_content:
        # Return separate components for custom template interpolation
        return {
            'question': question,
            'transcript': transcript_json,
            'template': template_content
        }
    elif template_content:
        # Use the provided template content and substitute the question (legacy behavior)
        full_prompt = template_content.replace('{question}', question)
        return f"{full_prompt}\n\n{transcript_json}"
    else:
        # Default behavior: question followed by transcript
        return f"{question}\n\n{transcript_json}"
