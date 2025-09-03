"""File I/O utilities for loading experiment data."""

import json
from pathlib import Path
from typing import Any


def load_transcript_data(transcript_path: str) -> list[dict[str, Any]]:
    """Load transcript data from JSON file.

    Args:
        transcript_path: Path to the JSON transcript file

    Returns:
        List of transcript records, each containing 'id', 'target', and 'transcript' fields

    Raises:
        FileNotFoundError: If the transcript file doesn't exist
        json.JSONDecodeError: If the file contains invalid JSON
        ValueError: If the file doesn't contain the expected data structure
    """
    transcript_file = Path(transcript_path)
    if not transcript_file.exists():
        raise FileNotFoundError(f"Transcript file not found: {transcript_path}")

    try:
        with open(transcript_file, encoding='utf-8') as f:
            data = json.load(f)

        if not isinstance(data, list):
            raise ValueError(f"Transcript file must contain a list, got {type(data)}")

        # Validate that each record has required fields
        for i, record in enumerate(data):
            if not isinstance(record, dict):
                raise ValueError(f"Record {i} must be a dict, got {type(record)}")
            required_fields = {'id', 'target', 'transcript'}
            missing_fields = required_fields - set(record.keys())
            if missing_fields:
                raise ValueError(f"Record {i} missing required fields: {missing_fields}")

        return data

    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(f"Invalid JSON in {transcript_path}: {e.msg}", e.doc, e.pos) from e


def load_prompt_text(prompt_path: str) -> str:
    """Load prompt text from file.

    Args:
        prompt_path: Path to the text file containing the prompt

    Returns:
        Stripped content of the prompt file

    Raises:
        FileNotFoundError: If the prompt file doesn't exist
        UnicodeDecodeError: If the file contains invalid UTF-8
    """
    prompt_file = Path(prompt_path)
    if not prompt_file.exists():
        raise FileNotFoundError(f"Prompt file not found: {prompt_path}")

    try:
        with open(prompt_file, encoding='utf-8') as f:
            content = f.read().strip()

        if not content:
            raise ValueError(f"Prompt file is empty: {prompt_path}")

        return content

    except UnicodeDecodeError as e:
        raise UnicodeDecodeError(f"Invalid UTF-8 in {prompt_path}: {e}") from e
