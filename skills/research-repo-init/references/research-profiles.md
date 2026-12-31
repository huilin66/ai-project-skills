# Research Profiles & Canonical Naming

`scripts/init_repo.py` standardizes directory naming across all research
repositories to prevent drift (e.g., `configs/` instead of mixed `config/`,
`docs/` instead of `doc/`, `weights/` instead of `weight/`, `outputs/` instead
of mixed `output/`/`results/`/`runs/`).

## Supported Profiles

| Profile | Best For | Default Vendor Dir | Extra Structure |
| :--- | :--- | :--- | :--- |
| `algorithm` | Model/method research, benchmarks, ablations, paper codebases | `models/` | `scripts/train/`, `scripts/eval/`, `docs/paper/`, `docs/experiments.csv` |
| `pipeline` | Multi-stage data ingestion, geospatial/streetview/sensor processing | `third_party/` | `pipeline.py`, `scripts/ingest/`, `scripts/process/`, `DATA.md` |
| `prototype` | End-to-end research prototype with backend/UI/demo app | `third_party/` | `pipeline.py`, `app.py`, `backend/`, `demo/`, `DATA.md`, `docs/reports/` |

## Canonical Directory Roles

| Path | Tracked in Git? | Purpose |
| :--- | :--- | :--- |
| `configs/` | Yes | YAML/JSON experiment and pipeline configurations |
| `tools/` | Yes | Reusable Python modules (`project_utils.py`, data/metric helpers) |
| `scripts/` | Yes | Thin CLI / shell entry points organized by workflow stage |
| `tests/` | Yes | `pytest` / `unittest` suite for core utilities and pipelines |
| `demo/` | Selective | Lightweight reproducible demo scripts or small sample assets |
| `docs/` | Yes | Design specs, `docs/experiments.csv`, paper/report sources |
| `models/` or `third_party/` | Submodules | Upstream or forked external repositories managed via `.gitmodules` |
| `data/` | Ignored | Raw and processed datasets (or symlinked from `DATA_ROOT` in `.env`) |
| `outputs/` | Ignored | Experiment runs, rendered figures, exported predictions |
| `weights/` | Ignored | Pretrained and trained checkpoints |
| `logs/`, `tmp/` | Ignored | Runtime logs and temporary scratch files |

## Experiment Ledger (`docs/experiments.csv`)

Lightweight tracked ledger for research hypotheses and ablations:

| Column | Purpose |
| :--- | :--- |
| `exp_id` | Unique experiment identifier (e.g., `exp001_baseline`) |
| `date` | ISO date (`YYYY-MM-DD`) |
| `hypothesis` | What this experiment tests |
| `config` | Path to config file or key overrides |
| `dataset_version` | Dataset/split identifier |
| `checkpoint_sha256` | Optional SHA-256 hash of key model checkpoint |
| `metrics_json` | JSON object of evaluation metrics |
| `status` | `planned` / `running` / `completed` / `discarded` |
| `output_dir` | Path under `outputs/` |
| `notes` | Key takeaway or next step |
