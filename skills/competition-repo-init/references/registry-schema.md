# Experiment & Submission Registry Schemas

Every competition repository initialized by this skill maintains two versioned
CSV registries under `submissions/`. Both files are explicitly un-ignored in
`.gitignore` (`!submissions/registry*.csv`) so experiment history stays in Git
even though heavy `.zip`/`.csv` submission artifacts remain ignored.

## 1. `submissions/registry.csv`

Tracks every generated submission and ties online leaderboard scores back to an
exact checkpoint hash and offline validation metric.

| Column | Purpose |
| :--- | :--- |
| `submission_id` | Unique identifier, e.g. `<model>_<modality>_<YYYYMMDD_HHMMSS>` |
| `created_at` | ISO-8601 timestamp with timezone |
| `model_type` | Framework / architecture family (e.g., `yolo11`, `lgbm`, `deberta`) |
| `modality` | Input modality or combination (e.g., `rgb`, `rgb+infrared+depth`, `tabular`) |
| `checkpoint` | Path to weights/model artifact used for inference |
| `checkpoint_sha256` | SHA-256 digest of the checkpoint for exact reproducibility across machines |
| `training_run` | Directory of the originating training run containing `config.json` |
| `test_samples` | Number of test items inferred |
| `predictions` | Total predicted rows/boxes/records written |
| `submission_file` | Output path of the generated submission artifact |
| `offline_<metric>` | Offline validation score on the shared frozen split |
| `online_<metric>` | Online public/stage-1 leaderboard score (filled after upload) |
| `online_<metric>_stage2` | Stage-2 / private leaderboard score (optional) |
| `inference_hyperparameter_changes` | JSON diff of any inference overrides vs defaults (e.g., `{"imgsz": {"default": 640, "used": 1280}}`) |
| `notes` | Free-text notes (server name, TTA flag, ensemble recipe) |

## 2. `submissions/registry_postprocess.csv`

Tracks offline validation sweeps (thresholds, NMS, TTA, ensembling weights) so
post-processing decisions are backed by evidence rather than leaderboard probing.

| Column | Purpose |
| :--- | :--- |
| `experiment_id` | Group identifier for a sweep run |
| `experiment_date` | Date (`YYYY-MM-DD`) |
| `machine` | Host/GPU identifier (e.g., `A100-1`, `local-win`) |
| `model_type` | Framework / model family |
| `modality` | Input modality or combination |
| `checkpoint` | Checkpoint path |
| `checkpoint_sha256` | Checkpoint SHA-256 hash |
| `split` | Validation split name (e.g., `val`, `oof_5fold`) |
| `val_samples` | Number of evaluated samples |
| `variant` | Sweep variant label (e.g., `baseline`, `tta_hflip`, `nms_0.6`) |
| `offline_<metric>` | Primary offline metric |
| `secondary_metrics` | JSON object of extra metrics (e.g., precision, recall, F1, AP50) |
| `params_json` | JSON object of post-processing parameters tested |
| `selection_scope` | Explicitly record whether tuning was `held-out` or `in-sample` to flag overfitting risk |
| `results_directory` | Directory storing detailed predictions/plots/trials |

## 3. Run Metadata Contract (`runs/<dataset_id>/<run_name>/config.json`)

Every training wrapper should write a `config.json` file into its run directory
with at least:

```json
{
  "dataset_id": "phase1_train",
  "model_type": "baseline",
  "modality": "rgb",
  "seed": 0,
  "metric": "map50_95"
}
```

Downstream validation and submission scripts can then infer `model_type` and
`modality` automatically from any checkpoint path using
`tools/project_utils.py:load_run_config()`.
