#!/usr/bin/env python3
"""Acceptance tests for scripts/export_antigravity_plugin.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "export_antigravity_plugin.py"
HERMES_PREFIX = "$HERMES_HOME/profiles/ruby-craft-profile/"


class ExportAntigravityPluginTests(unittest.TestCase):
    def test_exports_complete_antigravity_plugin_without_hermes_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "dists" / "antigravity" / "ruby-craft-workflow"
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "--out", str(out_dir)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)

            manifest_path = out_dir / "plugin.json"
            self.assertTrue(manifest_path.is_file())
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["name"], "ruby-craft-workflow")
            self.assertIn("skills/ruby-design-patterns", manifest["skills"])
            self.assertIn("skills/ruby-craft-pipeline", manifest["skills"])
            for planning_skill in (
                "skills/brainstorm",
                "skills/tree-of-thoughts",
                "skills/goal-setup",
                "skills/plannotator-gates",
                "skills/task-briefs",
            ):
                self.assertIn(planning_skill, manifest["skills"])

            for agent_name in (
                "ruby-craft-workflow.md",
                "ruby-craft-planner.md",
                "ruby-craft-devils-advocate.md",
                "ruby-craft-implementer.md",
                "ruby-craft-cleaner.md",
                "ruby-craft-hardener.md",
                "ruby-craft-reviewer.md",
            ):
                self.assertTrue((out_dir / "agents" / agent_name).is_file(), msg=f"Missing {agent_name}")

            self.assertTrue((out_dir / "skills" / "ruby-craft-pipeline" / "SKILL.md").is_file())
            self.assertTrue((out_dir / "rules" / "AGENTS.md").is_file())
            self.assertTrue((out_dir / "scripts" / "hardener_handoff.py").is_file())

            pattern_cards = list((out_dir / "references" / "design-patterns").glob("*.md"))
            self.assertEqual(len(pattern_cards), 17)

            for md_file in out_dir.rglob("*.md"):
                content = md_file.read_text(encoding="utf-8")
                self.assertNotIn(
                    HERMES_PREFIX,
                    content,
                    msg=f"Unrewritten Hermes path found in {md_file}",
                )

            reviewer_text = (out_dir / "agents" / "ruby-craft-reviewer.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("Read-only gatekeeper", reviewer_text)
            self.assertNotIn("- write_file", reviewer_text)
            self.assertNotIn("- edit_file", reviewer_text)
            self.assertIn("- run_command", reviewer_text)
            self.assertIn("- search_web", reviewer_text)
            self.assertIn("- call_mcp_tool", reviewer_text)

            da_text = (out_dir / "agents" / "ruby-craft-devils-advocate.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("Read-only planning critic", da_text)
            self.assertNotIn("- write_file", da_text)
            self.assertNotIn("- edit_file", da_text)
            self.assertIn("- run_command", da_text)
            self.assertIn("- search_web", da_text)
            self.assertIn("- call_mcp_tool", da_text)

            planner_text = (out_dir / "agents" / "ruby-craft-planner.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("Planning write boundary", planner_text)
            self.assertIn("- write_file", planner_text)
            self.assertIn("- edit_file", planner_text)
            self.assertIn("- run_command", planner_text)
            self.assertIn("- search_web", planner_text)
            self.assertIn("- call_mcp_tool", planner_text)
            self.assertIn("codebase-memory-mcp", planner_text)

            orchestrator_text = (out_dir / "agents" / "ruby-craft-workflow.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("run_workflow", orchestrator_text)
            self.assertIn("codebase-memory-mcp", orchestrator_text)
            self.assertIn("context7", orchestrator_text)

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
