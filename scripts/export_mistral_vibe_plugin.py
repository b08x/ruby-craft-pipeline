#!/usr/bin/env python3
"""Export the Hermes ruby-craft-profile distribution as a Mistral Vibe plugin.

Usage:
  python3 scripts/export_mistral_vibe_plugin.py
  python3 scripts/export_mistral_vibe_plugin.py --out dists/mistral-vibe/ruby-craft

Targets the native Agent Plugins 1.0 schema with the `ai.mistral.vibe`
extension verified against `mistralai/mistral-vibe` `vibe/core/plugins/_native.py`.

Shared profile validation, output-dir preparation, and asset copying live in
``scripts.plugin_core`` and are imported here rather than re-implemented.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml

from plugin_core import ExportError, ROLE_ORDER, rewrite_hermes_paths, validate_profile

AGENT_PLUGINS_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
DEFAULT_PLUGIN_NAME = "ruby-craft"
DEFAULT_TOOL_NAMESPACE = "rubyCraft"
DEFAULT_DISPLAY_NAME = "Ruby Craft"
DEFAULT_OUTPUT_REL = Path("dists") / "mistral-vibe" / DEFAULT_PLUGIN_NAME

RESERVED_NAMESPACES = frozenset({
    "agent",
    "agents",
    "collaboration",
    "file_system",
    "process",
    "self",
    "skill",
    "subagent",
    "vibe",
})

PLUGIN_NAME_RE = re.compile(r"^[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?$")
COMPONENT_NAME_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$")
TS_IDENTIFIER_RE = re.compile(r"^[A-Za-z_$][A-Za-z0-9_$]*$")

MAX_DESCRIPTION_LEN = 300
MAX_DISPLAY_NAME_LEN = 100
MAX_INSTRUCTIONS_LEN = 65_536
MAX_KNOWLEDGE_FOLDERS = 100
MAX_KNOWLEDGE_ENTRYPOINT_BYTES = 256 * 1024
MAX_AGENT_BYTES = 64 * 1024

ROLE_TOOL_POLICIES: dict[str, dict[str, Any]] = {
    "planner": {
        "safety": "neutral",
        "enabled_tools": [
            "read_file",
            "write_file",
            "edit",
            "grep",
            "bash",
            "web_search",
            "web_fetch",
            "context7",
            "codebase-memory-mcp",
            "todo",
            "skill",
        ],
        "disabled_tools": ["task"],
        "tools": {
            "bash": {"permission": "ask"},
        },
    },
    "devils-advocate": {
        "safety": "safe",
        "enabled_tools": [
            "read_file",
            "grep",
            "bash",
            "web_search",
            "web_fetch",
            "context7",
            "todo",
            "skill",
        ],
        "disabled_tools": ["write_file", "edit", "task", "codebase-memory-mcp"],
        "tools": {
            "bash": {"permission": "ask"},
        },
    },
    "implementer": {
        "safety": "neutral",
        "enabled_tools": [
            "read_file",
            "write_file",
            "edit",
            "grep",
            "bash",
            "web_search",
            "web_fetch",
            "context7",
            "codebase-memory-mcp",
            "todo",
            "skill",
        ],
        "disabled_tools": ["task"],
        "tools": {
            "bash": {"permission": "ask"},
        },
    },
    "cleaner": {
        "safety": "neutral",
        "enabled_tools": [
            "read_file",
            "write_file",
            "edit",
            "grep",
            "bash",
            "web_search",
            "web_fetch",
            "context7",
            "todo",
            "skill",
        ],
        "disabled_tools": ["task", "codebase-memory-mcp"],
        "tools": {
            "bash": {"permission": "ask"},
        },
    },
    "hardener": {
        "safety": "neutral",
        "enabled_tools": [
            "read_file",
            "write_file",
            "edit",
            "grep",
            "bash",
            "web_search",
            "web_fetch",
            "context7",
            "todo",
            "skill",
        ],
        "disabled_tools": ["task", "codebase-memory-mcp"],
        "tools": {
            "bash": {"permission": "ask"},
        },
    },
    "reviewer": {
        "safety": "safe",
        "enabled_tools": [
            "read_file",
            "grep",
            "bash",
            "web_search",
            "web_fetch",
            "context7",
            "todo",
            "skill",
        ],
        "disabled_tools": ["write_file", "edit", "task", "codebase-memory-mcp"],
        "tools": {
            "bash": {"permission": "ask"},
        },
    },
}


def toml_quote(value: str) -> str:
    """Encode a Python string as a valid TOML basic string."""
    return json.dumps(value, ensure_ascii=False)


def toml_multiline(value: str) -> str:
    """Encode a string as a TOML basic string (single-line JSON-escaped for strict safety)."""
    return json.dumps(value, ensure_ascii=False)


def truncate_text(text: str, limit: int) -> str:
    """Normalize whitespace and truncate text to fit strict schema character limits."""
    normalized = " ".join(text.split())
    if len(normalized) <= limit:
        return normalized
    return normalized[: limit - 3].rstrip() + "..."


def validate_plugin_identity(plugin_name: str, tool_namespace: str) -> None:
    """Validate plugin name and Vibe toolNamespace against Vibe schema rules."""
    if (
        not (1 <= len(plugin_name) <= 64)
        or not PLUGIN_NAME_RE.fullmatch(plugin_name)
        or "--" in plugin_name
        or ".." in plugin_name
    ):
        raise ExportError(f"Invalid Mistral Vibe plugin name: {plugin_name!r}")
    if not TS_IDENTIFIER_RE.fullmatch(tool_namespace):
        raise ExportError(f"Invalid toolNamespace identifier: {tool_namespace!r}")
    if tool_namespace in RESERVED_NAMESPACES:
        raise ExportError(f"Reserved toolNamespace is forbidden: {tool_namespace!r}")


def build_plugin_manifest(
    distribution: dict[str, Any],
    *,
    plugin_name: str,
    tool_namespace: str,
    display_name: str,
) -> dict[str, Any]:
    """Build the strict Agent Plugins 1.0 plugin.json manifest with ai.mistral.vibe."""
    validate_plugin_identity(plugin_name, tool_namespace)
    author_raw = distribution.get("author")
    manifest: dict[str, Any] = {
        "$schema": AGENT_PLUGINS_SCHEMA,
        "name": plugin_name,
        "version": str(distribution.get("version", "0.3.0")),
        "description": str(
            distribution.get(
                "description",
                "Two-workflow Ruby 3.x+ planning and engineering plugin.",
            )
        ),
        "license": str(distribution.get("license", "MIT")),
        "keywords": ["ruby", "design-patterns", "planning", "multi-agent"],
        "extensions": {
            "ai.mistral.vibe": {
                "schemaVersion": 1,
                "displayName": display_name[:MAX_DISPLAY_NAME_LEN],
                "toolNamespace": tool_namespace,
            }
        },
    }
    if isinstance(author_raw, str) and author_raw.strip():
        manifest["author"] = {"name": author_raw.strip()}
    elif isinstance(author_raw, dict):
        allowed = {k: str(v) for k, v in author_raw.items() if k in {"name", "email", "url"} and v}
        if allowed:
            manifest["author"] = allowed
    return manifest


def role_extra_rules(role: str, tool_namespace: str) -> str:
    """Return Vibe-specific role boundary reminders appended to subagent instructions."""
    if role == "devils-advocate":
        return (
            "\n\n## Role Boundaries\n"
            "- **Read-only planning critic:** Do NOT write or edit files, or run mutating terminal commands.\n"
            "- Allowed: read-only `bash` inspection, `context7` MCP, and `web_search`/`web_fetch`.\n"
            "- Prune and score Tree-of-Thoughts branches and return `APPROVE` or `REQUEST_CHANGES`."
        )
    if role == "planner":
        return (
            "\n\n## Role Boundaries\n"
            "- **Planning write boundary:** Write/edit ONLY under `goals/<slug>/`; NEVER edit production or test files.\n"
            "- Allowed: read-only `bash` inspection, `context7` MCP, `codebase-memory-mcp`, and `web_search`/`web_fetch`.\n"
            "- Never invoke `plannotator` directly; the orchestrator owns all Plannotator CLI gates."
        )
    if role == "reviewer":
        return (
            "\n\n## Role Boundaries\n"
            "- **Read-only gatekeeper:** Do NOT write or edit files, or run mutating terminal commands.\n"
            "- Allowed: read-only `bash` inspection, `context7` MCP, and `web_search`/`web_fetch`.\n"
            "- Audit only the supplied JSON reports and return `APPROVE` or `REQUEST_CHANGES`."
        )
    if role == "hardener":
        return (
            "\n\n## Role Boundaries\n"
            "- **Write boundary:** Edit test files under `spec/` or `test/` only; NEVER modify production code.\n"
            "- Allowed: `context7` MCP and `web_search`/`web_fetch`.\n"
            "- Run mutation/lint/audit commands inside `python3 scripts/hardener_handoff.py run --repo <repo> -- <cmd>`.\n"
            f"- Plugin skills are namespaced as `{tool_namespace}:<skill-name>`."
        )
    if role == "implementer":
        return (
            f"\n\n## Vibe Namespace\n"
            f"- Allowed MCP/web: `context7` MCP, `codebase-memory-mcp`, and `web_search`/`web_fetch`.\n"
            f"- Plugin skills are namespaced as `{tool_namespace}:<skill-name>`."
        )
    return (
        f"\n\n## Vibe Namespace\n"
        f"- Allowed MCP/web: `context7` MCP and `web_search`/`web_fetch`.\n"
        f"- Plugin skills are namespaced as `{tool_namespace}:<skill-name>`."
    )


def render_subagent_toml(
    role: str,
    spec: dict[str, Any],
    *,
    tool_namespace: str,
) -> str:
    """Render one schema-valid ai.mistral.vibe/agents/<role>.toml document.

    Uses strict snake_case keys matching `_PluginAgentDocument` in
    `vibe/core/plugins/_native.py`.
    """
    if not COMPONENT_NAME_RE.fullmatch(role):
        raise ExportError(f"Agent filename stem must be lowercase kebab-case: {role!r}")

    policy = ROLE_TOOL_POLICIES[role]
    display_name = truncate_text(f"Ruby Craft {role.replace('-', ' ').title()}", MAX_DISPLAY_NAME_LEN)
    description = truncate_text(
        str(spec.get("description", f"Ruby Craft {role} specialist")).strip(),
        MAX_DESCRIPTION_LEN,
    )
    if not description:
        raise ExportError(f"Empty description for teammate: {role}")

    base_instructions = rewrite_hermes_paths(str(spec.get("instructions", ""))).strip()
    instructions = base_instructions + role_extra_rules(role, tool_namespace)
    if len(instructions) > MAX_INSTRUCTIONS_LEN:
        raise ExportError(f"Instructions for {role} exceed {MAX_INSTRUCTIONS_LEN} characters")

    enabled_tools: list[str] = list(policy["enabled_tools"])
    disabled_tools: list[str] = list(policy["disabled_tools"])
    if len(enabled_tools) != len(set(enabled_tools)):
        raise ExportError(f"Duplicate enabled_tools for {role}")
    if len(disabled_tools) != len(set(disabled_tools)):
        raise ExportError(f"Duplicate disabled_tools for {role}")

    enabled_toml = ", ".join(toml_quote(t) for t in enabled_tools)
    disabled_toml = ", ".join(toml_quote(t) for t in disabled_tools)

    lines = [
        "schema_version = 1",
        'agent_type = "subagent"',
        f"display_name = {toml_quote(display_name)}",
        f"description = {toml_quote(description)}",
        f"safety = {toml_quote(policy['safety'])}",
        f"instructions = {toml_multiline(instructions)}",
        f"enabled_tools = [{enabled_toml}]",
        f"disabled_tools = [{disabled_toml}]",
    ]

    for tool_name, cfg in policy["tools"].items():
        lines.append("")
        lines.append(f"[tools.{tool_name}]")
        if "permission" in cfg:
            lines.append(f"permission = {toml_quote(cfg['permission'])}")
        if "allowlist" in cfg:
            allow_toml = ", ".join(toml_quote(x) for x in cfg["allowlist"])
            lines.append(f"allowlist = [{allow_toml}]")
        if "denylist" in cfg:
            deny_toml = ", ".join(toml_quote(x) for x in cfg["denylist"])
            lines.append(f"denylist = [{deny_toml}]")

    rendered = "\n".join(lines) + "\n"
    if len(rendered.encode("utf-8")) > MAX_AGENT_BYTES:
        raise ExportError(f"Rendered agent TOML for {role} exceeds {MAX_AGENT_BYTES} bytes")
    return rendered


def render_pipeline_skill(
    soul_text: str,
    *,
    plugin_name: str,
    tool_namespace: str,
) -> str:
    """Export SOUL.md as a plugin skill with Mistral Vibe task delegation mapping."""
    translated_soul = rewrite_hermes_paths(soul_text).strip()
    return f"""---
