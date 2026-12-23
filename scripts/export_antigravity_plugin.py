#!/usr/bin/env python3
"""Export the Hermes ruby-craft-profile distribution as an Antigravity plugin.

Usage:
  python3 scripts/export_antigravity_plugin.py
  python3 scripts/export_antigravity_plugin.py --out dists/antigravity/ruby-craft-workflow
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

import yaml

HERMES_PREFIX = "$HERMES_HOME/profiles/ruby-craft-profile/"
DEFAULT_PLUGIN_NAME = "ruby-craft-workflow"
DEFAULT_OUTPUT_REL = Path("dists") / "antigravity" / DEFAULT_PLUGIN_NAME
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
    """Copy a directory tree, rewriting Hermes path references in Markdown files."""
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


def discover_skills(skills_dir: Path) -> list[str]:
    """Return sorted relative skill directory paths containing SKILL.md."""
    if not skills_dir.is_dir():
        return []
    skills: list[str] = []
    for child in sorted(skills_dir.iterdir()):
        if child.is_dir() and (child / "SKILL.md").is_file():
            skills.append(f"skills/{child.name}")
    return skills


def build_plugin_manifest(
    distribution: dict[str, Any],
    *,
    plugin_name: str,
    skill_paths: list[str],
) -> dict[str, Any]:
    """Build the Antigravity plugin.json manifest."""
    return {
        "$schema": "https://antigravity.google/schemas/v1/plugin.json",
        "name": plugin_name,
        "displayName": "Ruby Craft Workflow",
        "version": str(distribution.get("version", "0.3.0")),
        "description": str(
            distribution.get(
                "description",
                "Design-pattern-first Ruby 3.x+ engineering orchestrator and specialist subagents.",
            )
        ),
        "author": str(distribution.get("author", "b08x")),
        "skills": skill_paths,
    }


def render_orchestrator_agent(
    soul_text: str,
    *,
    plugin_name: str,
    skill_paths: list[str],
    subagent_names: list[str],
) -> str:
    """Translate Hermes SOUL.md into the Antigravity mainAgent markdown file."""
    translated_soul = rewrite_hermes_paths(soul_text).strip()
    skills_block = "\n".join(f"  - ../{path}" for path in skill_paths)
    agents_block = "\n".join(f"  - {name}" for name in subagent_names)

    return f"""---
name: {plugin_name}
description: >-
  Two-workflow Ruby 3.x+ orchestrator: Planning/Brainstorming by default
  (ruby-craft-planner, ruby-craft-devils-advocate, Plannotator gates) and
  explicit opt-in Implementation (ruby-craft-implementer, optional cleaner,
  hardener, and reviewer).
mainAgent: true
subagent: false
skills:
{skills_block}
rules:
  - ../rules/AGENTS.md
agents:
{agents_block}
---

# System Prompt

{translated_soul}

## Antigravity Orchestration Mapping

- **Workflow 1 (Planning / Brainstorming — Default):** Do **NOT** collapse Stand-up, Tree of Thoughts, and `goals/<slug>/` authoring into a single `ruby-craft-planner` call. Orchestrate them as a staged `run_workflow` script (`phase`, `agent`, `pipeline`, `parallel`) per the `run-workflow` skill:
  1. `phase("Stand-up & Brainstorm")`: `ruby-craft-planner` surfaces open questions & `C1..C6` -> `ruby-craft-devils-advocate` critiques, sets ToT eligibility checks, and prunes to top 2–3 branches.
  2. `phase("Tree of Thoughts")`: `parallel(...)` fans out `ruby-craft-planner` per retained branch to expand slices/patterns -> `ruby-craft-devils-advocate` scores 1–5 and selects/synthesizes the winner.
  3. `phase("Goal Package Authoring")`: `ruby-craft-planner` writes `goals/<slug>/` (`interview.json`, `facts-review.json`, `facts.md`, `goal.md`, `plan.md`, `tasks/index.md`, `tasks/NNN-*.md`) -> `ruby-craft-devils-advocate` reviews `plan.md` + `tasks/index.md`.
  4. **Orchestrator Gates:** Run blocking `plannotator` CLI gates (`interview` -> `facts` -> `plan` -> `brief-index`) directly in the main orchestrator, then stop at the planning boundary.
