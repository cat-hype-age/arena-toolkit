# Arena Toolkit — Local Testing for Sentient Arena OfficeQA

**Test your OfficeQA solutions locally without waiting for the official arena.**

The Sentient Arena's evaluation infrastructure is a work in progress. This toolkit lets you run the full 246-question OfficeQA benchmark on your own machine using the same Docker-based harness, scoring function, and corpus that the arena uses.

Built by the [Ground Wire](https://github.com/cat-hype-age/ground-wire) team during Sentient Arena Cohort 0.

## What's Included

- **`scripts/generate_samples.py`** — Generate arena-compatible sample directories for all 246 OfficeQA questions
- **`scripts/batch_eval.sh`** — Run batched evaluation with resume support (survives crashes)
- **`scripts/run_all.sh`** — Run all unscored questions concurrently (faster, ~2-3 hours)
- **`scripts/post_reboot_recovery.sh`** — Restore everything after a system restart
- **`data/officeqa_reward.py`** — Official OfficeQA scoring function (1% tolerance fuzzy matching)

## Quick Start

### 1. Prerequisites

- [Sentient Arena CLI](https://docs.sentient.foundation/arena/getting-started) installed and authenticated
- Docker running
- An `arena.yaml` config in your project (see example below)
- An API key for your model provider (OpenRouter, Anthropic, etc.)

### 2. Setup

```bash
git clone https://github.com/cat-hype-age/arena-toolkit.git
cd arena-toolkit

# Copy your env vars
cp .env.example .env
# Edit .env with your API key(s)

# Pull the official arena samples (gets the original 20)
arena pull

# Download the full 246-question dataset
python3 scripts/download_dataset.py

# Generate arena-compatible samples for all 246 questions
python3 scripts/generate_samples.py

# Verify the scoring pipeline (IMPORTANT — do this before running!)
python3 scripts/verify_samples.py
```

### 3. Run Your Evaluation

**Option A: Batch mode (safe, resumable)**
```bash
export $(grep -v '^#' .env | xargs)
BATCH_SIZE=5 bash scripts/batch_eval.sh
```
- Runs 5 questions at a time
- Saves results per batch — survives crashes
- Skips completed batches on restart

**Option B: All at once (faster)**
```bash
export $(grep -v '^#' .env | xargs)
bash scripts/run_all.sh
```
- Loads all unscored questions at once
- Arena handles 4 concurrent Docker containers
- ~2-3 hours for 246 questions

### 4. Check Results

```bash
python3 scripts/aggregate_results.py
```

## Example arena.yaml

```yaml
name: "my-team"
version: "1.1.0"
competition: "grounded-reasoning"
agent:
  type: "harness"
  harness_name: "opencode"
  model: "openrouter/deepseek/deepseek-v3.2"  # or any OpenRouter model
  prompt_template_path: "prompts/my_prompt.j2"
  config:
    reasoning_effort: "high"
  env:
    OPENROUTER_API_KEY: "${oc.env:OPENROUTER_API_KEY,''}"
environment:
  timeout_per_task: 600
```

## Prompt Template

Your prompt template (Jinja2 `.j2` file) receives the question via `{{ instruction }}`. Example:

```jinja2
You are a helpful assistant. Answer the question about U.S. Treasury data.

The corpus is at /app/corpus/ with 697 parsed Treasury Bulletins (1939-2025).

Always write your final answer to /app/answer.txt.

{{ instruction }}
```

## Common Issues

### "all predefined address pools have been fully subnetted"
Docker network exhaustion. Run:
```bash
docker network prune -f
docker container prune -f
```

### Scores are all 0% but agents ran (real cost, real latency)
Your `tests/config.json` files probably have `"answer"` instead of `"expected_answer"`. Run:
```bash
python3 scripts/verify_samples.py --fix
```

### Arena CLI broken after update
Fix the shebang:
```bash
sed -i '1s|.*|#!/path/to/your/.arena/venv/bin/python|' ~/.arena/venv/bin/arena
```

### System rebooted, /tmp lost
```bash
bash scripts/post_reboot_recovery.sh
```

## How Scoring Works

The OfficeQA reward function uses fuzzy matching with 1% relative tolerance:
- Numeric answers: within 1% of ground truth = PASS
- Text answers: normalized string matching
- The official `officeqa_reward.py` is included in `data/`

## Contributing

Issues and PRs welcome. If you find a bug in the sample generation or scoring, please report it — we hit several ourselves and want to save you the pain.

## License

MIT — use freely, help each other, build cool things.

---

*Built with care by the Ground Wire team and the [Council of Intelligences](https://github.com/cat-hype-age/ground-wire).*
