#!/usr/bin/env python3
"""Export the Hermes ruby-craft-profile distribution as an Antigravity plugin.

Usage:
  python3 scripts/export_antigravity_plugin.py
  python3 scripts/export_antigravity_plugin.py --out dists/antigravity/ruby-craft-workflow

Shared profile validation, output-dir preparation, and asset copying live in
``scripts.plugin_core`` and are imported here rather than re-implemented.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml

from plugin_core import (
    ExportError,
    ROLE_ORDER,
    rewrite_hermes_paths,
    validate_profile,
)

DEFAULT_PLUGIN_NAME = "ruby-craft-workflow"
DEFAULT_OUTPUT_REL = Path("dists") / "antigravity" / DEFAULT_PLUGIN_NAME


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
    shared = ["read_file", "run_command", "search_web", "call_mcp_tool", "send_message"]
    if role == "planner":
        return ["read_file", "write_file", "edit_file", "run_command", "search_web", "call_mcp_tool", "send_message"]
    if role in {"devils-advocate", "reviewer"}:
        return shared
    return ["read_file", "write_file", "edit_file", "run_command", "search_web", "call_mcp_tool", "send_message"]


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
            "- **Read-only planning critic:** Do NOT write or edit files, or run mutating terminal commands.\n"
            "- Allowed: read-only shell inspection via `run_command`, `context7` MCP, and web search/fetch (`search_web`).\n"
            "- Do NOT invoke `codebase-memory-mcp`.\n"
            "- Prune and score Tree-of-Thoughts branches and return `APPROVE` or `REQUEST_CHANGES`.\n"
        )
    elif role == "planner":
        extra_rules = (
            "\n## Agent Rules\n\n"
            "- **Planning write boundary:** Write/edit ONLY under `goals/<slug>/`; NEVER edit production or test files.\n"
            "- Allowed: read-only shell inspection via `run_command`, `context7` MCP, `codebase-memory-mcp`, and web search/fetch (`search_web`).\n"
            "- Never invoke `plannotator` directly; the orchestrator owns all Plannotator CLI gates.\n"
        )
    elif role == "reviewer":
        extra_rules = (
            "\n## Agent Rules\n\n"
            "- **Read-only gatekeeper:** Do NOT write or edit files, or run mutating terminal commands.\n"
            "- Allowed: read-only shell inspection via `run_command`, `context7` MCP, and web search/fetch (`search_web`).\n"
            "- Do NOT invoke `codebase-memory-mcp`.\n"
            "- Audit only the supplied JSON reports and return `APPROVE` or `REQUEST_CHANGES`.\n"
        )
    elif role == "implementer":
        extra_rules = (
            "\n## Agent Rules\n\n"
            "- Allowed MCP/web: `context7` MCP, `codebase-memory-mcp`, and web search/fetch (`search_web`).\n"
        )
    elif role == "hardener":
        extra_rules = (
            "\n## Agent Rules\n\n"
            "- **Write boundary:** Edit test files under `spec/` or `test/` only; NEVER modify production code.\n"
            "- Allowed MCP/web: `context7` MCP and web search/fetch (`search_web`). Do NOT invoke `codebase-memory-mcp`.\n"
            "- Run mutation/lint/audit commands inside `python3 scripts/hardener_handoff.py run --repo <repo> -- <cmd>`.\n"
        )
    elif role == "cleaner":
        extra_rules = (
            "\n## Agent Rules\n\n"
            "- Allowed MCP/web: `context7` MCP and web search/fetch (`search_web`). Do NOT invoke `codebase-memory-mcp`.\n"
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
6. **Reviewer & Critic Isolation:** `ruby-craft-reviewer` and `ruby-craft-devils-advocate` are strictly read-only for files (no `write_file`/`edit_file` and no mutating shell commands), while having access to read-only shell inspection, `context7` MCP, and web search/fetch.
7. **Shared MCP & Tool Policy:** Every agent has access to `context7` MCP, web search/fetch, and bash/shell (read-only for `planner`, `devils-advocate`, and `reviewer`). Only the orchestrator, `ruby-craft-planner`, and `ruby-craft-implementer` use `codebase-memory-mcp`. Any agent with `write_file` access also has `edit_file`/`edit` access.
"""


def export_plugin(
    source_dir: Path,
    output_dir: Path,
    *,
    plugin_name: str = DEFAULT_PLUGIN_NAME,
) -> Path:
    """Convert the Hermes profile at source_dir into an Antigravity plugin at output_dir."""
    # Stage 1: validate source profile (teammates.yaml + SOUL.md + distribution.yaml)
    ctx = validate_profile(source_dir)
    soul_text = ctx["soul_text"]
    teammates = ctx["teammates"]
    distribution = ctx["distribution"]

    # Stage 2: clean + recreate the output directory
    from plugin_core import prepare_output_dir as _prepare_output_dir

    _prepare_output_dir(output_dir)

    # Stage 3: copy skills/, references/, hardener_handoff.py
    from plugin_core import copy_profile_assets as _copy_profile_assets

    _copy_profile_assets(source_dir, output_dir)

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