- **Workflow 2 (Implementation — Explicit Opt-In Only):** Dispatch specialists via `invoke_subagent` using `TypeName`:
  - `ruby-craft-implementer` (default)
  - `ruby-craft-cleaner` (optional, on-demand only)
  - `ruby-craft-hardener` (optional, on-demand only, gated by `scripts/hardener_handoff.py`)
  - `ruby-craft-reviewer` (optional, on-demand read-only audit)
- Replace Hermes `teammate_request_changes` with `send_message` to the active subagent's `conversationId` (or re-invoke with targeted defect feedback).
- Replace Hermes `kanban_complete` with explicit verification of the 5-field fenced JSON report (`references/subagent-report-contract.md`) before reporting completion to the user.
"""


def subagent_tools_for(role: str, toolsets: list[str]) -> list[str]:
    """Return explicit Antigravity tool permissions for a subagent role."""
    if role == "planner":
        return ["read_file", "write_file", "edit_file", "send_message"]
    if role in {"devils-advocate", "reviewer"} or toolsets == ["todo"]:
        return ["read_file", "send_message"]
    return ["read_file", "write_file", "edit_file", "run_command", "send_message"]


def render_subagent(
    role: str,
    spec: dict[str, Any],
    *,
    agent_name: str,
) -> str:
    """Translate one Hermes teammate definition into an Antigravity subagent file."""
    description = str(spec.get("description", f"Ruby Craft {role} specialist")).strip()
    instructions = rewrite_hermes_paths(str(spec.get("instructions", ""))).strip()
    toolsets = spec.get("toolsets", [])

    extra_rules = ""
    if role == "devils-advocate":
        extra_rules = (
            "\n## Agent Rules\n\n"
            "- **Read-only planning critic:** Do NOT edit files, run terminal commands, or use web tools.\n"
            "- Prune and score Tree-of-Thoughts branches and return `APPROVE` or `REQUEST_CHANGES`.\n"
        )
    elif role == "planner":
        extra_rules = (
            "\n## Agent Rules\n\n"
            "- **Planning write boundary:** Write ONLY under `goals/<slug>/`; NEVER edit production or test files.\n"
            "- Never invoke `plannotator` directly; the orchestrator owns all Plannotator CLI gates.\n"
        )
    elif role == "reviewer" or toolsets == ["todo"]:
        extra_rules = (
            "\n## Agent Rules\n\n"
            "- **Read-only gatekeeper:** Do NOT edit files, run terminal commands, or use web tools.\n"
            "- Audit only the supplied JSON reports and return `APPROVE` or `REQUEST_CHANGES`.\n"
        )
    elif role == "hardener":
        extra_rules = (
            "\n## Agent Rules\n\n"
            "- **Write boundary:** Edit test files under `spec/` or `test/` only; NEVER modify production code.\n"
            "- Run mutation/lint/audit commands inside `python3 scripts/hardener_handoff.py run --repo <repo> -- <cmd>`.\n"
        )

    tools = subagent_tools_for(role, toolsets)
    tools_block = "\n".join(f"  - {t}" for t in tools)

    return f"""---
name: {agent_name}
description: >-
  {description}
mainAgent: false
subagent: true
tools:
{tools_block}
rules:
  - ../rules/AGENTS.md
---

# System Prompt

{instructions}
{extra_rules}"""


def render_pipeline_command(plugin_name: str) -> str:
    """Generate the Antigravity slash-command workflow entry point."""
    return f"""---
name: ruby-craft-pipeline
description: >-
  Two-workflow Ruby 3.x+ pipeline: Planning/Brainstorming by default
  (ruby-craft-planner, ruby-craft-devils-advocate, Plannotator gates) and
  explicit opt-in Implementation (ruby-craft-implementer, optional cleaner,
  hardener, and reviewer).
