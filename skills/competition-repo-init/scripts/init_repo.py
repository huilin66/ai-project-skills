#!/usr/bin/env python3
"""Cross-platform AI/ML competition repository scaffold generator (stdlib only)."""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = SCRIPT_DIR.parent / "assets" / "templates"

SAFE_SLUG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

TASK_PROFILES: Dict[str, Dict[str, object]] = {
    "cv_det": {
        "default_metric": "map50_95",
        "default_modalities": ["rgb"],
        "stages": [
            ("s0_prepare", "Data audit, frozen train/val split, and end-to-end smoke tests"),
            ("s1_baseline", "Single-model detection baselines on the shared split"),
            ("s2_iterate", "Architecture/resolution sweeps, augmentation, and multi-seed runs"),
            ("s3_postprocess", "TTA, NMS/class-threshold sweeps, WBF ensemble, and final packaging"),
        ],
    },
    "cv_cls_seg": {
        "default_metric": "f1_macro",
        "default_modalities": ["rgb"],
        "stages": [
            ("s0_prepare", "Data audit, stratified/group split, and end-to-end smoke tests"),
            ("s1_baseline", "Strong single-backbone baselines on the shared split"),
            ("s2_iterate", "Backbone diversity, resolution/loss tuning, and K-fold training"),
            ("s3_postprocess", "TTA, threshold calibration, ensembling, and final packaging"),
        ],
    },
    "multimodal": {
        "default_metric": "map50_95",
        "default_modalities": ["rgb", "infrared", "depth"],
        "stages": [
            ("m0_prepare", "Cross-modal alignment audit, frozen split, and smoke tests"),
            ("m1_single", "Single-modality baselines to quantify each modality's value"),
            ("m2_double", "Dual-modality fusion baselines and ablation comparisons"),
            ("m3_fusion", "Full multimodal fusion, post-processing, and final packaging"),
        ],
    },
    "tabular": {
        "default_metric": "auc",
        "default_modalities": ["tabular"],
        "stages": [
            ("s0_prepare", "Schema/missingness audit, leakage-free CV split, and smoke tests"),
            ("s1_features", "Feature engineering pipeline and drift/importance analysis"),
            ("s2_models", "GBDT / neural tabular baselines and diverse model families"),
            ("s3_ensemble", "Blending/stacking, threshold calibration, and final packaging"),
        ],
    },
    "nlp": {
        "default_metric": "f1_macro",
        "default_modalities": ["text"],
        "stages": [
            ("s0_prepare", "Text/label audit, group/stratified split, and smoke tests"),
            ("s1_baseline", "Fast baseline model and validation metric verification"),
            ("s2_finetune", "Pretrained backbone fine-tuning, prompt/loss/context sweeps"),
            ("s3_postprocess", "Thresholding, ensembling, and final packaging"),
        ],
    },
    "general": {
        "default_metric": "score",
        "default_modalities": ["default"],
        "stages": [
            ("s0_prepare", "Data audit, frozen validation split, and end-to-end smoke tests"),
            ("s1_baseline", "Reproducible baseline models on the shared split"),
            ("s2_iterate", "Model/feature iteration and controlled ablations"),
            ("s3_postprocess", "Post-processing sweeps, ensembling, and final packaging"),
        ],
    },
}


def validate_slug(value: str, label: str) -> str:
    cleaned = value.strip()
    if not SAFE_SLUG_RE.fullmatch(cleaned):
        raise ValueError(
            f"Invalid {label} '{value}': use only letters, digits, dots, underscores, and hyphens, "
            "starting with a letter or digit."
        )
    return cleaned


def render_template(template_name: str, context: Dict[str, str]) -> str:
    path = TEMPLATES_DIR / template_name
    if not path.is_file():
        raise FileNotFoundError(f"Missing template file: {path}")
    text = path.read_text(encoding="utf-8")
    for key, value in context.items():
        text = text.replace(f"{{{{{key}}}}}", value)
    return text


def write_output(
    target_path: Path,
    content: str,
    force: bool,
    dry_run: bool,
) -> Tuple[str, Path]:
    if target_path.exists() and not force:
        return ("SKIP", target_path)
    if dry_run:
        return ("DRYRUN", target_path)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(content, encoding="utf-8", newline="\n")
    return ("WRITE", target_path)


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Initialize a structured, reproducible AI/ML competition repository."
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=Path.cwd(),
        help="Target directory for the competition repository (default: current directory).",
    )
    parser.add_argument(
        "--name",
        default="",
        help="Short competition project name (default: target directory name).",
    )
    parser.add_argument(
        "--profile",
        choices=sorted(TASK_PROFILES.keys()),
        default="general",
        help="Task profile preset (default: general).",
    )
    parser.add_argument(
        "--metric",
        default="",
        help="Primary evaluation metric column name (default depends on --profile).",
    )
    parser.add_argument(
        "--modalities",
        default="",
        help="Comma-separated input modalities (default depends on --profile).",
    )
    parser.add_argument(
        "--submission-format",
        choices=("zip", "csv", "json", "jsonl"),
        default="zip",
        help="Expected submission artifact format (default: zip).",
    )
    parser.add_argument(
        "--dataset-id",
        default="phase1_train",
        help="Initial dataset version identifier (default: phase1_train).",
    )
    parser.add_argument(
        "--with-claude-md",
        action="store_true",
        help="Also generate a lightweight CLAUDE.md referencing AGENTS.md.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing files in the target directory.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview planned files without modifying the filesystem.",
    )
    return parser.parse_args(argv)


