# Task Profiles Reference

`scripts/init_repo.py` adapts the generated `scripts/` stage directories,
default metric, and `configs/common.yaml` section based on `--profile`.

| Profile | Default Metric | Default Modalities | `scripts/` Stage Layout | Typical `models/` Usage |
| :--- | :--- | :--- | :--- | :--- |
| `cv_det` | `map50_95` | `rgb` | `s0_prepare`, `s1_baseline`, `s2_iterate`, `s3_postprocess` | Detection frameworks as Git submodules (`ultralytics`, `mmdet`, `rf-detr`, etc.) |
| `cv_cls_seg` | `f1_macro` | `rgb` | `s0_prepare`, `s1_baseline`, `s2_iterate`, `s3_postprocess` | Vision backbones / segmentation repos (`timm`, `mmseg`, custom forks) |
| `multimodal` | `map50_95` | `rgb,infrared,depth` | `m0_prepare`, `m1_single`, `m2_double`, `m3_fusion` | Single-modal and multi-modal fusion forks as Git submodules |
| `tabular` | `auc` | `tabular` | `s0_prepare`, `s1_features`, `s2_models`, `s3_ensemble` | Feature pipelines, GBDT/NN model modules |
| `nlp` | `f1_macro` | `text` | `s0_prepare`, `s1_baseline`, `s2_finetune`, `s3_postprocess` | LLM/Transformer fine-tuning wrappers |
| `general` | `score` | `default` | `s0_prepare`, `s1_baseline`, `s2_iterate`, `s3_postprocess` | Any external model repos or custom modules |

## Stage Responsibilities

- **Prepare (`s0_prepare` / `m0_prepare`)**: Data audit, fixed split creation under `data/splits/<dataset_id>/`, dataset version diffing, and fast 1-2 epoch / tiny-subset smoke tests.
- **Baseline (`s1_baseline` / `m1_single`)**: Strong, reproducible baseline models trained on the frozen split with `config.json` recorded in every run directory.
- **Iterate (`s2_iterate` / `m2_double` / `m3_fusion`)**: Architecture exploration, multimodal fusion, resolution/scale sweeps, and multi-seed / K-fold runs.
- **Post-process & Ensemble (`s3_postprocess` / `s3_ensemble`)**: TTA, threshold/NMS sweeps, model blending/stacking, and final submission packaging.
