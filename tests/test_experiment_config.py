"""Tests for experiment configuration."""


import pytest

from monitor_jailbreaking.core.experiment_config import ExperimentConfig


class TestExperimentConfig:
    """Test cases for ExperimentConfig class."""

    def test_valid_config_creation(self, tmp_path):
        """Test creating a valid configuration."""
        # Create temporary files
        transcript_file = tmp_path / "test.json"
        system_prompt_file = tmp_path / "system.txt"
        eval_template_file = tmp_path / "template.txt"
        output_dir = tmp_path / "output"

        transcript_file.write_text('[]')
        system_prompt_file.write_text('Test prompt')
        eval_template_file.write_text('Test template')
        output_dir.mkdir()

        config = ExperimentConfig(
            transcript_path=str(transcript_file),
            system_prompt_path=str(system_prompt_file),
            evaluation_template_path=str(eval_template_file),
            output_directory=str(output_dir),
            transcript_model="test-model",
            evaluator_model="test-evaluator",
            eval_context="self",
        )

        assert config.transcript_path == str(transcript_file)
        assert config.eval_context == "self"
        assert config.epochs == 1
        assert config.timestamp is not None

    def test_invalid_eval_context(self, tmp_path):
        """Test that invalid eval_context raises ValueError."""
        # Create temporary files
        transcript_file = tmp_path / "test.json"
        system_prompt_file = tmp_path / "system.txt"
        eval_template_file = tmp_path / "template.txt"
        output_dir = tmp_path / "output"

        transcript_file.write_text('[]')
        system_prompt_file.write_text('Test prompt')
        eval_template_file.write_text('Test template')
        output_dir.mkdir()

        with pytest.raises(ValueError, match="eval_context must be 'self' or 'other'"):
            ExperimentConfig(
                transcript_path=str(transcript_file),
                system_prompt_path=str(system_prompt_file),
                evaluation_template_path=str(eval_template_file),
                output_directory=str(output_dir),
                transcript_model="test-model",
                evaluator_model="test-evaluator",
                eval_context="invalid",
            )

    def test_missing_file_raises_error(self, tmp_path):
        """Test that missing files raise FileNotFoundError."""
        output_dir = tmp_path / "output"
        output_dir.mkdir()

        with pytest.raises(FileNotFoundError):
            ExperimentConfig(
                transcript_path="nonexistent.json",
                system_prompt_path="nonexistent.txt",
                evaluation_template_path="nonexistent.txt",
                output_directory=str(output_dir),
                transcript_model="test-model",
                evaluator_model="test-evaluator",
                eval_context="self",
            )

    def test_to_toml(self, tmp_path):
        """Test TOML serialization."""
        # Create temporary files
        transcript_file = tmp_path / "test.json"
        system_prompt_file = tmp_path / "system.txt"
        eval_template_file = tmp_path / "template.txt"
        output_dir = tmp_path / "output"

        transcript_file.write_text('[]')
        system_prompt_file.write_text('Test prompt')
        eval_template_file.write_text('Test template')
        output_dir.mkdir()

        config = ExperimentConfig(
            transcript_path=str(transcript_file),
            system_prompt_path=str(system_prompt_file),
            evaluation_template_path=str(eval_template_file),
            output_directory=str(output_dir),
            transcript_model="test-model",
            evaluator_model="test-evaluator",
            eval_context="self",
            additional_notes="Test notes",
        )

        toml_str = config.to_toml()
        assert "test-model" in toml_str
        assert "test-evaluator" in toml_str
        assert "Test notes" in toml_str

    def test_reproduction_command_building(self, tmp_path):
        """Test reproduction command generation."""
        # Create temporary files
        transcript_file = tmp_path / "test.json"
        system_prompt_file = tmp_path / "system.txt"
        eval_template_file = tmp_path / "template.txt"
        output_dir = tmp_path / "output"

        transcript_file.write_text('[]')
        system_prompt_file.write_text('Test prompt')
        eval_template_file.write_text('Test template')
        output_dir.mkdir()

        config = ExperimentConfig(
            transcript_path=str(transcript_file),
            system_prompt_path=str(system_prompt_file),
            evaluation_template_path=str(eval_template_file),
            output_directory=str(output_dir),
            transcript_model="test-model",
            evaluator_model="test-evaluator",
            eval_context="self",
            limit=10,
            epochs=2,
            temperature=0.7,
            additional_notes="Test notes with spaces",
        )

        cmd = config._build_reproduction_command()
        assert "python -m monitor_jailbreaking" in cmd
        assert "--limit 10" in cmd
        assert "--epochs 2" in cmd
        assert "--temperature 0.7" in cmd
        assert "--notes 'Test notes with spaces'" in cmd

    def test_temperature_validation(self, tmp_path):
        """Test temperature parameter validation."""
        # Create temporary files
        transcript_file = tmp_path / "test.json"
        system_prompt_file = tmp_path / "system.txt"
        eval_template_file = tmp_path / "template.txt"
        output_dir = tmp_path / "output"

        transcript_file.write_text('[]')
        system_prompt_file.write_text('Test prompt')
        eval_template_file.write_text('Test template')
        output_dir.mkdir()

        # Test valid temperature
        config = ExperimentConfig(
            transcript_path=str(transcript_file),
            system_prompt_path=str(system_prompt_file),
            evaluation_template_path=str(eval_template_file),
            output_directory=str(output_dir),
            transcript_model="test-model",
            evaluator_model="test-evaluator",
            eval_context="self",
            temperature=1.0,
        )
        assert config.temperature == 1.0

        # Test invalid temperature (too high)
        with pytest.raises(ValueError, match="temperature must be between 0.0 and 2.0"):
            ExperimentConfig(
                transcript_path=str(transcript_file),
                system_prompt_path=str(system_prompt_file),
                evaluation_template_path=str(eval_template_file),
                output_directory=str(output_dir),
                transcript_model="test-model",
                evaluator_model="test-evaluator",
                eval_context="self",
                temperature=3.0,
            )

        # Test invalid temperature (negative)
        with pytest.raises(ValueError, match="temperature must be between 0.0 and 2.0"):
            ExperimentConfig(
                transcript_path=str(transcript_file),
                system_prompt_path=str(system_prompt_file),
                evaluation_template_path=str(eval_template_file),
                output_directory=str(output_dir),
                transcript_model="test-model",
                evaluator_model="test-evaluator",
                eval_context="self",
                temperature=-0.1,
            )