triggers:
  - feature_request
  - architecture_change
---

# Ruby Craft Pipeline

Coordinate Ruby 3.x+ work through `{plugin_name}` across two strictly separated workflows:

## Workflow 1: Planning / Brainstorming (Default)

Always start here unless the user explicitly asks to implement.

### standup & tree-of-thoughts (staged via `run_workflow`)
- **Orchestrator:** `{plugin_name}` using `run_workflow` (`phase`, `agent`, `pipeline`, `parallel`)
- **Stage 1 (Stand-up & Brainstorm):** `ruby-craft-planner` proposes open questions & `C1..C6`; `ruby-craft-devils-advocate` critiques, sets ToT eligibility checks, and prunes to top 2–3 branches.
- **Stage 2 (Tree of Thoughts):** `parallel(...)` fans out `ruby-craft-planner` per retained branch; `ruby-craft-devils-advocate` scores 1–5 and selects/synthesizes the winning strategy.
- **Stage 3 (Goal Package Authoring):** `ruby-craft-planner` writes `goals/<slug>/` (`skills/goal-setup/SKILL.md`, `skills/task-briefs/SKILL.md`); `ruby-craft-devils-advocate` reviews `plan.md` + `tasks/index.md`.

### plannotator-gates
- **Agent:** `{plugin_name}` (orchestrator-only)
- Run blocking `plannotator` CLI gates (`interview` -> `facts` -> `plan` -> `brief-index`) per `skills/plannotator-gates/SKILL.md`. Stop at the planning boundary until the user explicitly requests implementation.

## Workflow 2: Implementation (Explicit Opt-In Only)

### scope
- **Agent:** `{plugin_name}`
- Consult `skills/ruby-design-patterns/SKILL.md` and select **1–2** relevant pattern cards from `references/design-patterns/<pattern>.md`.

### implement (default)
- **Agent:** `ruby-craft-implementer`
- **Outputs:** `status`, `summary`, `artifacts`, `findings`, `risks`
- Implement the scoped feature and tests using only the 1–2 selected design-pattern cards.

### clean (optional, on-demand)
- **Agent:** `ruby-craft-cleaner`
- **Depends on:** `implement`
- Refactor passing code for OOD/TRUE clarity, breadth-first stepdown ordering, and measured performance checks (`>=10-20%` gain).

### harden (optional, on-demand)
- **Agent:** `ruby-craft-hardener`
- **Depends on:** `implement`
- Run `python3 scripts/hardener_handoff.py route IMPLEMENT.json [CLEAN.json]`, then execute inside `python3 scripts/hardener_handoff.py run --repo <repo> -- <cmd>`.

### review (optional, on-demand)
- **Agent:** `ruby-craft-reviewer`
- Read-only audit of the supplied JSON reports returning `APPROVE` or `REQUEST_CHANGES`.
"""


def render_rules_agents_md() -> str:
    """Generate consolidated plugin rules/AGENTS.md."""
    return """# Ruby Craft Workflow Rules

