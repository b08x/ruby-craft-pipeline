#!/usr/bin/env python3
"""Deterministic hardener handoff router and Bubblewrap write-boundary wrapper.
Usage:
python3 scripts/hardener_handoff.py route IMPLEMENT.json CLEAN.json
python3 scripts/hardener_handoff.py run --repo /path/to/target -- <HARDENER_COMMAND...>
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import stat
import subprocess
import sys
from pathlib import Path, PurePosixPath

PRODUCTION_ROOTS = ("lib", "app", "db")
DEFAULT_SPEC_ROOT = "spec"


class HandoffError(RuntimeError):
    """Fail-closed error for routing or sandbox enforcement."""


def validate_repo_relative_path(raw: object, *, source: Path) -> str:
    """Validate a single repo-relative POSIX path; fail closed on any violation."""
    if not isinstance(raw, str) or not raw:
        raise HandoffError(f"{source}: artifact path must be a non-empty string, got {raw!r}")
    if "\x00" in raw:
        raise HandoffError(f"{source}: artifact path contains NUL byte: {raw!r}")
    if "\\" in raw:
        raise HandoffError(f"{source}: backslash separator not allowed: {raw!r}")
    if raw.startswith("/"):
        raise HandoffError(f"{source}: absolute path not allowed: {raw!r}")
    parts = raw.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise HandoffError(
            f"{source}: non-normalized or traversal path not allowed: {raw!r}"
        )

    normalized = PurePosixPath(*parts).as_posix()
    if normalized != raw:
        raise HandoffError(f"{source}: path must be canonical repo-relative POSIX: {raw!r}")
    return normalized


def load_artifacts(report_path: Path) -> list[str]:
    """Load and validate the `artifacts` array from a specialist JSON report."""
    try:
        payload = json.loads(report_path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise HandoffError(f"Unable to read report {report_path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise HandoffError(f"Invalid JSON in {report_path}: {exc}") from exc

    if not isinstance(payload, dict):
        raise HandoffError(f"{report_path}: top-level JSON value must be an object")

    if "artifacts" not in payload:
        raise HandoffError(f"{report_path}: missing required 'artifacts' field")

    artifacts = payload["artifacts"]
    if not isinstance(artifacts, list):
        raise HandoffError(f"{report_path}: 'artifacts' must be a list of strings")

    return [validate_repo_relative_path(item, source=report_path) for item in artifacts]


def route_reports(
    report_paths: list[Path],
    *,
    spec_root: str = DEFAULT_SPEC_ROOT,
) -> dict[str, list[str]]:
    """Union, deduplicate, sort, and classify artifacts into production and spec files."""
    if not report_paths:
        raise HandoffError("At least one report file is required")

    all_paths: set[str] = set()
    for path in report_paths:
        all_paths.update(load_artifacts(path))

    production_files: list[str] = []
    spec_files: list[str] = []

    for rel_path in sorted(all_paths):
        top_level = rel_path.split("/", 1)[0]
        if top_level in PRODUCTION_ROOTS:
            production_files.append(rel_path)
        elif top_level == spec_root:
            spec_files.append(rel_path)
        # Other artifacts (docs, configs, etc.) are intentionally excluded.

    return {
        "production_files": production_files,
        "spec_files": spec_files,
    }


def verify_spec_boundary(repo_dir: Path, spec_root: str) -> tuple[Path, Path]:
    """Resolve repo and verify spec root is a real directory with no hard-linked files."""
    if not repo_dir.exists() or not repo_dir.is_dir():
        raise HandoffError(f"--repo does not exist or is not a directory: {repo_dir}")

    real_repo = repo_dir.resolve(strict=True)
    spec_candidate = real_repo / spec_root

    # Reject a symlinked spec root (lstat, do not follow symlinks).
    try:
        spec_lstat = os.lstat(spec_candidate)
    except FileNotFoundError as exc:
        raise HandoffError(
            f"Writable spec root does not exist: {spec_candidate}"
        ) from exc

    if stat.S_ISLNK(spec_lstat.st_mode):
        raise HandoffError(f"Refusing symlinked spec root: {spec_candidate}")
    if not stat.S_ISDIR(spec_lstat.st_mode):
        raise HandoffError(f"Spec root is not a directory: {spec_candidate}")

    real_spec = spec_candidate.resolve(strict=True)
    if real_spec != real_repo / spec_root:
        raise HandoffError(
            f"Spec root resolves outside expected path: {spec_candidate} -> {real_spec}"
        )

    # Reject hard-linked regular files anywhere under spec/ so writes cannot
    # mutate a file linked into lib/, app/, or db/.
    for dirpath, _dirnames, filenames in os.walk(real_spec, followlinks=False):
        for name in filenames:
            fpath = Path(dirpath) / name
            st = os.lstat(fpath)
            if stat.S_ISREG(st.st_mode) and st.st_nlink > 1:
                raise HandoffError(
                    f"Refusing hard-linked file inside {spec_root}/ "
                    f"(nlink={st.st_nlink}): {fpath}"
                )

    return real_repo, real_spec


def verify_bwrap_available() -> str:
    """Confirm Linux + bwrap + working user namespaces; fail closed otherwise."""
    if platform.system() != "Linux":
        raise HandoffError(
            f"Bubblewrap write-boundary requires Linux (detected {platform.system()}). "
            "Do not retry unsandboxed."
        )

    bwrap = shutil.which("bwrap")
    if not bwrap:
        raise HandoffError(
            "Required sandbox binary 'bwrap' (bubblewrap) not found in PATH. "
            "Do not retry unsandboxed."
        )

    probe = subprocess.run(
        [bwrap, "--unshare-user", "--ro-bind", "/", "/", "--", "/bin/true"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if probe.returncode != 0:
        raise HandoffError(
            "Bubblewrap user-namespace probe failed (missing kernel/unprivileged "
            f"userspace support): {probe.stderr.strip()} or exit {probe.returncode}. "
            "Do not retry unsandboxed."
        )

    return bwrap


def run_sandboxed(
    repo_dir: Path,
    command: list[str],
    *,
    spec_root: str = DEFAULT_SPEC_ROOT,
) -> int:
    """Execute command inside bwrap with / read-only and only repo/<spec_root> writable."""
    if not command:
        raise HandoffError("No hardener command provided after '--'")

    bwrap = verify_bwrap_available()
    real_repo, real_spec = verify_spec_boundary(repo_dir, spec_root)

    bwrap_cmd = [
        bwrap,
        "--unshare-user",
        "--die-with-parent",
        "--ro-bind", "/", "/",
        "--dev", "/dev",
        "--proc", "/proc",
        "--tmpfs", "/tmp",
        "--bind", str(real_spec), str(real_spec),
        "--chdir", str(real_repo),
        "--setenv", "TMPDIR", "/tmp",
        "--",
        *command,
    ]

    result = subprocess.run(bwrap_cmd, check=False)
    return result.returncode


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hardener_handoff.py",
        description="Deterministic hardener artifact router and bwrap write-boundary runner.",
    )
    subparsers = parser.add_subparsers(dest="subcommand", required=True)

    route_parser = subparsers.add_parser(
        "route",
        help="Union, validate, and classify implementer + cleaner JSON reports.",
    )
    route_parser.add_argument(
        "--spec-dir",
        default=DEFAULT_SPEC_ROOT,
        help=f"Top-level spec directory name (default: {DEFAULT_SPEC_ROOT}).",
    )
    route_parser.add_argument(
        "reports",
        nargs="+",
        type=Path,
        help="Specialist JSON report files (e.g. IMPLEMENT.json CLEAN.json).",
    )

    run_parser = subparsers.add_parser(
        "run",
        help="Run a hardener command inside a Linux bwrap sandbox.",
    )
    run_parser.add_argument(
        "--repo",
        required=True,
        type=Path,
        help="Path to the target Ruby repository.",
    )
    run_parser.add_argument(
        "--spec-dir",
        default=DEFAULT_SPEC_ROOT,
        help=f"Top-level writable spec directory inside --repo (default: {DEFAULT_SPEC_ROOT}).",
    )
    run_parser.add_argument(
        "command",
        nargs=argparse.REMAINDER,
        help="Command to execute inside the sandbox (precede with '--').",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.subcommand == "route":
            routed = route_reports(args.reports, spec_root=args.spec_dir)
            print(json.dumps(routed, indent=2))
            return 0

        if args.subcommand == "run":
            cmd = list(args.command)
            if cmd and cmd[0] == "--":
                cmd = cmd[1:]
            return run_sandboxed(args.repo, cmd, spec_root=args.spec_dir)

        raise HandoffError(f"Unknown subcommand: {args.subcommand}")
    except HandoffError as exc:
        print(f"hardener_handoff error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
