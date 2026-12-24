#!/usr/bin/env python3
"""Acceptance tests for scripts/export_mistral_vibe_plugin.py."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "export_mistral_vibe_plugin.py"
HERMES_PREFIX = "$HERMES_HOME/profiles/ruby-craft-profile/"
AGENT_PLUGINS_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
COMPONENT_NAME_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$")

ALLOWED_MANIFEST_KEYS = {
    "$schema",
    "name",
    "version",
    "description",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
    "extensions",
}
ALLOWED_AGENT_KEYS = {
    "schema_version",
    "agent_type",
    "display_name",
    "description",
    "safety",
    "active_model",
    "instructions",
    "enabled_tools",
    "disabled_tools",
    "tools",
}
ALLOWED_TOOL_CFG_KEYS = {"permission", "allowlist", "denylist"}
ROLES = ("planner", "devils-advocate", "implementer", "cleaner", "hardener", "reviewer")


class ExportMistralVibePluginTests(unittest.TestCase):
    def test_exports_schema_valid_mistral_vibe_plugin(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "dists" / "mistral-vibe" / "ruby-craft"
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "--out", str(out_dir)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)

            # Manifest validation
            manifest_path = out_dir / "plugin.json"
            self.assertTrue(manifest_path.is_file())
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertTrue(set(manifest.keys()).issubset(ALLOWED_MANIFEST_KEYS))
            self.assertEqual(manifest["$schema"], AGENT_PLUGINS_SCHEMA)
            self.assertEqual(manifest["name"], "ruby-craft")
            self.assertIsInstance(manifest["author"], dict)
            self.assertIn("name", manifest["author"])
            vibe_ext = manifest["extensions"]["ai.mistral.vibe"]
            self.assertEqual(vibe_ext["schemaVersion"], 1)
            self.assertEqual(vibe_ext["displayName"], "Ruby Craft")
            self.assertEqual(vibe_ext["toolNamespace"], "rubyCraft")

            # Skills and pipeline skill
            self.assertTrue((out_dir / "skills" / "ruby-craft-pipeline" / "SKILL.md").is_file())
            for skill_name in (
                "brainstorm",
                "tree-of-thoughts",
                "goal-setup",
                "plannotator-gates",
                "task-briefs",
                "ruby-design-patterns",
            ):
                skill_md = out_dir / "skills" / skill_name / "SKILL.md"
                self.assertTrue(skill_md.is_file(), msg=f"Missing skill {skill_name}")

            # References and scripts
            self.assertTrue((out_dir / "scripts" / "hardener_handoff.py").is_file())
            self.assertEqual(len(list((out_dir / "references" / "design-patterns").glob("*.md"))), 17)

            # Standalone orchestrator templates (outside ai.mistral.vibe/agents/)
            standalone_toml_path = out_dir / "templates" / "agents" / "ruby-craft.toml"
            standalone_prompt_path = out_dir / "templates" / "prompts" / "ruby-craft.md"
            self.assertTrue(standalone_toml_path.is_file())
            self.assertTrue(standalone_prompt_path.is_file())
            standalone_doc = tomllib.loads(standalone_toml_path.read_text(encoding="utf-8"))
            self.assertEqual(standalone_doc["system_prompt_id"], "ruby-craft")
            self.assertEqual(
                standalone_doc["tools"]["task"]["allowlist"],
                [f"rubyCraft:{role}" for role in ROLES],
            )
            self.assertEqual(standalone_doc["tools"]["bash"]["permission"], "ask")
            for required in ("bash", "web_search", "web_fetch", "context7", "codebase-memory-mcp"):
                self.assertIn(required, standalone_doc["enabled_tools"])

            # Plugin subagents (strict snake_case _PluginAgentDocument schema)
            agents_dir = out_dir / "ai.mistral.vibe" / "agents"
            agent_files = sorted(p.name for p in agents_dir.glob("*.toml"))
            self.assertEqual(agent_files, sorted(f"{r}.toml" for r in ROLES))

            docs: dict[str, dict] = {}
            for role in ROLES:
                agent_path = agents_dir / f"{role}.toml"
                self.assertLessEqual(agent_path.stat().st_size, 65_536)
                doc = tomllib.loads(agent_path.read_text(encoding="utf-8"))
                self.assertTrue(
                    set(doc.keys()).issubset(ALLOWED_AGENT_KEYS),
                    msg=f"Unexpected keys in {role}.toml: {set(doc.keys()) - ALLOWED_AGENT_KEYS}",
                )
                self.assertEqual(doc["schema_version"], 1)
                self.assertEqual(doc["agent_type"], "subagent")
                self.assertIn(doc["safety"], {"safe", "neutral", "destructive", "yolo"})
                self.assertTrue(1 <= len(doc["description"]) <= 300)
                self.assertTrue(len(doc["instructions"]) <= 65_536)
                self.assertEqual(len(doc["enabled_tools"]), len(set(doc["enabled_tools"])))
                self.assertEqual(len(doc["disabled_tools"]), len(set(doc["disabled_tools"])))
                for tool_name, cfg in doc.get("tools", {}).items():
                    self.assertTrue(set(cfg.keys()).issubset(ALLOWED_TOOL_CFG_KEYS))
                    self.assertIn(cfg["permission"], {"always", "ask", "never"})
                docs[role] = doc

            # Universal tool policy: every subagent gets context7, web_search, web_fetch, bash (ask)
            for role in ROLES:
                for required in ("bash", "web_search", "web_fetch", "context7"):
                    self.assertIn(
                        required,
                        docs[role]["enabled_tools"],
                        msg=f"{role} missing {required}",
                    )
                self.assertEqual(docs[role]["tools"]["bash"]["permission"], "ask")
                if "write_file" in docs[role]["enabled_tools"]:
                    self.assertIn("edit", docs[role]["enabled_tools"])

            # codebase-memory-mcp restricted to planner, implementer (plus orchestrator)
            for cbm_role in ("planner", "implementer"):
                self.assertIn("codebase-memory-mcp", docs[cbm_role]["enabled_tools"])
                self.assertNotIn("codebase-memory-mcp", docs[cbm_role]["disabled_tools"])
            for non_cbm_role in ("devils-advocate", "cleaner", "hardener", "reviewer"):
                self.assertNotIn("codebase-memory-mcp", docs[non_cbm_role]["enabled_tools"])
                self.assertIn("codebase-memory-mcp", docs[non_cbm_role]["disabled_tools"])

            # Least-privilege file-write checks
            for ro_role in ("devils-advocate", "reviewer"):
                self.assertEqual(docs[ro_role]["safety"], "safe")
                for forbidden in ("write_file", "edit", "task"):
                    self.assertNotIn(forbidden, docs[ro_role]["enabled_tools"])
                    self.assertIn(forbidden, docs[ro_role]["disabled_tools"])

            self.assertIn("write_file", docs["planner"]["enabled_tools"])
            self.assertIn("edit", docs["planner"]["enabled_tools"])

            for runner_role in ("implementer", "cleaner", "hardener"):
                self.assertEqual(docs[runner_role]["safety"], "neutral")
                self.assertIn("write_file", docs[runner_role]["enabled_tools"])
                self.assertIn("edit", docs[runner_role]["enabled_tools"])

            # Knowledge entries for design patterns
            knowledge_dir = out_dir / "ai.mistral.vibe" / "knowledge"
            knowledge_folders = sorted(p for p in knowledge_dir.iterdir() if p.is_dir())
            self.assertEqual(len(knowledge_folders), 17)
            for folder in knowledge_folders:
                self.assertIsNotNone(COMPONENT_NAME_RE.fullmatch(folder.name))
                entry = folder / "KNOWLEDGE.md"
                self.assertTrue(entry.is_file())
                self.assertFalse(entry.is_symlink())
                text = entry.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---\n"))
                fm_text = text.split("---\n", 2)[1]
                fm = yaml.safe_load(fm_text)
                self.assertEqual(fm["name"], folder.name)
                self.assertTrue(5 <= len(fm["description"]) <= 300)

            # No unrewritten Hermes paths anywhere in exported text files
            for path in out_dir.rglob("*"):
                if path.is_file() and path.suffix in {".md", ".toml", ".yaml", ".yml", ".json"}:
                    content = path.read_text(encoding="utf-8")
                    self.assertNotIn(
                        HERMES_PREFIX,
                        content,
                        msg=f"Unrewritten Hermes path found in {path}",
                    )

    def test_fails_closed_on_reserved_namespace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "out"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--tool-namespace",
                    "vibe",
                    "--out",
                    str(out_dir),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 2)
            self.assertIn("Reserved toolNamespace", proc.stderr)

    def test_fails_closed_when_source_is_missing_teammates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad_src = Path(tmp) / "bad_src"
            bad_src.mkdir()
            (bad_src / "distribution.yaml").write_text("name: test\n", encoding="utf-8")
            out_dir = Path(tmp) / "out"

            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "--source", str(bad_src), "--out", str(out_dir)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 2)
            self.assertIn("Missing required YAML file", proc.stderr)


if __name__ == "__main__":
    unittest.main()
