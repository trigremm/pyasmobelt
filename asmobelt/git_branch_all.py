# git_branch_all.py
import argparse
import subprocess
import sys
from pathlib import Path

from ._git_common import DEFAULT_EXCLUDES
from ._git_common import _find_git_repos

DEFAULT_BASE_BRANCHES = ("master", "main", "dev", "prod")


def _current_branch(repo: Path) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "--abbrev-ref", "HEAD"],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return "(error)"
    branch = result.stdout.strip()
    if branch == "HEAD":
        return "(detached)"
    return branch or "(unknown)"


def _run(description: str, *, only_off: bool) -> int:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("-d", "--dir", default=".", help="Root directory to scan (default: current dir).")
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        help="Extra directory name to skip. Can be passed multiple times.",
    )
    if only_off:
        parser.add_argument(
            "--base",
            action="append",
            default=[],
            help=f"Extra branch to treat as a base one (repeatable; {'/'.join(DEFAULT_BASE_BRANCHES)} always are).",
        )
    args = parser.parse_args()

    root = Path(args.dir).resolve()
    if not root.is_dir():
        print(f"Error: {root} is not a directory", file=sys.stderr)
        return 1

    excludes = DEFAULT_EXCLUDES | set(args.exclude)
    repos = _find_git_repos(root, excludes)

    if not repos:
        print(f"No git repositories found under {root}")
        return 0

    rows: list[tuple[str, str]] = []
    for repo in repos:
        rel = repo.relative_to(root) if repo != root else Path(".")
        rows.append((str(rel), _current_branch(repo)))

    if only_off:
        # Detached HEADs and unreadable repos stay in: they are not on a base branch either.
        base = set(DEFAULT_BASE_BRANCHES) | set(args.base)
        rows = [(rel, branch) for rel, branch in rows if branch not in base]

    if rows:
        width = max(len(rel) for rel, _ in rows)
        for rel, branch in rows:
            print(f"{rel.ljust(width)}  {branch}")
        print()

    if only_off:
        print(f"Done. {len(rows)} of {len(repos)} repos off {'/'.join(sorted(base))}.")
    else:
        print(f"Done. {len(repos)} repos.")
    return 0


def main() -> int:
    return _run("Find every .git repo under a path and show its current branch.", only_off=False)


def off_main() -> int:
    return _run(
        "Find every .git repo under a path and show only those not on a base branch "
        f"({'/'.join(DEFAULT_BASE_BRANCHES)}), with their actual branch.",
        only_off=True,
    )