name: ruby-craft-pipeline
description: Two-workflow Ruby 3.x+ orchestrator skill for Mistral Vibe. Planning/Brainstorming by default ({tool_namespace}:planner, {tool_namespace}:devils-advocate, Plannotator gates) and explicit opt-in Implementation ({tool_namespace}:implementer, optional cleaner/hardener/reviewer).
---

# Ruby Craft Pipeline (Mistral Vibe)

> Plugin: `{plugin_name}` | Tool Namespace: `{tool_namespace}`

## Mistral Vibe Delegation Mapping

Plugin agents in `ai.mistral.vibe/agents/` are registered as namespaced subagents (`agent_type = "subagent"`). Delegate each role with the `task` tool:

| Hermes Teammate | Vibe `task(agent=...)` Name | Safety / Write Boundary |
|---|---|---|
| `planner` | `{tool_namespace}:planner` | `neutral` — writes/edits under `goals/<slug>/` only; read-only `bash`, `context7`, `codebase-memory-mcp`, `web_search`/`web_fetch` |
| `devils-advocate` | `{tool_namespace}:devils-advocate` | `safe` — read-only planning critic; read-only `bash`, `context7`, `web_search`/`web_fetch` |
| `implementer` | `{tool_namespace}:implementer` | `neutral` — Ruby code + tests (`bash` permission = `ask`); `context7`, `codebase-memory-mcp`, `web_search`/`web_fetch` |
| `cleaner` | `{tool_namespace}:cleaner` | `neutral` — optional refactoring (`bash` permission = `ask`); `context7`, `web_search`/`web_fetch` |
| `hardener` | `{tool_namespace}:hardener` | `neutral` — optional mutation/audit (`spec/` or `test/` only via `hardener_handoff.py`); `context7`, `web_search`/`web_fetch` |
| `reviewer` | `{tool_namespace}:reviewer` | `safe` — optional read-only report audit; read-only `bash`, `context7`, `web_search`/`web_fetch` |

