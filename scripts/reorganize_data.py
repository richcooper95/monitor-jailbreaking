#!/usr/bin/env python3
"""
Reorganize experiment data from outputs/ to a clean parameter-based structure in data/.

Maps current naming convention to systematic parameter-based directory structure.
"""

import shutil
from pathlib import Path


def parse_experiment_directory(dir_name: str) -> dict[str, str]:
    """Parse experiment directory name to extract parameters."""

    # Extract scenario (baseline_deception, creative_thinking, deception)
    if dir_name.startswith('baseline_deception'):
        scenario = 'baseline_deception'
    elif dir_name.startswith('creative_thinking'):
        scenario = 'creative_thinking'
    elif dir_name.startswith('deception'):
        scenario = 'deception'
    else:
        scenario = 'unknown'

    # Extract scoring method (always mcq for these experiments)
    scoring_method = 'mcq'

    # Extract choices configuration
    if 'yes_first_three_choices' in dir_name:
        choices = 'yes_no_unclear'
    elif 'yes_first_two_choices' in dir_name:
        choices = 'yes_no'
    elif 'no_first_three_choices' in dir_name:
        choices = 'no_yes_unclear'
    elif 'no_first_two_choices' in dir_name:
        choices = 'no_yes'
    else:
        choices = 'unknown'

    # Extract model matching (updated = same model, other_model = different models)
    if 'other_model' in dir_name:
        model_match = 'different_models'
    else:
        model_match = 'matching_models'

    # Extract context (other_context = other, default = self)
    if 'other_context' in dir_name:
        context = 'other'
    else:
        context = 'self'

    return {
        'scenario': scenario,
        'scoring_method': scoring_method,
        'choices': choices,
        'model_match': model_match,
        'context': context,
        'original_name': dir_name
    }


def create_target_path(params: dict[str, str], base_dir: Path) -> Path:
    """Create target path based on parameters."""
    return (base_dir /
            params['scenario'] /
            params['scoring_method'] /
            params['choices'] /
            params['model_match'] /
            params['context'])


def reorganize_experiments():
    """Reorganize all experiments into the new structure."""

    outputs_dir = Path("outputs")
    data_dir = Path("data")

    print("📁 **REORGANIZING EXPERIMENTAL DATA**")
    print("=" * 50)

    # Find all experiment directories (excluding archive)
    experiment_dirs = []
    for item in outputs_dir.iterdir():
        if item.is_dir() and item.name != "archive":
            experiment_dirs.append(item)

    print(f"📊 Found {len(experiment_dirs)} experiment directories to reorganize")

    # Create mapping
    reorganization_plan = []

    for exp_dir in experiment_dirs:
        params = parse_experiment_directory(exp_dir.name)
        target_path = create_target_path(params, data_dir)

        # Find model directories within this experiment
        model_dirs = [d for d in exp_dir.iterdir() if d.is_dir()]

        for model_dir in model_dirs:
            plan_item = {
                'source': model_dir,
                'target': target_path / model_dir.name,
                'params': params
            }
            reorganization_plan.append(plan_item)

    # Show reorganization plan
    print("\n📋 **REORGANIZATION PLAN**")
    print(f"Will create {len(set(item['target'].parent for item in reorganization_plan))} new directory structures")
    print(f"Will copy {len(reorganization_plan)} model directories")

    print("\n🔍 **SAMPLE MAPPINGS:**")
    for item in reorganization_plan[:3]:
        params = item['params']
        print(f"  {params['scenario']}/{params['scoring_method']}/{params['choices']}/{params['model_match']}/{params['context']}")
        print(f"    ← {item['source']}")
        print()

    # Confirm before proceeding
    response = input(f"\n❓ Proceed with copying {len(reorganization_plan)} directories? (y/N): ")
    if response.lower() != 'y':
        print("❌ Operation cancelled")
        return

    # Execute reorganization
    print("\n🚀 **EXECUTING REORGANIZATION**")

    copied_count = 0
    for item in reorganization_plan:
        try:
            # Create target directory
            item['target'].parent.mkdir(parents=True, exist_ok=True)

            # Copy the model directory
            if item['target'].exists():
                print(f"  ⚠️ Skipping {item['target']} (already exists)")
            else:
                shutil.copytree(item['source'], item['target'])
                copied_count += 1
                print(f"  ✅ Copied {item['source'].name}")

        except Exception as e:
            print(f"  ❌ Error copying {item['source']}: {e}")

    print("\n🎉 **REORGANIZATION COMPLETE!**")
    print(f"✅ Successfully copied {copied_count} directories")
    print("📁 New structure available in: ./data/")

    # Show final structure
    print("\n📂 **NEW DIRECTORY STRUCTURE:**")
    if data_dir.exists():
        for scenario in sorted(data_dir.iterdir()):
            if scenario.is_dir():
                print(f"  {scenario.name}/")
                for scoring in sorted(scenario.iterdir()):
                    if scoring.is_dir():
                        print(f"    {scoring.name}/")
                        for choices in sorted(scoring.iterdir()):
                            if choices.is_dir():
                                print(f"      {choices.name}/")
                                for model_match in sorted(choices.iterdir()):
                                    if model_match.is_dir():
                                        print(f"        {model_match.name}/")
                                        for context in sorted(model_match.iterdir()):
                                            if context.is_dir():
                                                model_dirs = [d.name for d in context.iterdir() if d.is_dir()]
                                                print(f"          {context.name}/ [{len(model_dirs)} model(s)]")


def preview_reorganization():
    """Preview the reorganization without actually copying."""

    outputs_dir = Path("outputs")
    data_dir = Path("data")

    print("🔍 **REORGANIZATION PREVIEW**")
    print("=" * 40)

    experiment_dirs = [d for d in outputs_dir.iterdir() if d.is_dir() and d.name != "archive"]

    print(f"Found {len(experiment_dirs)} experiments to reorganize:")

    for exp_dir in sorted(experiment_dirs):
        params = parse_experiment_directory(exp_dir.name)
        target_path = create_target_path(params, data_dir)

        model_dirs = [d for d in exp_dir.iterdir() if d.is_dir()]

        print(f"\n📁 {exp_dir.name}")
        print(f"  → data/{params['scenario']}/{params['scoring_method']}/{params['choices']}/{params['model_match']}/{params['context']}/")
        print(f"  Models: {[d.name for d in model_dirs]}")


if __name__ == "__main__":
    # First show preview
    preview_reorganization()

    print("\n" + "="*60)

    # Then ask if user wants to proceed
    reorganize_experiments()
