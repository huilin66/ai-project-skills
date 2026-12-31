#!/usr/bin/env python3
"""Cross-platform installer for ai-project-skills across agent harnesses."""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path
from typing import Dict, List

REPO_ROOT = Path(__file__).resolve().parent
SKILLS_ROOT = REPO_ROOT / "skills"


def harness_targets() -> Dict[str, Path]:
    home = Path.home()
    return {
        "antigravity": home / ".gemini" / "config" / "skills",
        "claude": home / ".claude" / "skills",
        "codex": home / ".codex" / "skills",
        "cursor": home / ".cursor" / "skills",
        "opencode": home / ".config" / "opencode" / "skills",
        "agents": home / ".agents" / "skills",
    }


def discover_skills() -> List[Path]:
    if not SKILLS_ROOT.is_dir():
        return []
    return sorted(
        path for path in SKILLS_ROOT.iterdir() if path.is_dir() and (path / "SKILL.md").is_file()
    )


def remove_existing(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def install_skill(src: Path, dst_root: Path, mode: str, force: bool, dry_run: bool) -> str:
    dst = dst_root / src.name
    if dst.exists() or dst.is_symlink():
        if not force:
            return f"SKIP   {dst} (already exists; pass --force to replace)"
        if not dry_run:
            remove_existing(dst)

    if dry_run:
        return f"DRYRUN {mode.upper():7s} {src} -> {dst}"

    dst_root.mkdir(parents=True, exist_ok=True)
    if mode == "symlink":
        try:
            os.symlink(src, dst, target_is_directory=True)
            return f"LINKED {dst} -> {src}"
        except OSError as exc:
            raise RuntimeError(
                f"Failed to create symlink {dst} -> {src}: {exc}. "
                "On Windows without Developer Mode/Admin privileges, use --mode copy."
            ) from exc

    shutil.copytree(
        src,
        dst,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache"),
    )
    return f"COPIED {src} -> {dst}"


def parse_args(argv: List[str]) -> argparse.Namespace:
    targets = harness_targets()
    parser = argparse.ArgumentParser(
        description="Install skills from this repository into one or more agent harnesses."
    )
    parser.add_argument(
        "--target",
        default="",
        help=(
            "Comma-separated harness targets: "
            + ", ".join(sorted(targets.keys()))
            + ", or 'all'."
        ),
    )
    parser.add_argument(
        "--project",
        type=Path,
        default=None,
        help="Install into a workspace-local <project>/.agents/skills/ directory.",
    )
    parser.add_argument(
        "--skill",
        default="",
        help="Optional comma-separated subset of skill names to install (default: all).",
    )
    parser.add_argument(
        "--mode",
        choices=("copy", "symlink"),
        default="copy",
        help="Installation mode (default: copy, which works everywhere including Windows).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing installed skill directories.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show planned actions without modifying the filesystem.",
    )
    return parser.parse_args(argv)


def main(argv: List[str]) -> int:
    args = parse_args(argv)
    targets_map = harness_targets()

    dest_roots: List[Path] = []
    if args.target:
        requested = [item.strip().lower() for item in args.target.split(",") if item.strip()]
        if "all" in requested:
            dest_roots.extend(targets_map.values())
        else:
            for item in requested:
                if item not in targets_map:
                    print(
                        f"Unknown target '{item}'. Valid options: {', '.join(sorted(targets_map))}, all",
                        file=sys.stderr,
                    )
                    return 2
                dest_roots.append(targets_map[item])

    if args.project is not None:
        dest_roots.append(args.project.expanduser().resolve() / ".agents" / "skills")

    if not dest_roots:
        print("Specify at least one --target or --project. Use --help for options.", file=sys.stderr)
        return 2

    skills = discover_skills()
    if args.skill:
        wanted = {item.strip() for item in args.skill.split(",") if item.strip()}
        skills = [skill for skill in skills if skill.name in wanted]
        missing = wanted - {skill.name for skill in skills}
        if missing:
            print(f"Unknown skill(s): {', '.join(sorted(missing))}", file=sys.stderr)
            return 2

    if not skills:
        print(f"No skills found under {SKILLS_ROOT}", file=sys.stderr)
        return 1

    for dst_root in dest_roots:
        for skill in skills:
            print(install_skill(skill, dst_root, args.mode, args.force, args.dry_run))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
