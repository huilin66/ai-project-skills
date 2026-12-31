---
name: competition-repo-init
description: >-
  Initialize a structured, reproducible AI/ML competition repository with
  dataset and split isolation, multi-machine path decoupling, submission and
  post-processing registries, smoke-test scaffolding, unit tests, and living
  handoff documentation. Use when starting a new AI/ML competition project,
  scaffolding a contest workspace, or standardizing an existing competition repo.
---

# Competition Repository Initializer

Scaffold a battle-tested, reproducible AI/ML competition repository modeled on
production contest workflows: isolated dataset/split versioning, Git submodule
isolation for upstream models, multi-machine `.env` path decoupling, hashed
submission/post-processing CSV registries, smoke-test gates, and AI/human
handoff docs.

## When to Use

- The user wants to start a new AI/ML competition project from scratch.
- The user wants to standardize an existing directory into a structured
  competition repository.

## Workflow

### Step 1: Collect Minimal Parameters

Before generating files, confirm any missing parameters from the user (keep
questions brief; offer sensible defaults if the user prefers quick setup):

1. **Target directory** (`--target`): Where to initialize the repository (default: current workspace root).
2. **Project name** (`--name`): Short slug for the competition (e.g., `aic_mdet`, `kaggle_birdclef`).
3. **Task profile** (`--profile`): One of `cv_det`, `cv_cls_seg`, `multimodal`, `tabular`, `nlp`, `general` (default: `general`). See [references/task-profiles.md](./references/task-profiles.md) for what each profile configures.
4. **Primary metric** (`--metric`): Main evaluation metric column name (e.g., `map50_95`, `f1_macro`, `auc`, `rmse`; default depends on profile).
5. **Modalities** (`--modalities`): Comma-separated input modalities (e.g., `rgb` or `rgb,infrared,depth`; default: `default`).
6. **Submission format** (`--submission-format`): `zip`, `csv`, `json`, or `jsonl` (default: `zip`).

Optional flags:
- `--dataset-id`: Initial dataset version ID (default: `phase1_train`).
- `--with-claude-md`: Also create a lightweight `CLAUDE.md` pointing to `AGENTS.md`.
- `--force`: Overwrite existing files (omit by default to avoid clobbering existing work).

### Step 2: Run the Generator Script

Run the cross-platform Python 3 standard-library generator located next to this
skill:

```bash
python <skill_dir>/scripts/init_repo.py \
  --target <target_dir> \
  --name <project_name> \
  --profile <task_profile> \
  --metric <primary_metric> \
  --modalities <modalities> \
  --submission-format <submission_format> \
  --dataset-id <dataset_id>
```

If initializing into a non-empty directory, run with `--dry-run` first and
confirm with the user before writing files.

### Step 3: Initialize Git & Local Environment

1. If `<target_dir>` is not yet a Git repository, run `git init` inside it.
2. Remind the user to:
   - Copy `.env.example` to `.env` and fill in machine-local `DATA_ROOT` / `TEST_ROOT`.
   - Verify class/label definitions and `dataset.id` in `configs/common.yaml` before formal runs.
   - Add third-party or modified upstream model repos under `models/` via `git submodule add <url> models/<name>`.

### Step 4: Verify the Scaffold

Run both verification checks inside `<target_dir>`:

1. Run unit tests for core utilities and registry helpers:
   ```bash
   pytest tools/tests
   ```
   (If `pytest` is not installed in the active Python environment, fall back to `python -m unittest discover -s tools/tests`.)
2. Check Git hygiene:
   ```bash
   git status --short
   ```
   Confirm `.env`, `data/`, `runs/`, `checkpoints/`, and large weight/archive files are ignored, while `configs/`, `tools/`, `scripts/`, `submissions/registry*.csv`, `handoff.md`, and `AGENTS.md` are tracked.

## Reference Documentation

- Task profiles and directory presets: [references/task-profiles.md](./references/task-profiles.md)
- Submission & post-processing registry schemas: [references/registry-schema.md](./references/registry-schema.md)