def main(argv: List[str]) -> int:
    args = parse_args(argv)
    target_root = args.target.expanduser().resolve()
    profile_cfg = TASK_PROFILES[args.profile]

    raw_name = args.name.strip() or target_root.name
    project_name = validate_slug(raw_name, "project name")
    dataset_id = validate_slug(args.dataset_id, "dataset_id")
    metric = validate_slug(
        args.metric.strip() or str(profile_cfg["default_metric"]),
        "metric",
    )

    if args.modalities.strip():
        modalities = [m.strip() for m in args.modalities.split(",") if m.strip()]
    else:
        modalities = list(profile_cfg["default_modalities"])  # type: ignore[arg-type]
    if not modalities:
        raise ValueError("At least one modality must be provided.")

    stages: List[Tuple[str, str]] = list(profile_cfg["stages"])  # type: ignore[arg-type]
    stage_lines = [f"- `scripts/{folder}/` — {desc}" for folder, desc in stages]
    stage_tree_lines = [f"│   ├── {folder}/" for folder, _ in stages]

    context = {
        "PROJECT_NAME": project_name,
        "TASK_PROFILE": args.profile,
        "DATASET_ID": dataset_id,
        "METRIC": metric,
        "MODALITIES_YAML": "\n".join(f"  - {m}" for m in modalities),
        "MODALITIES_CSV": ", ".join(modalities),
        "SUBMISSION_FORMAT": args.submission_format,
        "STAGE_LIST_MD": "\n".join(stage_lines),
        "STAGE_TREE_MD": "\n".join(stage_tree_lines),
        "CREATED_DATE": dt.date.today().isoformat(),
    }

    planned_files: List[Tuple[Path, str]] = [
        (target_root / ".gitignore", render_template("gitignore.tmpl", context)),
        (target_root / ".env.example", render_template("env.example.tmpl", context)),
        (target_root / "configs" / "common.yaml", render_template("common.yaml.tmpl", context)),
        (
            target_root / "submissions" / "registry.csv",
            render_template("registry.csv.tmpl", context),
        ),
        (
            target_root / "submissions" / "registry_postprocess.csv",
            render_template("registry_postprocess.csv.tmpl", context),
        ),
        (
            target_root / "tools" / "project_utils.py",
            render_template("project_utils.py.tmpl", context),
        ),
        (
            target_root / "tools" / "smoke_test.py",
            render_template("smoke_test.py.tmpl", context),
        ),
        (
            target_root / "tools" / "tests" / "test_core.py",
            render_template("test_core.py.tmpl", context),
        ),
        (target_root / "README.md", render_template("README.md.tmpl", context)),
        (target_root / "handoff.md", render_template("handoff.md.tmpl", context)),
        (target_root / "AGENTS.md", render_template("AGENTS.md.tmpl", context)),
        (target_root / "docs" / "README.md", render_template("docs_readme.md.tmpl", context)),
        (
            target_root / "scripts" / "smoke_test.sh",
            (
                "#!/usr/bin/env bash\n"
                "set -euo pipefail\n"
                'PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"\n'
                'PYTHON="${PYTHON:-python}"\n'
                'export PYTHONPATH="${PROJECT_ROOT}/tools${PYTHONPATH:+:${PYTHONPATH}}"\n'
                'exec "$PYTHON" "${PROJECT_ROOT}/tools/smoke_test.py" "$@"\n'
            ),
        ),
    ]

    if args.with_claude_md:
        planned_files.append(
            (
                target_root / "CLAUDE.md",
                (
                    f"# {project_name}\n\n"
                    "See @AGENTS.md for all repository conventions, split rules, "
                    "and submission registry requirements.\n"
                ),
            )
        )

    keep_dirs = [
        target_root / "models",
        target_root / "reports",
        target_root / "docs" / "rules",
        target_root / "docs" / "report",
    ] + [target_root / "scripts" / folder for folder, _ in stages]

    for folder in keep_dirs:
        planned_files.append((folder / ".gitkeep", ""))

    counts = {"WRITE": 0, "SKIP": 0, "DRYRUN": 0}
    for path, content in planned_files:
        status, written_path = write_output(path, content, force=args.force, dry_run=args.dry_run)
        counts[status] += 1
        rel = written_path.relative_to(target_root)
        print(f"{status:6s} {rel}")

    print(
        f"\nSummary for '{project_name}' ({args.profile}, metric={metric}): "
        f"written={counts['WRITE']}, skipped={counts['SKIP']}, dry_run={counts['DRYRUN']}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except Exception as exc:  # pragma: no cover
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
