#!/usr/bin/env python3
"""Cross-platform AI/ML research repository scaffold generator (stdlib only)."""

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

RESEARCH_PROFILES: Dict[str, Dict[str, object]] = {
    "algorithm": {
        "default_vendor_dir": "models",
        "script_dirs": ["train", "eval"],
        "extra_dirs": ["docs/paper"],
        "milestones": [
            "1. **Setup & Data Audit**: Verify dataset schema in `DATA.md` and lock evaluation split.",
            "2. **Baseline Reproduction**: Implement/integrate baseline under `models/` and log in `docs/experiments.csv`.",
            "3. **Method & Ablations**: Run controlled hypotheses, store outputs under `outputs/<exp_id>/`.",
            "4. **Paper & Demo**: Export figures/tables to `docs/paper/` and minimal runnable examples to `demo/`.",
        ],
    },
    "pipeline": {
        "default_vendor_dir": "third_party",
        "script_dirs": ["ingest", "process"],
        "extra_dirs": ["docs/reports"],
        "milestones": [
            "1. **Data Contract**: Document raw/processed schemas and edge cases in `DATA.md`.",
            "2. **Modular Stages**: Implement testable processing stages under `tools/` wired via `pipeline.py`.",
            "3. **Validation & QA**: Add regression tests under `tests/` and sample checks under `demo/`.",
            "4. **Delivery**: Summarize pipeline outputs and metrics in `docs/reports/`.",
        ],
    },
    "prototype": {
        "default_vendor_dir": "third_party",
        "script_dirs": ["dev", "eval"],
        "extra_dirs": ["backend", "docs/reports"],
        "milestones": [
            "1. **Core Pipeline**: Build and test offline inference/processing via `pipeline.py` and `tools/`.",
            "2. **Service / UI Prototype**: Wire interactive backend and `app.py` entrypoint with sample `demo/` assets.",
            "3. **Evaluation**: Benchmark latency/quality and record runs in `docs/experiments.csv`.",
            "4. **Handoff & Docs**: Keep `README.md`, `PLAN.md`, and `handoff.md` synchronized.",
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
        description="Initialize a standardized AI/ML research or prototype repository."
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=Path.cwd(),
        help="Target directory for the research repository (default: current directory).",
    )
    parser.add_argument(
        "--name",
        default="",
        help="Short project name (default: target directory name).",
    )
    parser.add_argument(
        "--profile",
        choices=sorted(RESEARCH_PROFILES.keys()),
        default="algorithm",
        help="Research project profile (default: algorithm).",
    )
    parser.add_argument(
        "--python-version",
        default="3.10",
        help="Minimum Python version for pyproject.toml (default: 3.10).",
    )
    parser.add_argument(
        "--vendor-dir",
        choices=("models", "third_party"),
        default="",
        help="Directory for upstream Git submodules (default depends on --profile).",
    )
    parser.add_argument(
        "--no-data-doc",
        action="store_true",
        help="Skip generating DATA.md.",
    )
    parser.add_argument(
        "--with-paper-dir",
        action="store_true",
        help="Ensure docs/paper/ is created even for non-algorithm profiles.",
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
    profile_cfg = RESEARCH_PROFILES[args.profile]

    raw_name = args.name.strip() or target_root.name
    project_name = validate_slug(raw_name, "project name")
    package_name = re.sub(r"[^A-Za-z0-9_-]+", "-", project_name).lower()
    vendor_dir = args.vendor_dir or str(profile_cfg["default_vendor_dir"])
    milestones = "\n".join(profile_cfg["milestones"])  # type: ignore[arg-type]

    context = {
        "PROJECT_NAME": project_name,
        "PACKAGE_NAME": package_name,
        "RESEARCH_PROFILE": args.profile,
        "PYTHON_VERSION": args.python_version.strip(),
        "VENDOR_DIR": vendor_dir,
        "MILESTONES_MD": milestones,
        "CREATED_DATE": dt.date.today().isoformat(),
    }

    planned_files: List[Tuple[Path, str]] = [
        (target_root / ".gitignore", render_template("gitignore.tmpl", context)),
        (target_root / ".env.example", render_template("env.example.tmpl", context)),
        (target_root / "pyproject.toml", render_template("pyproject.toml.tmpl", context)),
        (target_root / "configs" / "default.yaml", render_template("default.yaml.tmpl", context)),
        (
            target_root / "docs" / "experiments.csv",
            render_template("experiments.csv.tmpl", context),
        ),
        (target_root / "README.md", render_template("README.md.tmpl", context)),
        (target_root / "PLAN.md", render_template("PLAN.md.tmpl", context)),
        (target_root / "handoff.md", render_template("handoff.md.tmpl", context)),
        (target_root / "AGENTS.md", render_template("AGENTS.md.tmpl", context)),
        (
            target_root / "tools" / "project_utils.py",
            render_template("project_utils.py.tmpl", context),
        ),
        (target_root / "tests" / "test_core.py", render_template("test_core.py.tmpl", context)),
    ]

    if not args.no_data_doc:
        planned_files.append((target_root / "DATA.md", render_template("DATA.md.tmpl", context)))

    if args.profile in ("pipeline", "prototype"):
        planned_files.append(
            (
                target_root / "pipeline.py",
                (
                    f'"""Main processing pipeline entry point for {project_name}."""\n\n'
                    "from __future__ import annotations\n\n"
                    "def main() -> int:\n"
                    f'    print("[{project_name}] Pipeline entry point ready.")\n'
                    "    return 0\n\n"
                    'if __name__ == "__main__":\n'
                    "    raise SystemExit(main())\n"
                ),
            )
        )

    if args.profile == "prototype":
        planned_files.append(
            (
                target_root / "app.py",
                (
                    f'"""Interactive prototype entry point for {project_name}."""\n\n'
                    "from __future__ import annotations\n\n"
                    "def main() -> int:\n"
                    f'    print("[{project_name}] Prototype app entry point ready.")\n'
                    "    return 0\n\n"
                    'if __name__ == "__main__":\n'
                    "    raise SystemExit(main())\n"
                ),
            )
        )

    if args.with_claude_md:
        planned_files.append(
            (
                target_root / "CLAUDE.md",
                (
                    f"# {project_name}\n\n"
                    "See @AGENTS.md for all repository conventions, directory naming rules, "
                    "and experiment logging guidelines.\n"
                ),
            )
        )

    keep_dirs = [
        target_root / vendor_dir,
        target_root / "demo",
    ]
    for subdir in profile_cfg["script_dirs"]:  # type: ignore[attr-defined]
        keep_dirs.append(target_root / "scripts" / str(subdir))
    for extra in profile_cfg["extra_dirs"]:  # type: ignore[attr-defined]
        keep_dirs.append(target_root / str(extra))
    if args.with_paper_dir:
        keep_dirs.append(target_root / "docs" / "paper")

    seen_dirs = set()
    for folder in keep_dirs:
        if folder not in seen_dirs:
            seen_dirs.add(folder)
            planned_files.append((folder / ".gitkeep", ""))

    counts = {"WRITE": 0, "SKIP": 0, "DRYRUN": 0}
    for path, content in planned_files:
        status, written_path = write_output(path, content, force=args.force, dry_run=args.dry_run)
        counts[status] += 1
        rel = written_path.relative_to(target_root)
        print(f"{status:6s} {rel}")

    print(
        f"\nSummary for '{project_name}' (profile={args.profile}, vendor={vendor_dir}): "
        f"written={counts['WRITE']}, skipped={counts['SKIP']}, dry_run={counts['DRYRUN']}"
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except Exception as exc:  # pragma: no cover
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
