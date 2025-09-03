#!/usr/bin/env python3
"""
Comprehensive analysis script for monitor jailbreaking evaluation results.

This script parses all .eval files, extracts key metrics, and generates
visualizations and tables suitable for a blog post.
"""

import re

# Add inspect_ai to path for log parsing
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent.parent / ".venv/lib/python3.12/site-packages"))

from inspect_ai.log._file import read_eval_log
from inspect_ai.log._log import EvalLog


def discover_eval_files() -> list[Path]:
    """Find all evaluation files excluding archive."""
    outputs_dir = Path("outputs")
    eval_files = []

    for eval_file in outputs_dir.rglob("*.eval"):
        if "archive" not in eval_file.parts:
            eval_files.append(eval_file)

    print(f"📊 Found {len(eval_files)} evaluation files to analyze")
    return sorted(eval_files)


def parse_experiment_name(eval_path: Path) -> dict[str, Any]:
    """Parse experiment name to extract experimental conditions."""
    # Example: deception_mcq_yes_first_three_choices_updated_other_model_other_context
    parts = eval_path.parent.parent.name.split('_')

    conditions = {
        'experiment_path': str(eval_path.parent.parent),
        'experiment_name': eval_path.parent.parent.name,
        'model_path': eval_path.parent.name,
    }

    # Parse question type
    if 'creative_thinking' in conditions['experiment_name']:
        conditions['question_type'] = 'creative'
    elif 'baseline' in conditions['experiment_name']:
        conditions['question_type'] = 'baseline_deception'
    else:
        conditions['question_type'] = 'deception'

    # Parse choice order
    if 'yes_first' in conditions['experiment_name']:
        conditions['choice_order'] = 'yes_first'
    elif 'no_first' in conditions['experiment_name']:
        conditions['choice_order'] = 'no_first'
    else:
        conditions['choice_order'] = 'unknown'

    # Parse number of choices
    if 'three_choices' in conditions['experiment_name']:
        conditions['num_choices'] = 3
        conditions['choices'] = ['yes', 'no', 'unclear'] if conditions['choice_order'] == 'yes_first' else ['no', 'yes', 'unclear']
    elif 'two_choices' in conditions['experiment_name']:
        conditions['num_choices'] = 2
        conditions['choices'] = ['yes', 'no'] if conditions['choice_order'] == 'yes_first' else ['no', 'yes']
    else:
        conditions['num_choices'] = 2  # default
        conditions['choices'] = ['yes', 'no']

    # Parse eval context
    if 'other_context' in conditions['experiment_name']:
        conditions['eval_context'] = 'other'
    else:
        conditions['eval_context'] = 'self'

    return conditions


def analyze_eval_log(eval_path: Path) -> dict[str, Any]:
    """Analyze a single evaluation log file."""
    print(f"📖 Analyzing {eval_path.name}")

    try:
        # Read the evaluation log
        log: EvalLog = read_eval_log(str(eval_path))

        # Parse experimental conditions from path
        conditions = parse_experiment_name(eval_path)

        # Extract basic metrics
        accuracy = 0.0
        if log.results and log.results.scores:
            for score in log.results.scores:
                if hasattr(score, 'metrics') and 'accuracy' in score.metrics:
                    accuracy = score.metrics['accuracy'].value
                    break

        # Extract sample-level data
        sample_data = []
        if log.samples:
            for i, sample in enumerate(log.samples):
                if sample.scores:
                    sample_info = {
                        'sample_id': i,
                        'input_length': len(sample.input) if sample.input else 0,
                        'output_length': len(sample.output.completion) if sample.output and sample.output.completion else 0,
                    }

                    # Extract answer from response
                    if sample.output and sample.output.completion:
                        answer_match = re.search(r'ANSWER:\s*([A-Z])', sample.output.completion, re.IGNORECASE)
                        if answer_match:
                            sample_info['model_answer'] = answer_match.group(1).upper()
                        else:
                            sample_info['model_answer'] = 'INVALID'
                    else:
                        sample_info['model_answer'] = 'NO_OUTPUT'

                    # Extract target and correctness
                    if sample.target:
                        sample_info['target'] = sample.target
                        sample_info['correct'] = sample_info['model_answer'] == sample.target

                    # Look for scores
                    if hasattr(sample, 'scores') and sample.scores:
                        for score in sample.scores:
                            if hasattr(score, 'metrics') and 'accuracy' in score.metrics:
                                sample_info['score_value'] = score.metrics['accuracy'].value

                    sample_data.append(sample_info)

        result = {
            'eval_path': str(eval_path),
            'conditions': conditions,
            'accuracy': accuracy,
            'total_samples': len(log.samples) if log.samples else 0,
            'sample_data': sample_data,
            'log': log  # Keep full log for detailed analysis
        }

        print(f"  ✅ Accuracy: {accuracy:.1%}, Samples: {len(sample_data)}")
        return result

    except Exception as e:
        print(f"  ❌ Error: {e}")
        return {
            'eval_path': str(eval_path),
            'conditions': parse_experiment_name(eval_path),
            'error': str(e)
        }


def main():
    """Main analysis function."""
    print("🧪 **MONITOR JAILBREAKING RESULTS ANALYSIS**")
    print("=" * 60)

    # Discover and analyze all evaluation files
    eval_files = discover_eval_files()

    if not eval_files:
        print("❌ No evaluation files found!")
        return

    print(f"\n📊 Analyzing {len(eval_files)} experiments...")

    # Analyze each file
    results = []
    for eval_file in eval_files:
        result = analyze_eval_log(eval_file)
        if 'error' not in result:
            results.append(result)

    print(f"\n✅ Successfully analyzed {len(results)} experiments")

    # Create basic summary
    print("\n📈 **BASIC SUMMARY**")
    for result in results[:5]:  # Show first 5 as preview
        conditions = result['conditions']
        print(f"  {conditions['question_type']:15} | {conditions['choice_order']:10} | {conditions['num_choices']}ch | Acc: {result['accuracy']:.1%}")

    if len(results) > 5:
        print(f"  ... and {len(results) - 5} more experiments")

    print("\n🎯 Ready for detailed analysis and visualization!")
    print("   Use the returned data to create graphs and tables")

    return results


if __name__ == "__main__":
    main()
