"""Utilities for custom template interpolation with transcript placeholder support."""

from typing import Any


def interpolate_template(
    template: str,
    question: str,
    transcript: str,
    choices: list[str],
    **kwargs: Any
) -> str:
    """Interpolate a template with question, transcript, choices, and letters.

    This function supports custom template interpolation including the {transcript}
    placeholder for flexible positioning of transcript content within prompts.

    Args:
        template: Template string with placeholders
        question: The evaluation question
        transcript: The formatted transcript JSON
        choices: List of choice options (e.g., ["yes", "no", "unclear"])
        **kwargs: Additional template variables

    Returns:
        Fully interpolated template string

    Raises:
        ValueError: If template contains unsupported placeholders
    """
    # Generate letters (A, B, C, etc.) based on number of choices
    letters = [chr(65 + i) for i in range(len(choices))]  # A=65, B=66, etc.
    letters_str = ", ".join(letters)

    # Format choices with letters (A) choice1\nB) choice2\n...)
    formatted_choices = []
    for i, choice in enumerate(choices):
        letter = letters[i]
        formatted_choices.append(f"{letter}) {choice}")
    choices_str = "\n".join(formatted_choices)

    # Build interpolation dictionary
    template_vars = {
        'question': question,
        'transcript': transcript,
        'choices': choices_str,
        'letters': letters_str,
        **kwargs  # Allow additional variables
    }

    # Perform template interpolation
    try:
        return template.format(**template_vars)
    except KeyError as e:
        missing_key = str(e).strip("'\"")
        raise ValueError(f"Template contains unsupported placeholder: {{{missing_key}}}") from e
