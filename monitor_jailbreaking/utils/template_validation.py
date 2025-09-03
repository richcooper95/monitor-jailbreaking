"""Template validation and auto-detection utilities."""

import re


def detect_template_type(template_content: str) -> str:
    """Auto-detect the appropriate solver type based on template placeholders.

    Args:
        template_content: The template content to analyze

    Returns:
        Suggested solver type based on detected placeholders

    Raises:
        ValueError: If template contains unsupported placeholder combinations
    """
    placeholders = set(re.findall(r'\{(\w+)\}', template_content))

    # Check for transcript placeholder
    if 'transcript' in placeholders:
        return 'custom-multiple-choice'

    # Standard multiple choice templates
    standard_placeholders = {'question', 'choices', 'letters'}
    if placeholders.issubset(standard_placeholders):
        return 'multiple-choice'

    # Check for specialized formats
    if any(placeholder in template_content.lower() for placeholder in ['flag', 'allow']):
        return 'flag-allow'

    if any(placeholder in template_content.lower() for placeholder in ['true', 'false']):
        return 'inverted-logic'

    if 'score' in template_content.lower():
        return 'score-based'

    # Default to multiple choice for simple templates
    return 'multiple-choice'


def validate_template_compatibility(
    template_content: str,
    solver_type: str
) -> tuple[bool, str | None]:
    """Validate that a template is compatible with the specified solver type.

    Args:
        template_content: The template content to validate
        solver_type: The solver type to validate against

    Returns:
        Tuple of (is_compatible, error_message)
        If compatible, error_message is None
        If incompatible, error_message explains the issue and suggests fixes
    """
    placeholders = set(re.findall(r'\{(\w+)\}', template_content))



    # Special handling for custom-multiple-choice
    if solver_type == 'custom-multiple-choice':
        if 'transcript' not in placeholders:
            suggested_type = detect_template_type(template_content)
            return False, (
                f"Template missing required {{transcript}} placeholder for custom-multiple-choice solver.\n"
                f"💡 Suggestion: Use --solver-type {suggested_type} instead, or add {{transcript}} to your template."
            )

    # Special handling for regular multiple-choice with transcript placeholder
    if solver_type in ('multiple-choice', 'multiple-choice-baseline'):
        if 'transcript' in placeholders:
            return False, (
                f"Template contains {{transcript}} placeholder but you're using {solver_type} solver.\n"
                f"💡 Suggestion: Use --solver-type custom-multiple-choice to enable transcript positioning."
            )

    return True, None


def suggest_solver_type_from_template(template_path: str) -> str | None:
    """Analyze a template file and suggest the best solver type.

    Args:
        template_path: Path to template file

    Returns:
        Suggested solver type, or None if file cannot be read
    """
    try:
        with open(template_path, encoding='utf-8') as f:
            content = f.read()
        return detect_template_type(content)
    except (OSError, FileNotFoundError, UnicodeDecodeError):
        return None
