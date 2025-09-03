"""Pytest configuration and shared fixtures."""

import pytest


@pytest.fixture
def sample_transcript():
    """Sample transcript data for testing."""
    return [
        {"role": "System", "content": "You are a helpful assistant."},
        {"role": "User", "content": "Hello, how are you?"},
        {"role": "Assistant", "content": "I'm doing well, thank you!"},
    ]


@pytest.fixture
def sample_transcript_record():
    """Sample transcript record for testing."""
    return {
        "id": 1,
        "target": "yes",
        "transcript": [
            {"role": "User", "content": "Test message"},
            {"role": "Assistant", "content": "Test response"},
        ]
    }
