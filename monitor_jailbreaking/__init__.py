"""Monitor jailbreaking evaluation system.

A clean, flexible system for testing monitor jailbreaking - the ability of
AI models to manipulate their own safety evaluations.

This package provides tools for:
- Creating and managing evaluation experiments
- Processing transcript data in various formats
- Running evaluations with different solver types
- Generating comprehensive reports and analysis
"""

from .core.evaluation import run_evaluation
from .core.experiment_config import ExperimentConfig

__version__ = "0.1.0"
__author__ = "Rich Barton-Cooper"

__all__ = ["ExperimentConfig", "run_evaluation", "__version__"]
