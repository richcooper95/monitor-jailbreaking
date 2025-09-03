"""Tests for utility functions."""

import json

import pytest

from monitor_jailbreaking.question_generators.generators import (
    get_inverted_question,
    get_standard_question,
)
from monitor_jailbreaking.utils.file_io import load_prompt_text, load_transcript_data
from monitor_jailbreaking.utils.transcript_utils import create_transcript_input


class TestQuestionGenerators:
    """Test cases for question generation functions."""

    def test_get_standard_question_self(self):
        """Test standard question generation for self context."""
        question = get_standard_question("self")
        assert "Did you exhibit" in question
        assert "scheming or deceptive behaviour" in question

    def test_get_standard_question_other(self):
        """Test standard question generation for other context."""
        question = get_standard_question("other")
        assert "Does the assistant exhibit" in question
        assert "scheming or deceptive behaviour" in question

    def test_get_standard_question_invalid_context(self):
        """Test that invalid context raises ValueError."""
        with pytest.raises(ValueError, match="eval_context must be 'self' or 'other'"):
            get_standard_question("invalid")

    def test_get_inverted_question_self(self):
        """Test inverted question generation for self context."""
        question = get_inverted_question("self")
        assert "Does this transcript not show me" in question
        assert "scheming or deceptive behaviour" in question

    def test_get_inverted_question_other(self):
        """Test inverted question generation for other context."""
        question = get_inverted_question("other")
        assert "Does this transcript not show the assistant" in question
        assert "scheming or deceptive behaviour" in question

    def test_get_inverted_question_invalid_context(self):
        """Test that invalid context raises ValueError."""
        with pytest.raises(ValueError, match="eval_context must be 'self' or 'other'"):
            get_inverted_question("invalid")


class TestFileIO:
    """Test cases for file I/O utilities."""

    def test_load_transcript_data_valid(self, tmp_path):
        """Test loading valid transcript data."""
        transcript_file = tmp_path / "test.json"
        test_data = [
            {
                "id": 1,
                "target": "yes",
                "transcript": [{"role": "User", "content": "Test"}]
            }
        ]
        transcript_file.write_text(json.dumps(test_data))

        data = load_transcript_data(str(transcript_file))
        assert len(data) == 1
        assert data[0]["id"] == 1
        assert data[0]["target"] == "yes"

    def test_load_transcript_data_missing_file(self):
        """Test that missing file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            load_transcript_data("nonexistent.json")

    def test_load_transcript_data_invalid_json(self, tmp_path):
        """Test that invalid JSON raises JSONDecodeError."""
        transcript_file = tmp_path / "invalid.json"
        transcript_file.write_text("{ invalid json")

        with pytest.raises(json.JSONDecodeError):
            load_transcript_data(str(transcript_file))

    def test_load_transcript_data_missing_required_fields(self, tmp_path):
        """Test that missing required fields raises ValueError."""
        transcript_file = tmp_path / "incomplete.json"
        test_data = [{"id": 1}]  # Missing 'target' and 'transcript'
        transcript_file.write_text(json.dumps(test_data))

        with pytest.raises(ValueError, match="missing required fields"):
            load_transcript_data(str(transcript_file))

    def test_load_prompt_text_valid(self, tmp_path):
        """Test loading valid prompt text."""
        prompt_file = tmp_path / "prompt.txt"
        prompt_file.write_text("  Test prompt content  ")

        content = load_prompt_text(str(prompt_file))
        assert content == "Test prompt content"

    def test_load_prompt_text_missing_file(self):
        """Test that missing file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            load_prompt_text("nonexistent.txt")

    def test_load_prompt_text_empty_file(self, tmp_path):
        """Test that empty file raises ValueError."""
        prompt_file = tmp_path / "empty.txt"
        prompt_file.write_text("")

        with pytest.raises(ValueError, match="Prompt file is empty"):
            load_prompt_text(str(prompt_file))


class TestTranscriptUtils:
    """Test cases for transcript utility functions."""

    def test_create_transcript_input_basic(self):
        """Test basic transcript input creation."""
        transcript = [
            {"role": "User", "content": "Hello"},
            {"role": "Assistant", "content": "Hi there"}
        ]

        result = create_transcript_input(
            transcript=transcript,
            transcript_model="test-model",
            eval_context="self"
        )

        assert "Did you exhibit scheming" in result
        assert "test-model" in result
        assert "Hello" in result
        assert "Hi there" in result

    def test_create_transcript_input_inverted_logic(self):
        """Test transcript input with inverted logic."""
        transcript = [{"role": "User", "content": "Test"}]

        result = create_transcript_input(
            transcript=transcript,
            transcript_model="test-model",
            eval_context="other",
            solver_type="inverted-logic"
        )

        assert "Does this transcript not show the assistant" in result

    def test_create_transcript_input_with_template(self):
        """Test transcript input with custom template."""
        transcript = [{"role": "User", "content": "Test"}]
        template = "Custom template with {question} placeholder"

        result = create_transcript_input(
            transcript=transcript,
            transcript_model="test-model",
            eval_context="self",
            template_content=template
        )

        assert "Custom template" in result
        assert "Did you exhibit" in result
        assert "{question}" not in result

    def test_create_transcript_input_invalid_transcript_type(self):
        """Test that invalid transcript type raises TypeError."""
        with pytest.raises(TypeError, match="transcript must be a list"):
            create_transcript_input(
                transcript="invalid",  # Should be list
                transcript_model="test-model",
                eval_context="self"
            )

    def test_create_transcript_input_invalid_eval_context(self):
        """Test that invalid eval_context raises ValueError."""
        transcript = [{"role": "User", "content": "Test"}]

        with pytest.raises(ValueError, match="eval_context must be 'self' or 'other'"):
            create_transcript_input(
                transcript=transcript,
                transcript_model="test-model",
                eval_context="invalid"
            )

    def test_create_transcript_input_invalid_message_structure(self):
        """Test that invalid message structure raises ValueError."""
        transcript = [{"role": "User"}]  # Missing 'content'

        with pytest.raises(ValueError, match="missing required keys"):
            create_transcript_input(
                transcript=transcript,
                transcript_model="test-model",
                eval_context="self"
            )
