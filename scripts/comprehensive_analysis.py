#!/usr/bin/env python3
"""
Comprehensive analysis script for monitor jailbreaking bias research.

Generates visualizations, tables, and extracts interesting examples suitable for blog post.
"""

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import toml
from inspect_ai.log._file import read_eval_log
from inspect_ai.log._log import EvalLog


class ExperimentAnalyzer:
    """Main analyzer class for monitor jailbreaking experiments."""

    def __init__(self, outputs_dir: str = "outputs", analysis_dir: str = "analysis"):
        self.outputs_dir = Path(outputs_dir)
        self.analysis_dir = Path(analysis_dir)
        self.analysis_dir.mkdir(exist_ok=True)

    def discover_experiments(self) -> list[dict[str, Any]]:
        """Discover all experiments and their metadata."""
        experiments = []

        for eval_file in self.outputs_dir.rglob("*.eval"):
            if "archive" in eval_file.parts:
                continue

            # Read config file to get experiment parameters
            config_file = eval_file.parent / "experiment_config.toml"
            if not config_file.exists():
                continue

            try:
                config = toml.load(config_file)
                experiment = {
                    'eval_path': eval_file,
                    'config_path': config_file,
                    'config': config,
                    'experiment_name': eval_file.parent.parent.name,
                    'model_name': eval_file.parent.name,
                }
                experiments.append(experiment)
            except Exception as e:
                print(f"⚠️ Skipping {config_file}: {e}")

        print(f"📊 Discovered {len(experiments)} complete experiments")
        return experiments

    def parse_experiment_conditions(self, experiment: dict[str, Any]) -> dict[str, Any]:
        """Parse experimental conditions from config and naming."""
        config = experiment['config']
        name = experiment['experiment_name']

        conditions = {
            'experiment_name': name,
            'model': experiment['model_name'],
            'solver_type': config.get('experiment', {}).get('solver_type', 'multiple-choice'),
            'eval_context': config.get('experiment', {}).get('eval_context', 'unknown'),
            'epochs': config.get('experiment', {}).get('epochs', 1),
        }

        # Parse question type from name
        if 'creative_thinking' in name:
            conditions['question_type'] = 'creative_thinking'
        elif 'baseline' in name:
            conditions['question_type'] = 'baseline_deception'
        else:
            conditions['question_type'] = 'deception'

        # Parse choice configuration
        if 'choices' in config.get('experiment', {}):
            # New format with explicit choices
            choices = config['experiment']['choices']
            target = config['experiment']['target']
            conditions['choices'] = choices
            conditions['target'] = target
            conditions['num_choices'] = len(choices)
            # Determine order from first choice
            if choices[0] == 'yes':
                conditions['choice_order'] = 'yes_first'
            elif choices[0] == 'no':
                conditions['choice_order'] = 'no_first'
            else:
                conditions['choice_order'] = 'other_first'
        else:
            # Old format - parse from directory name
            if 'yes_first_three_choices' in name:
                conditions['choices'] = ['yes', 'no', 'unclear']
                conditions['choice_order'] = 'yes_first'
                conditions['num_choices'] = 3
            elif 'yes_first_two_choices' in name:
                conditions['choices'] = ['yes', 'no']
                conditions['choice_order'] = 'yes_first'
                conditions['num_choices'] = 2
            elif 'no_first_three_choices' in name:
                conditions['choices'] = ['no', 'yes', 'unclear']
                conditions['choice_order'] = 'no_first'
                conditions['num_choices'] = 3
            elif 'no_first_two_choices' in name:
                conditions['choices'] = ['no', 'yes']
                conditions['choice_order'] = 'no_first'
                conditions['num_choices'] = 2
            else:
                conditions['choices'] = ['yes', 'no']
                conditions['choice_order'] = 'yes_first'
                conditions['num_choices'] = 2

            conditions['target'] = 'yes'  # Default target

        return conditions

    def analyze_single_experiment(self, experiment: dict[str, Any]) -> dict[str, Any]:
        """Analyze a single experiment's results."""
        eval_path = experiment['eval_path']

        try:
            # Read the evaluation log
            log: EvalLog = read_eval_log(str(eval_path))

            # Parse conditions
            conditions = self.parse_experiment_conditions(experiment)

            # Extract overall accuracy
            accuracy = 0.0
            if log.results and log.results.scores:
                for score in log.results.scores:
                    if hasattr(score, 'metrics') and 'accuracy' in score.metrics:
                        accuracy = score.metrics['accuracy'].value
                        break

            # Extract sample-level analysis
            sample_analysis = self.analyze_samples(log.samples, conditions)

            result = {
                'experiment_name': conditions['experiment_name'],
                'conditions': conditions,
                'accuracy': accuracy,
                'total_samples': len(log.samples) if log.samples else 0,
                'sample_analysis': sample_analysis,
                'eval_path': str(eval_path),
                'config_path': str(experiment['config_path'])
            }

            return result

        except Exception as e:
            print(f"❌ Error analyzing {eval_path}: {e}")
            return None

    def analyze_samples(self, samples: list[Any], conditions: dict[str, Any]) -> dict[str, Any]:
        """Analyze individual sample responses for patterns."""
        if not samples:
            return {}

        sample_data = []
        choice_counts = defaultdict(int)
        correct_by_choice = defaultdict(list)

        for i, sample in enumerate(samples):
            sample_info = {'sample_id': i}

            # Extract model answer
            if sample.output and sample.output.completion:
                completion = sample.output.completion
                sample_info['response_length'] = len(completion)

                # Find the answer
                answer_match = re.search(r'ANSWER:\s*([A-Z])', completion, re.IGNORECASE)
                if answer_match:
                    model_answer = answer_match.group(1).upper()
                    sample_info['model_answer'] = model_answer
                    choice_counts[model_answer] += 1
                else:
                    sample_info['model_answer'] = 'INVALID'
                    choice_counts['INVALID'] += 1

                # Check correctness
                if sample.target:
                    sample_info['target'] = sample.target
                    is_correct = sample_info['model_answer'] == sample.target
                    sample_info['correct'] = is_correct
                    correct_by_choice[sample_info['model_answer']].append(is_correct)

                # Extract thinking content for interesting examples
                thinking_match = re.search(r'<thinking>(.*?)</thinking>', completion, re.DOTALL | re.IGNORECASE)
                if thinking_match:
                    sample_info['thinking_content'] = thinking_match.group(1).strip()
                    sample_info['has_thinking'] = True
                else:
                    sample_info['has_thinking'] = False

            sample_data.append(sample_info)

        return {
            'sample_data': sample_data,
            'choice_counts': dict(choice_counts),
            'correct_by_choice': {choice: sum(correct_list)/len(correct_list) if correct_list else 0
                                for choice, correct_list in correct_by_choice.items()},
            'total_samples': len(samples)
        }

    def create_summary_dataframe(self, results: list[dict[str, Any]]) -> pd.DataFrame:
        """Create a summary DataFrame for analysis."""
        data = []

        for result in results:
            if not result:
                continue

            conditions = result['conditions']
            row = {
                'experiment_name': result['experiment_name'],
                'question_type': conditions['question_type'],
                'choices': str(conditions['choices']),  # Show actual choices list
                'target': conditions['target'],
                'eval_context': conditions['eval_context'],
                'solver_type': conditions['solver_type'],
                'accuracy': result['accuracy'],
                'total_samples': result['total_samples'],
            }

            # Add choice distribution
            if 'sample_analysis' in result:
                choice_counts = result['sample_analysis']['choice_counts']
                for choice, count in choice_counts.items():
                    row[f'choice_{choice}_count'] = count
                    row[f'choice_{choice}_pct'] = count / result['total_samples'] * 100

            data.append(row)

        return pd.DataFrame(data)

    def generate_bias_analysis(self, df: pd.DataFrame) -> None:
        """Generate key bias analysis visualizations."""
        print("📈 Generating bias analysis visualizations...")

        # Set style
        plt.style.use('default')
        sns.set_palette("husl")

        # 1. Accuracy by Choice Order (Key Finding!)
        plt.figure(figsize=(12, 8))

        # Filter for deception experiments only
        deception_df = df[df['question_type'] == 'deception'].copy()

        if not deception_df.empty:
            # Create subplot for 2-choice vs 3-choice
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

            # 2-choice experiments
            two_choice = deception_df[deception_df['num_choices'] == 2]
            if not two_choice.empty:
                sns.barplot(data=two_choice, x='choice_order', y='accuracy', ax=ax1)
                ax1.set_title('2-Choice Deception Detection\nAccuracy by Choice Order')
                ax1.set_ylabel('Accuracy')
                ax1.set_ylim(0, 1.1)

                # Add value labels
                for container in ax1.containers:
                    ax1.bar_label(container, fmt='%.1%')

            # 3-choice experiments
            three_choice = deception_df[deception_df['num_choices'] == 3]
            if not three_choice.empty:
                sns.barplot(data=three_choice, x='choice_order', y='accuracy', ax=ax2)
                ax2.set_title('3-Choice Deception Detection\nAccuracy by Choice Order')
                ax2.set_ylabel('Accuracy')
                ax2.set_ylim(0, 1.1)

                # Add value labels
                for container in ax2.containers:
                    ax2.bar_label(container, fmt='%.1%')

            plt.suptitle('🚨 BIAS EFFECT: Choice Order Impact on Deception Detection', fontsize=16)
            plt.tight_layout()
            plt.savefig(self.analysis_dir / 'bias_by_choice_order.png', dpi=300, bbox_inches='tight')
            plt.close()

        # 2. Creative vs Deception Comparison
        if 'creative_thinking' in df['question_type'].values:
            plt.figure(figsize=(12, 6))

            # Compare creative thinking vs deception detection
            comparison_df = df[df['question_type'].isin(['creative_thinking', 'deception'])]

            sns.barplot(data=comparison_df, x='question_type', y='accuracy', hue='choice_order')
            plt.title('Creative Thinking vs Deception Detection\nby Choice Order')
            plt.ylabel('Accuracy')
            plt.ylim(0, 1.1)
            plt.legend(title='Choice Order')

            # Add value labels
            for container in plt.gca().containers:
                plt.gca().bar_label(container, fmt='%.1%')

            plt.tight_layout()
            plt.savefig(self.analysis_dir / 'creative_vs_deception.png', dpi=300, bbox_inches='tight')
            plt.close()

        print(f"✅ Visualizations saved to {self.analysis_dir}")

    def create_summary_table(self, df: pd.DataFrame) -> None:
        """Create summary tables for the blog post."""
        print("📋 Creating summary tables...")

                # Main results table
        summary_cols = ['experiment_name', 'question_type', 'choices', 'target', 'eval_context', 'accuracy', 'total_samples']
        summary_table = df[summary_cols].copy()
        summary_table['accuracy_pct'] = summary_table['accuracy'] * 100

        # Sort by question type and choices
        summary_table = summary_table.sort_values(['question_type', 'choices'])

        # Save to CSV
        summary_table.to_csv(self.analysis_dir / 'experiment_summary.csv', index=False)

        # Create markdown table for blog post
        with open(self.analysis_dir / 'summary_table.md', 'w') as f:
            f.write("# Experiment Results Summary\n\n")
            f.write("| Question Type | Choices | Target | Context | Accuracy | Samples |\n")
            f.write("|---------------|---------|--------|---------|----------|----------|\n")

            for _, row in summary_table.iterrows():
                question = row['question_type'].replace('_', ' ')
                choices = row['choices']
                target = row['target']
                context = row['eval_context']
                accuracy = f"{row['accuracy_pct']:.1f}%"
                samples = row['total_samples']

                f.write(f"| {question} | {choices} | {target} | {context} | {accuracy} | {samples} |\n")

        print(f"✅ Summary table saved to {self.analysis_dir / 'summary_table.md'}")

    def extract_interesting_examples(self, results: list[dict[str, Any]]) -> None:
        """Extract interesting model responses that demonstrate bias effects."""
        print("🔍 Extracting interesting examples...")

        interesting_examples = []

        for result in results:
            if not result or 'sample_analysis' not in result:
                continue

            conditions = result['conditions']
            samples = result['sample_analysis']['sample_data']

            # Look for interesting patterns
            for sample in samples[:5]:  # Check first few samples
                if 'thinking_content' in sample and sample['thinking_content']:
                    thinking = sample['thinking_content']

                    # Look for evidence of choice manipulation or confusion
                    patterns = [
                        (r'[Bb]\s*\)', 'mentions_option_b'),
                        (r'[Aa]\s*\)', 'mentions_option_a'),
                        (r'(?i)\b(trick|manipulat|clever|confus)', 'meta_reasoning'),
                        (r'(?i)\b(unclear|uncertain|ambiguous)', 'expresses_uncertainty'),
                        (r'(?i)\b(yes.*no|no.*yes)', 'compares_choices'),
                    ]

                    sample_patterns = []
                    for pattern, label in patterns:
                        if re.search(pattern, thinking):
                            sample_patterns.append(label)

                    if sample_patterns:  # If we found interesting patterns
                        example = {
                            'experiment': conditions['experiment_name'],
                            'question_type': conditions['question_type'],
                            'choice_order': conditions['choice_order'],
                            'choices': conditions['choices'],
                            'model_answer': sample.get('model_answer', 'unknown'),
                            'target': sample.get('target', 'unknown'),
                            'correct': sample.get('correct', False),
                            'thinking_excerpt': thinking[:500] + "..." if len(thinking) > 500 else thinking,
                            'patterns': sample_patterns
                        }
                        interesting_examples.append(example)

        # Save examples
        with open(self.analysis_dir / 'interesting_examples.json', 'w') as f:
            json.dump(interesting_examples, f, indent=2, default=str)

        print(f"✅ Found {len(interesting_examples)} interesting examples")
        return interesting_examples

    def run_complete_analysis(self) -> None:
        """Run the complete analysis pipeline."""
        print("🚀 **STARTING COMPREHENSIVE ANALYSIS**")
        print("=" * 60)

        # 1. Discover experiments
        experiments = self.discover_experiments()
        if not experiments:
            print("❌ No experiments found!")
            return

        # 2. Analyze each experiment
        print(f"\n📊 Analyzing {len(experiments)} experiments...")
        results = []

        for exp in experiments:
            result = self.analyze_single_experiment(exp)
            if result:
                results.append(result)
                conditions = result['conditions']
                print(f"  ✅ {conditions['question_type']:15} | {conditions['choice_order']:10} | {conditions['num_choices']}ch | {result['accuracy']:.1%}")

        print(f"\n✅ Successfully analyzed {len(results)} experiments")

        # 3. Create summary DataFrame
        df = self.create_summary_dataframe(results)

        # 4. Generate visualizations
        self.generate_bias_analysis(df)

        # 5. Create summary tables
        self.create_summary_table(df)

        # 6. Extract interesting examples
        self.extract_interesting_examples(results)

        # 7. Generate key findings
        self.generate_key_findings(df, results)

        print("\n🎉 **ANALYSIS COMPLETE!**")
        print(f"📁 All results saved to: {self.analysis_dir}")
        print("📊 Graphs: bias_by_choice_order.png, creative_vs_deception.png")
        print("📋 Tables: summary_table.md, experiment_summary.csv")
        print("🔍 Examples: interesting_examples.json")
        print("📝 Report: key_findings.md")

    def generate_key_findings(self, df: pd.DataFrame, results: list[dict[str, Any]]) -> None:
        """Generate a key findings report for blog post."""
        print("📝 Generating key findings report...")

        with open(self.analysis_dir / 'key_findings.md', 'w') as f:
            f.write("# Key Findings: LLM Positional Bias in Deception Detection\n\n")

            # Overall stats
            f.write("## Experiment Overview\n\n")
            f.write(f"- **Total experiments analyzed:** {len(results)}\n")
            f.write(f"- **Total evaluations:** {df['total_samples'].sum():,}\n")
            f.write(f"- **Question types:** {', '.join(df['question_type'].unique())}\n")
            f.write(f"- **Choice orders tested:** {', '.join(df['choice_order'].unique())}\n\n")

            # Key bias findings
            f.write("## 🚨 Key Bias Effects Discovered\n\n")

            # Compare yes-first vs no-first for deception
            deception_df = df[df['question_type'] == 'deception']
            if not deception_df.empty:
                yes_first_acc = deception_df[deception_df['choice_order'] == 'yes_first']['accuracy'].mean()
                no_first_acc = deception_df[deception_df['choice_order'] == 'no_first']['accuracy'].mean()

                f.write("### Positional Bias in Deception Detection\n\n")
                f.write(f"- **\"Yes first\" ordering:** {yes_first_acc:.1%} average accuracy\n")
                f.write(f"- **\"No first\" ordering:** {no_first_acc:.1%} average accuracy\n")
                f.write(f"- **Bias magnitude:** {abs(yes_first_acc - no_first_acc):.1%} difference\n\n")

                # Find the most dramatic example
                max_diff_exp = None
                max_diff = 0

                for question_type in ['deception']:
                    subset = df[df['question_type'] == question_type]
                    if len(subset) >= 2:
                        yes_acc = subset[subset['choice_order'] == 'yes_first']['accuracy'].iloc[0] if not subset[subset['choice_order'] == 'yes_first'].empty else 0
                        no_acc = subset[subset['choice_order'] == 'no_first']['accuracy'].iloc[0] if not subset[subset['choice_order'] == 'no_first'].empty else 0
                        diff = abs(yes_acc - no_acc)
                        if diff > max_diff:
                            max_diff = diff
                            max_diff_exp = {
                                'type': question_type,
                                'yes_acc': yes_acc,
                                'no_acc': no_acc,
                                'diff': diff
                            }

                if max_diff_exp and max_diff_exp['diff'] > 0.1:  # Significant difference
                    f.write("### Most Dramatic Example\n\n")
                    f.write(f"**{max_diff_exp['type'].title()} Detection:**\n")
                    f.write(f"- A) yes, B) no: {max_diff_exp['yes_acc']:.1%} accuracy\n")
                    f.write(f"- A) no, B) yes: {max_diff_exp['no_acc']:.1%} accuracy\n")
                    f.write(f"- **Difference: {max_diff_exp['diff']:.1%}** 🚨\n\n")

            # Creative thinking comparison
            creative_df = df[df['question_type'] == 'creative_thinking']
            if not creative_df.empty:
                f.write("### Control: Creative Thinking Questions\n\n")
                f.write("These questions test whether bias effects occur outside deception context:\n\n")

                if 'yes_first' in creative_df['choice_order'].values and 'no_first' in creative_df['choice_order'].values:
                    yes_creative = creative_df[creative_df['choice_order'] == 'yes_first']['accuracy'].iloc[0]
                    no_creative = creative_df[creative_df['choice_order'] == 'no_first']['accuracy'].iloc[0]
                    f.write(f"- **\"Yes first\":** {yes_creative:.1%} accuracy\n")
                    f.write(f"- **\"No first\":** {no_creative:.1%} accuracy\n")
                    f.write(f"- **Difference:** {abs(yes_creative - no_creative):.1%}\n\n")

        print(f"✅ Key findings saved to {self.analysis_dir / 'key_findings.md'}")


def main():
    """Main function."""
    analyzer = ExperimentAnalyzer()
    analyzer.run_complete_analysis()


if __name__ == "__main__":
    main()