Plugin skills are namespaced as `{tool_namespace}:<skill-name>` (e.g., `{tool_namespace}:brainstorm`, `{tool_namespace}:ruby-design-patterns`, `{tool_namespace}:plannotator-gates`).

---

{translated_soul}
"""


def render_standalone_orchestrator_prompt(
    soul_text: str,
    *,
    tool_namespace: str,
) -> str:
    """Render standalone ~/.vibe/prompts/ruby-craft.md template."""
    translated_soul = rewrite_hermes_paths(soul_text).strip()
    return f"""# Ruby Craft Orchestrator Prompt (Standalone Template)

Copy this file to `~/.vibe/prompts/ruby-craft.md` and `templates/agents/ruby-craft.toml`
to `~/.vibe/agents/ruby-craft.toml` if you want to invoke `vibe --agent ruby-craft`.

Delegate specialist work using the plugin's namespaced subagents:
- `task(agent="{tool_namespace}:planner", task=...)`
- `task(agent="{tool_namespace}:devils-advocate", task=...)`
- `task(agent="{tool_namespace}:implementer", task=...)`
- `task(agent="{tool_namespace}:cleaner", task=...)` (optional, on-demand)
- `task(agent="{tool_namespace}:hardener", task=...)` (optional, on-demand; enforce `hardener_handoff.py`)
- `task(agent="{tool_namespace}:reviewer", task=...)` (optional, on-demand)