1. **Planning by Default & Strict Boundary:** Always start in the Planning / Brainstorming workflow (`ruby-craft-planner` + `ruby-craft-devils-advocate` + orchestrator `plannotator` CLI gates) unless the user explicitly asks to implement. `ruby-craft-planner` writes only under `goals/<slug>/`; `ruby-craft-devils-advocate` is strictly read-only.
2. **Optional Hardener & Cleaner Policy:** In the Implementation workflow, the default runs `ruby-craft-implementer` alone. Do **not** auto-dispatch `ruby-craft-cleaner`, `ruby-craft-hardener`, or `ruby-craft-reviewer` unless explicitly requested by the user.
3. **Design-Pattern Scoping:** Never bulk-load `references/design-patterns/`. Select 1–2 relevant `<pattern>.md` cards during task scoping and pass only those paths to `ruby-craft-implementer`.
4. **5-Field Report Contract:** Every specialist must end its response with the fenced JSON block defined in `references/subagent-report-contract.md` (`status`, `summary`, `artifacts`, `findings`, `risks`) using repo-relative POSIX paths.
5. **Hardener Write Boundary:** Before invoking `ruby-craft-hardener`, route `IMPLEMENT.json` (and `CLEAN.json` if run) via `python3 scripts/hardener_handoff.py route`, and execute all hardener commands inside `python3 scripts/hardener_handoff.py run --repo <repo> -- <cmd>` (Linux `bwrap`, fail-closed).
6. **Reviewer Isolation:** `ruby-craft-reviewer` and `ruby-craft-devils-advocate` are strictly read-only and must never edit files or execute terminal/web tools.
"""


def export_plugin(
    source_dir: Path,
    output_dir: Path,
    *,
    plugin_name: str = DEFAULT_PLUGIN_NAME,
) -> Path:
    """Convert the Hermes profile at source_dir into an Antigravity plugin at output_dir."""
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

    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Copy and rewrite skills/ and references/
    copy_and_rewrite_tree(source_dir / "skills", output_dir / "skills")
    copy_and_rewrite_tree(source_dir / "references", output_dir / "references")

    # Copy hardener_handoff.py
    handoff_src = source_dir / "scripts" / "hardener_handoff.py"
    if not handoff_src.is_file():
        raise ExportError(f"Missing required script: {handoff_src}")
    (output_dir / "scripts").mkdir(parents=True, exist_ok=True)
    shutil.copy2(handoff_src, output_dir / "scripts" / "hardener_handoff.py")

    # Rules
    (output_dir / "rules").mkdir(parents=True, exist_ok=True)
    (output_dir / "rules" / "AGENTS.md").write_text(render_rules_agents_md(), encoding="utf-8")

    # Pipeline workflow skill (invocable via /ruby-craft-pipeline)
    pipeline_skill_dir = output_dir / "skills" / "ruby-craft-pipeline"
    pipeline_skill_dir.mkdir(parents=True, exist_ok=True)
    (pipeline_skill_dir / "SKILL.md").write_text(
        render_pipeline_command(plugin_name), encoding="utf-8"
    )

    # Agents
    (output_dir / "agents").mkdir(parents=True, exist_ok=True)
    skill_paths = discover_skills(output_dir / "skills")
    subagent_names = [f"ruby-craft-{role}" for role in ROLE_ORDER]

    orchestrator_path = output_dir / "agents" / f"{plugin_name}.md"
    orchestrator_path.write_text(
        render_orchestrator_agent(
            soul_text,
            plugin_name=plugin_name,
            skill_paths=skill_paths,
            subagent_names=subagent_names,
        ),
        encoding="utf-8",
    )

    for role in ROLE_ORDER:
        agent_name = f"ruby-craft-{role}"
        agent_file = output_dir / "agents" / f"{agent_name}.md"
        agent_file.write_text(
            render_subagent(role, teammates[role], agent_name=agent_name),
            encoding="utf-8",
        )

    # Manifest
    manifest = build_plugin_manifest(
        distribution,
        plugin_name=plugin_name,
        skill_paths=skill_paths,
    )
    (output_dir / "plugin.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    return output_dir


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    default_source = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Export Hermes ruby-craft-profile to an Antigravity plugin."
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=default_source,
        help="Path to Hermes profile repository (default: repo root)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help=f"Output plugin directory (default: <source>/{DEFAULT_OUTPUT_REL})",
    )
    parser.add_argument(
        "--plugin-name",
        default=DEFAULT_PLUGIN_NAME,
        help=f"Antigravity plugin name (default: {DEFAULT_PLUGIN_NAME})",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    source_dir = args.source.resolve()
    output_dir = (
        args.out.resolve()
        if args.out is not None
        else (source_dir / "dists" / "antigravity" / args.plugin_name).resolve()
    )
    try:
        exported = export_plugin(source_dir, output_dir, plugin_name=args.plugin_name)
    except ExportError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(str(exported))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
