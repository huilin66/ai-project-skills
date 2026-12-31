# ai-project-skills

Cross-harness Agent Skills for AI/ML **competitions** and **research projects**,
distilled from production engineering and research repository workflows.

Compatible with **Antigravity**, **Claude Code**, **Codex**, **Cursor**,
**Gemini CLI**, **OpenCode**, and any agent supporting the open
[Agent Skills](https://agentskills.io) `skills/<name>/SKILL.md` layout.

## Available Skills

| Skill | Use Case | Highlights |
| :--- | :--- | :--- |
| [`competition-repo-init`](./skills/competition-repo-init/SKILL.md) | AI/ML Competitions | Dataset/split isolation, `.env` path decoupling, hashed `submissions/registry.csv` & `registry_postprocess.csv`, smoke tests, `AGENTS.md`, `handoff.md`. |
| [`research-repo-init`](./skills/research-repo-init/SKILL.md) | Research / Paper / Prototype Projects | Unified directory naming (`configs/`, `docs/`, `demo/`, `outputs/`, `weights/`, `tests/`), `pyproject.toml`, `PLAN.md`, `DATA.md`, `handoff.md`, `AGENTS.md`, lightweight `docs/experiments.csv`. |

## Installation

### Option 1: Local Cross-Harness Installer (Recommended after `git clone`)

Works on Windows, Linux, and macOS using Python 3 standard library only:

```bash
# Install all skills to Antigravity (~/.gemini/config/skills)
python install.py --target antigravity

# Install to multiple harnesses at once
python install.py --target antigravity,claude,codex,cursor

# Install to all supported harnesses
python install.py --target all

# Install only one specific skill
python install.py --target antigravity --skill research-repo-init

# Install into a specific project's .agents/skills/
python install.py --project /path/to/your/repo

# Use symlinks instead of copying (handy when editing skills locally)
python install.py --target antigravity --mode symlink --force
```

### Option 2: Open Skills CLI (after pushing to GitHub)

```bash
npx skills add <your-github-username>/ai-project-skills
```

### Option 3: Git Submodule (Team Sharing Inside a Repo)

```bash
git submodule add <repo-url> .agents/ai-project-skills
```

## Direct CLI Usage (Without an Agent)

```bash
# Initialize a competition repo
python skills/competition-repo-init/scripts/init_repo.py \
  --target /path/to/new_comp_repo \
  --name my_competition \
  --profile cv_det \
  --metric map50_95

# Initialize a research repo
python skills/research-repo-init/scripts/init_repo.py \
  --target /path/to/new_research_repo \
  --name my_research \
  --profile algorithm
```
