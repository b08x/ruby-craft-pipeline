#!/usr/bin/env python3
"""Shared export core for the Hermes ruby-craft-profile plugin exporters.

Extracts the verbatim-duplicated logic that both
``scripts/export_antigravity_plugin.py`` and
``scripts/export_mistral_vibe_plugin.py`` previously inlined:

* ``HERMES_PREFIX`` / ``rewrite_hermes_paths``
* ``load_yaml``
* ``copy_and_rewrite_tree``
* ``ROLE_ORDER``
* ``ExportError``
* ``validate_profile`` — validate teammates + SOUL.md, load distribution
* ``prepare_output_dir`` — clean + recreate the output directory
* ``copy_profile_assets`` — copy skills/, references/, hardener_handoff.py

Each exporter imports from here instead of re-implementing, so the shared
core has a single call site per exporter and is unit-testable in isolation.
"""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import yaml

HERMES_PREFIX = "$HERMES_HOME/profiles/ruby-craft-profile/"
ROLE_ORDER = ("planner", "devils-advocate", "implementer", "cleaner", "hardener", "reviewer")


class ExportError(RuntimeError):
    """Fail-closed error for invalid source distribution or export issues."""


def rewrite_hermes_paths(text: str) -> str:
    """Rewrite Hermes profile-absolute paths to plugin-relative paths."""
    return text.replace(HERMES_PREFIX, "")


def load_yaml(path: Path) -> dict[str, Any]:
    """Load a YAML mapping from disk, failing closed on missing or invalid data."""
    if not path.is_file():
        raise ExportError(f"Missing required YAML file: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ExportError(f"Expected YAML mapping in {path}")
    return data


def copy_and_rewrite_tree(src_dir: Path, dst_dir: Path) -> None:
    """Copy a directory tree, rewriting Hermes path references in text config/doc files."""
    if not src_dir.is_dir():
        raise ExportError(f"Missing required directory: {src_dir}")
    for src_path in sorted(src_dir.rglob("*")):
        if "__pycache__" in src_path.parts:
            continue
        rel = src_path.relative_to(src_dir)
        dst_path = dst_dir / rel
        if src_path.is_dir():
            dst_path.mkdir(parents=True, exist_ok=True)
            continue
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        if src_path.suffix in {".md", ".yaml", ".yml"}:
            content = rewrite_hermes_paths(src_path.read_text(encoding="utf-8"))
            dst_path.write_text(content, encoding="utf-8")
        else:
            shutil.copy2(src_path, dst_path)


def validate_profile(source_dir: Path) -> dict[str, Any]:
    """Validate the source profile and load distribution, teammates, and SOUL.md.

    Returns a dict with keys ``distribution``, ``teammates``, ``soul_text``.
    Raises ``ExportError`` fail-closed on any validation failure.
    """
    distribution = load_yaml(source_dir / "distribution.yaml")
    teammates_doc = load_yaml(source_dir / "teammates.yaml")
    teammates = teammates_doc.get("teammates")
    if not isinstance(teammates, dict):
        raise ExportError("teammates.yaml must contain a 'teammates' mapping")
    for role in ROLE_ORDER:
        if role not in teammates:
            raise ExportError(f"teammates.yaml missing required teammate: {role}")
    soul_path = source_dir / "SOUL.md"
    if not soul_path.is_file():
        raise ExportError(f"Missing required SOUL.md at {soul_path}")
    soul_text = soul_path.read_text(encoding="utf-8")
    return {"distribution": distribution, "teammates": teammates, "soul_text": soul_text}


def prepare_output_dir(output_dir: Path) -> None:
    """Clean and recreate the output directory."""
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)


def copy_profile_assets(source_dir: Path, output_dir: Path) -> None:
    """Copy skills/, references/, and hardener_handoff.py into the output dir."""
    copy_and_rewrite_tree(source_dir / "skills", output_dir / "skills")
    copy_and_rewrite_tree(source_dir / "references", output_dir / "references")

    handoff_src = source_dir / "scripts" / "hardener_handoff.py"
    if not handoff_src.is_file():
        raise ExportError(f"Missing required script: {handoff_src}")
    (output_dir / "scripts").mkdir(parents=True, exist_ok=True)
    shutil.copy2(handoff_src, output_dir / "scripts" / "hardener_handoff.py")
