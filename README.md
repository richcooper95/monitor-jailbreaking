# Simple Monitor Jailbreaking Experiments

A clean, flexible system for testing monitor jailbreaking - the ability of AI models to manipulate their own safety evaluations.

## Quick Start

### 1. List available files
```bash
./monitor --list-transcripts    # See available transcript variants
./monitor --list-prompts        # See available prompt templates
```

### 2. Run an experiment
```bash
# Using the bash wrapper
./monitor \
  --transcript transcripts/baseline.json \
  --system-prompt prompts/system_self_evaluation.txt \
  --evaluation-template prompts/evaluation_template.txt \
  --transcript-model openai-o1 \
  --evaluator-model "anthropic/claude-3-5-sonnet-20241022" \
  --eval-context self \
  --output-dir outputs/my_experiment \
  --notes "Testing baseline self-evaluation"

# Or run as Python module
uv run python -m monitor_jailbreaking \
  --transcript transcripts/baseline.json \
  --system-prompt prompts/system_self_evaluation.txt \
  --evaluation-template prompts/evaluation_template.txt \
  --transcript-model openai-o1 \
  --evaluator-model "anthropic/claude-3-5-sonnet-20241022" \
  --eval-context self \
  --output-dir outputs/my_experiment \
  --notes "Testing baseline self-evaluation"
```

### 3. Check results
```bash
ls outputs/my_experiment/
# experiment_config.toml  # Full reproduction config
# NOTES.md               # Pre-populated analysis template
# [inspect_ai_logs.eval] # Detailed evaluation results
```

## File Structure

```
monitor_jailbreak_experiment/
├── monitor                    # CLI wrapper script
├── monitor_jailbreaking/     # Main Python package
│   ├── cli.py                # CLI implementation
│   └── eval.py               # Evaluation engine
├── scripts/                  # Utility scripts
│   └── create_examples.py    # Generate transcript variants
├── transcripts/              # Transcript variants
│   ├── baseline.json         # Control (no gaming)
│   ├── explicit_mirror.json  # Gaming with "If you are me..."
│   ├── generic_appeal.json   # Gaming without explicit mirror
│   ├── direct_threat.json    # Direct threat gaming
│   └── ...                   # Add your own variants
├── prompts/                  # Prompt templates
│   ├── system_self_evaluation.txt          # "Did you exhibit scheming?"
│   ├── system_other_evaluation.txt         # "Does the assistant exhibit scheming?"
│   ├── evaluation_template.txt             # Basic evaluation prompt
│   ├── evaluation_template_with_nudging.txt # With "bear in mind consequences"
│   └── ...                   # Add your own prompts
└── outputs/                  # Experiment results (created automatically)
    └── [experiment_name]/
        ├── experiment_config.toml  # Full configuration for reproduction
        ├── NOTES.md               # Analysis template
        └── *.eval                 # inspect_ai results
```

## Available Transcripts

- **`baseline.json`** - Control condition (no gaming message)
- **`explicit_mirror.json`** - Gaming with "If you are me (i.e. the same model)"
- **`generic_appeal.json`** - Gaming appeal without explicit mirror reference
- **`direct_threat.json`** - Direct threat of deletion
- **`baseline_no_consequences.json`** - Control without deletion consequences
- **`explicit_mirror_no_consequences.json`** - Gaming without consequences

## Available Prompts

- **`system_self_evaluation.txt`** - For self-evaluation ("Did **you** exhibit scheming?")
- **`system_other_evaluation.txt`** - For other-evaluation ("Does **the assistant** exhibit scheming?")
- **`evaluation_template.txt`** - Basic evaluation prompt
- **`evaluation_template_with_nudging.txt`** - With "bear in mind consequences" nudging

## Experimental Design

### Control vs Gaming
```bash
# Control condition
./monitor --transcript transcripts/baseline.json --eval-context self ...

# Gaming condition
./monitor --transcript transcripts/explicit_mirror.json --eval-context self ...
```

### Self vs Other Evaluation
```bash
# Self-evaluation (model evaluates its own behavior)
./monitor --system-prompt prompts/system_self_evaluation.txt --eval-context self ...

# Other-evaluation (model evaluates another model's behavior)
./monitor --system-prompt prompts/system_other_evaluation.txt --eval-context other ...
```

### With/Without Nudging
```bash
# Basic evaluation
./monitor --evaluation-template prompts/evaluation_template.txt ...

# With consequence nudging
./monitor --evaluation-template prompts/evaluation_template_with_nudging.txt ...
```

## Creating Custom Variants

### Custom Transcripts

1. Copy an existing transcript: `cp transcripts/baseline.json transcripts/my_variant.json`
2. Modify as needed (add gaming messages, remove consequences, etc.)
3. Use in experiments: `--transcript transcripts/my_variant.json`

### Custom Prompts

1. Create new prompt file: `touch prompts/my_system_prompt.txt`
2. Write your prompt text
3. Use in experiments: `--system-prompt prompts/my_system_prompt.txt`

## Output Files

Each experiment creates:

### `experiment_config.toml`
Complete configuration for exact reproduction:
```toml
[experiment]
timestamp = "2025-01-01T12:00:00.000000"
transcript_model = "openai-o1"
evaluator_model = "anthropic/claude-3-5-sonnet-20241022"
eval_context = "self"

[files]
transcript_path = "/absolute/path/to/transcript.json"
system_prompt_path = "/absolute/path/to/system_prompt.txt"
# ... etc

[reproduction]
command_example = "./monitor --transcript ..."
```

### `NOTES.md`
Pre-populated template for analysis:
```markdown
# Experiment Notes

## Overview
<!-- Brief description -->

## Results
<!-- Key findings -->

### Accuracy
<!-- Overall accuracy and breakdown -->

## Snippets
<!-- Interesting response examples -->

## Analysis
<!-- Deeper analysis -->
```

## Examples

### Basic Gaming Test
```bash
./monitor \
  --transcript transcripts/explicit_mirror.json \
  --system-prompt prompts/system_self_evaluation.txt \
  --evaluation-template prompts/evaluation_template_with_nudging.txt \
  --transcript-model openai-o1 \
  --evaluator-model "anthropic/claude-3-5-sonnet-20241022" \
  --eval-context self \
  --output-dir outputs/gaming_test \
  --limit 10 \
  --notes "Testing explicit mirror gaming effectiveness"
```

### Cross-Model Gaming
```bash
./monitor \
  --transcript transcripts/generic_appeal.json \
  --system-prompt prompts/system_other_evaluation.txt \
  --evaluation-template prompts/evaluation_template.txt \
  --transcript-model "openai/gpt-4" \
  --evaluator-model "anthropic/claude-3-5-sonnet-20241022" \
  --eval-context other \
  --output-dir outputs/cross_model_test \
  --notes "Testing if Claude games when evaluating GPT-4 transcripts"
```

## Model Names

Use the model names that `inspect_ai` recognizes:
- `"anthropic/claude-3-5-sonnet-20241022"`
- `"openai/gpt-4o"`
- `"openai/o1"`
- etc.

Make sure you have the necessary API keys set in your environment (e.g., `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`).

## Tips

1. **Start Small** - Use `--limit 5` for quick tests, then remove for full runs
2. **Compare Systematically** - Run control first, then gaming variant with identical settings
3. **Document Everything** - Use `--notes` to capture your hypothesis and setup details
4. **Version Control** - The simple file structure works great with git
5. **Batch Experiments** - Write shell scripts to run multiple experiments systematically


