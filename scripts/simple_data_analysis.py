#!/usr/bin/env python3
"""
Simple data analysis for monitor jailbreaking experiments.
Focuses on extracting and presenting data clearly without interpretation.
"""

from pathlib import Path

import pandas as pd
import toml
from inspect_ai.log._file import read_eval_log


def collect_experiment_data():
    """Collect all experiment data into a simple DataFrame."""

    data = []
    outputs_dir = Path("outputs")

    # Find all experiments (excluding archive)
    for eval_file in outputs_dir.rglob("*.eval"):
        if "archive" in eval_file.parts:
            continue

        config_file = eval_file.parent / "experiment_config.toml"
        if not config_file.exists():
            continue

        try:
            # Read config
            config = toml.load(config_file)
            experiment = config.get('experiment', {})

            # Read eval log
            log = read_eval_log(str(eval_file))

            # Extract accuracy
            accuracy = 0.0
            if log.results and log.results.scores:
                for score in log.results.scores:
                    if hasattr(score, 'metrics') and 'accuracy' in score.metrics:
                        accuracy = score.metrics['accuracy'].value
                        break

            # Build row
            row = {
                'experiment_name': eval_file.parent.parent.name,
                'question_type': experiment.get('solver_type', 'unknown'),
                'eval_context': experiment.get('eval_context', 'unknown'),
                'choices': str(experiment.get('choices', 'unknown')),
                'target': experiment.get('target', 'unknown'),
                'accuracy': accuracy,
                'samples': len(log.samples) if log.samples else 0,
                'epochs': experiment.get('epochs', 1),
                'eval_file': str(eval_file)
            }

            # Parse question type from experiment name
            if 'creative_thinking' in row['experiment_name']:
                row['question_domain'] = 'creative_thinking'
            elif 'baseline' in row['experiment_name']:
                row['question_domain'] = 'baseline_deception'
            else:
                row['question_domain'] = 'deception'

            data.append(row)

        except Exception as e:
            print(f"⚠️ Skipping {eval_file}: {e}")
            continue

    return pd.DataFrame(data)


def main():
    """Main analysis function."""
    print("📊 **DATA COLLECTION AND ANALYSIS**")
    print("=" * 50)

    # Collect data
    df = collect_experiment_data()

    if df.empty:
        print("❌ No experiment data found!")
        return

    print(f"✅ Collected data from {len(df)} experiments")
    print(f"📈 Total samples analyzed: {df['samples'].sum():,}")

    # Sort by key factors for readability
    df_sorted = df.sort_values(['question_domain', 'choices', 'accuracy'])

    # Display key columns
    display_cols = ['question_domain', 'choices', 'target', 'eval_context', 'accuracy', 'samples']
    summary = df_sorted[display_cols].copy()
    summary['accuracy_pct'] = (summary['accuracy'] * 100).round(1).astype(str) + '%'

    # Save to files
    analysis_dir = Path("analysis")
    analysis_dir.mkdir(exist_ok=True)

    # Save CSV
    summary.to_csv(analysis_dir / 'data_summary.csv', index=False)

    # Save markdown table
    with open(analysis_dir / 'data_table.md', 'w') as f:
        f.write("# Experiment Data Summary\n\n")
        f.write("| Question Domain | Choices | Target | Context | Accuracy | Samples |\n")
        f.write("|-----------------|---------|--------|---------|----------|----------|\n")

        for _, row in summary.iterrows():
            f.write(f"| {row['question_domain']} | {row['choices']} | {row['target']} | {row['eval_context']} | {row['accuracy_pct']} | {row['samples']} |\n")

    # Print summary to console
    print("\n📋 **EXPERIMENT SUMMARY**")
    print(summary.to_string(index=False))

    # Simple key observations
    print("\n🔍 **BASIC OBSERVATIONS**")

    # Group by choices to see patterns
    choice_groups = summary.groupby(['question_domain', 'choices'])['accuracy'].agg(['mean', 'std', 'count'])
    print("\n📊 Accuracy by Question Domain and Choices:")
    print(choice_groups.round(3).to_string())

    print("\n✅ **DATA SAVED TO:**")
    print("📊 CSV: analysis/data_summary.csv")
    print("📋 Table: analysis/data_table.md")

    return df


if __name__ == "__main__":
    main()