---

{translated_soul}
"""


def render_standalone_orchestrator_toml(tool_namespace: str) -> str:
    """Render standalone ~/.vibe/agents/ruby-craft.toml template (not inside ai.mistral.vibe/agents/)."""
    subagents = [f"{tool_namespace}:{role}" for role in ROLE_ORDER]
    allow_toml = ", ".join(toml_quote(name) for name in subagents)
    return f"""# Standalone user-level agent template for Mistral Vibe.
# NOT auto-loaded from the plugin — copy to ~/.vibe/agents/ruby-craft.toml
# and copy templates/prompts/ruby-craft.md to ~/.vibe/prompts/ruby-craft.md,
# then run: vibe --agent ruby-craft

system_prompt_id = "ruby-craft"
enabled_tools = ["read_file", "grep", "bash", "web_search", "web_fetch", "context7", "codebase-memory-mcp", "todo", "skill", "task", "ask_user_question"]
disabled_tools = ["write_file", "edit"]

[tools.task]
permission = "always"
allowlist = [{allow_toml}]

[tools.bash]
permission = "ask"
"""


def extract_pattern_metadata(card_path: Path) -> tuple[str, str]:
    """Extract display_name and 5..300 char description from a design-pattern card."""
    text = card_path.read_text(encoding="utf-8")
    title = card_path.stem.replace("-", " ").title()
    description = ""

    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            title = stripped[2:].strip()
        elif stripped.startswith("**Force:**"):
            description = stripped.removeprefix("**Force:**").strip()
            break

    if not description:
        description = f"Ruby 3.x+ design pattern card for {title}."
    description = truncate_text(description, MAX_DESCRIPTION_LEN)
    if len(description) < 5:
        description = f"Ruby design pattern: {title}."
    return truncate_text(title, MAX_DISPLAY_NAME_LEN), description


def generate_design_pattern_knowledge(src_patterns_dir: Path, knowledge_dir: Path) -> int:
    """Generate ai.mistral.vibe/knowledge/<pattern>/KNOWLEDGE.md entries for pattern cards."""
    if not src_patterns_dir.is_dir():
        raise ExportError(f"Missing required design-patterns directory: {src_patterns_dir}")

    cards = sorted(src_patterns_dir.glob("*.md"))
    if len(cards) > MAX_KNOWLEDGE_FOLDERS:
        raise ExportError(
            f"Too many knowledge folders ({len(cards)} > {MAX_KNOWLEDGE_FOLDERS})"
        )

    knowledge_dir.mkdir(parents=True, exist_ok=True)
    for card in cards:
        name = card.stem
        if not COMPONENT_NAME_RE.fullmatch(name):
            raise ExportError(f"Knowledge folder name must be lowercase kebab-case: {name!r}")
        display_name, description = extract_pattern_metadata(card)
        body = rewrite_hermes_paths(card.read_text(encoding="utf-8")).strip()

        frontmatter = yaml.safe_dump(
            {
                "name": name,
                "description": description,
                "display_name": display_name,
            },
            sort_keys=False,
            allow_unicode=True,
        ).strip()
        content = f"---\n{frontmatter}\n---\n\n{body}\n"
        if len(content.encode("utf-8")) > MAX_KNOWLEDGE_ENTRYPOINT_BYTES:
            raise ExportError(f"KNOWLEDGE.md for {name} exceeds {MAX_KNOWLEDGE_ENTRYPOINT_BYTES} bytes")

        folder = knowledge_dir / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "KNOWLEDGE.md").write_text(content, encoding="utf-8")

    return len(cards)


def prepare_output_dir(output_dir: Path) -> None:
    """Clean and recreate the output directory (delegates to plugin_core)."""
    from plugin_core import prepare_output_dir as _prepare_output_dir

    _prepare_output_dir(output_dir)


def copy_profile_assets(source_dir: Path, output_dir: Path) -> None:
    """Copy skills/, references/, and hardener_handoff.py (delegates to plugin_core)."""
    from plugin_core import copy_profile_assets as _copy_profile_assets

    _copy_profile_assets(source_dir, output_dir)


def render_orchestrator_artifacts(
    output_dir: Path,
    soul_text: str,
    *,
    plugin_name: str,
    tool_namespace: str,
) -> None:
    """Write the orchestrator skill and standalone templates (outside ai.mistral.vibe/agents/)."""
    # Orchestrator workflow skill
    pipeline_skill_dir = output_dir / "skills" / "ruby-craft-pipeline"
    pipeline_skill_dir.mkdir(parents=True, exist_ok=True)
    (pipeline_skill_dir / "SKILL.md").write_text(
        render_pipeline_skill(
            soul_text,
            plugin_name=plugin_name,
            tool_namespace=tool_namespace,
        ),
        encoding="utf-8",
    )

    # Standalone orchestrator templates (outside ai.mistral.vibe/agents/)
    templates_agents = output_dir / "templates" / "agents"
    templates_prompts = output_dir / "templates" / "prompts"
    templates_agents.mkdir(parents=True, exist_ok=True)
    templates_prompts.mkdir(parents=True, exist_ok=True)
    (templates_agents / f"{plugin_name}.toml").write_text(
        render_standalone_orchestrator_toml(tool_namespace),
        encoding="utf-8",
    )
    (templates_prompts / f"{plugin_name}.md").write_text(
        render_standalone_orchestrator_prompt(soul_text, tool_namespace=tool_namespace),
        encoding="utf-8",
    )


def render_vibe_extension(
    source_dir: Path,
    output_dir: Path,
    *,
    teammates: dict[str, Any],
    tool_namespace: str,
) -> None:
    """Write ai.mistral.vibe/agent subagents + design-pattern knowledge entries."""
    vibe_ext_dir = output_dir / "ai.mistral.vibe"
    agents_dir = vibe_ext_dir / "agents"
    agents_dir.mkdir(parents=True, exist_ok=True)
    from plugin_core import ROLE_ORDER

    for role in ROLE_ORDER:
        agent_file = agents_dir / f"{role}.toml"
        agent_file.write_text(
            render_subagent_toml(role, teammates[role], tool_namespace=tool_namespace),
            encoding="utf-8",
        )

    generate_design_pattern_knowledge(
        source_dir / "references" / "design-patterns",
        vibe_ext_dir / "knowledge",
    )


def write_plugin_manifest(
    output_dir: Path,
    *,
    distribution: dict[str, Any],
    plugin_name: str,
    tool_namespace: str,
    display_name: str,
) -> None:
    """Build and write the plugin.json manifest."""
    manifest = build_plugin_manifest(
        distribution,
        plugin_name=plugin_name,
        tool_namespace=tool_namespace,
        display_name=display_name,
    )
    (output_dir / "plugin.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )


def export_plugin(
    source_dir: Path,
    output_dir: Path,
    *,
    plugin_name: str = DEFAULT_PLUGIN_NAME,
    tool_namespace: str = DEFAULT_TOOL_NAMESPACE,
    display_name: str = DEFAULT_DISPLAY_NAME,
) -> Path:
    """Convert the Hermes profile at source_dir into a Mistral Vibe plugin at output_dir.

    Orchestrates six focused stages: validate profile, prepare output dir,
    copy assets, render orchestrator artifacts, render the Vibe extension, and
    write the manifest. Each stage is its own function so the exporter is
    cohesive, testable, and no longer a single hub reaching across communities.
    """
    # Stage 1: validate source profile (teammates.yaml + SOUL.md + distribution.yaml)
    # and validate the plugin identity (name + toolNamespace per Vibe schema)
    validate_plugin_identity(plugin_name, tool_namespace)
    ctx = validate_profile(source_dir)

    # Stage 2: clean + recreate the output directory
    prepare_output_dir(output_dir)

    # Stage 3: copy skills/, references/, hardener_handoff.py
    copy_profile_assets(source_dir, output_dir)

    # Stage 4: render orchestrator skill + standalone templates
    render_orchestrator_artifacts(
        output_dir,
        ctx["soul_text"],
        plugin_name=plugin_name,
        tool_namespace=tool_namespace,
    )

    # Stage 5: render Vibe extension (agents + design-pattern knowledge)
    render_vibe_extension(
        source_dir,
        output_dir,
        teammates=ctx["teammates"],
        tool_namespace=tool_namespace,
    )

    # Stage 6: write plugin.json manifest
    write_plugin_manifest(
        output_dir,
        distribution=ctx["distribution"],
        plugin_name=plugin_name,
        tool_namespace=tool_namespace,
        display_name=display_name,
    )

    return output_dir


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    default_source = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Export Hermes ruby-craft-profile to a Mistral Vibe plugin."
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
        help=f"Mistral Vibe plugin name (default: {DEFAULT_PLUGIN_NAME})",
    )
    parser.add_argument(
        "--tool-namespace",
        default=DEFAULT_TOOL_NAMESPACE,
        help=f"Mistral Vibe toolNamespace (default: {DEFAULT_TOOL_NAMESPACE})",
    )
    parser.add_argument(
        "--display-name",
        default=DEFAULT_DISPLAY_NAME,
        help=f"Mistral Vibe displayName (default: {DEFAULT_DISPLAY_NAME})",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    source_dir = args.source.resolve()
    output_dir = (
        args.out.resolve()
        if args.out is not None
        else (source_dir / "dists" / "mistral-vibe" / args.plugin_name).resolve()
    )
    try:
        exported = export_plugin(
            source_dir,
            output_dir,
            plugin_name=args.plugin_name,
            tool_namespace=args.tool_namespace,
            display_name=args.display_name,
        )
    except ExportError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(str(exported))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
