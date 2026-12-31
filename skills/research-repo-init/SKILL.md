---
name: research-repo-init
description: >-
  Initialize a standardized, reproducible AI/ML research or engineering
  prototype repository with consistent directory naming, pyproject.toml,
  multi-machine .env path decoupling, experiment ledger, unit tests, and
  living PLAN/DATA/handoff docs. Use when starting a new research project,
  paper codebase, data-processing pipeline, or research demo prototype.
---

# Research Repository Initializer

Scaffold a clean, reproducible research or engineering-prototype repository
with standardized naming (`configs/`, `data/`, `docs/`, `demo/`, `tools/`,
`scripts/`, `tests/`, `outputs/`, `weights/`), eliminating directory drift
across projects while keeping multi-machine paths, upstream submodules, and
AI/human handoff notes disciplined.

## When to Use

- The user wants to start a new research, paper, data-pipeline, or prototype
  repository (not a leaderboard competition — use `competition-repo-init` for
  competitions).
- The user wants to standardize an existing research directory into a clean,
  reproducible layout.

## Workflow

### Step 1: Collect Minimal Parameters

Confirm any missing parameters from the user (keep questions brief; use
sensible defaults if the user wants fast setup):

1. **Target directory** (`--target`): Where to initialize the repository (default: current workspace root).
2. **Project name** (`--name`): Short slug for the project (e.g., `bdd_mdet`, `road_health`).
3. **Research profile** (`--profile`): One of `algorithm`, `pipeline`, `prototype` (default: `algorithm`). See [references/research-profiles.md](./references/research-profiles.md).
4. **Python version** (`--python-version`): Minimum Python version for `pyproject.toml` (default: `3.10`).
5. **External code directory** (`--vendor-dir`): Directory for Git submodules (`models` or `third_party`; default depends on profile).

Optional flags:
- `--no-data-doc`: Skip generating `DATA.md` (included by default).
- `--with-paper-dir`: Create `docs/paper/` for manuscript/LaTeX assets (enabled automatically for `algorithm`).
- `--with-claude-md`: Also create a lightweight `CLAUDE.md` pointing to `AGENTS.md`.
- `--force`: Overwrite existing files (omit by default).

### Step 2: Run the Generator Script

Run the cross-platform Python 3 standard-library generator located next to this
skill:

```bash
python <skill_dir>/scripts/init_repo.py \
  --target <target_dir> \
  --name <project_name> \
  --profile <research_profile>
```

If initializing into a non-empty directory, run with `--dry-run` first and
confirm with the user before writing files.

### Step 3: Initialize Git & Local Environment

1. If `<target_dir>` is not yet a Git repository, run `git init` inside it.
2. Remind the user to:
   - Copy `.env.example` to `.env` and fill in machine-local `DATA_ROOT` / `OUTPUT_ROOT`.
   - Record research goals and milestones in `PLAN.md`, and dataset layout/conventions in `DATA.md`.
   - Add external/modified upstream repositories as Git submodules under `models/` or `third_party/` via `git submodule add <url> <vendor_dir>/<name>`.

### Step 4: Verify the Scaffold

Run both verification checks inside `<target_dir>`:

1. Run unit tests for core utilities and experiment ledger helpers:
   ```bash
   pytest tests
   ```
   (If `pytest` is not installed, fall back to `python -m unittest discover -s tests`.)
2. Check Git hygiene:
   ```bash
   git status --short
   ```
   Confirm `.env`, `data/`, `outputs/`, `weights/`, `logs/`, and `tmp/` are ignored, while `configs/`, `tools/`, `scripts/`, `tests/`, `docs/experiments.csv`, `pyproject.toml`, `README.md`, `PLAN.md`, `handoff.md`, and `AGENTS.md` are tracked.

## Reference Documentation

- Research profiles and canonical directory naming: [references/research-profiles.md](./references/research-profiles.md)
