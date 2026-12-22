#!/usr/bin/env python3
"""Acceptance tests for scripts/hardener_handoff.py."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "hardener_handoff.py"


class HardenerRoutingTests(unittest.TestCase):
    def _write_report(self, directory: Path, name: str, artifacts: list[str]) -> Path:
        path = directory / name
        path.write_text(
            json.dumps(
                {
                    "status": "ok",
                    "summary": f"{name} complete",
                    "artifacts": artifacts,
                    "findings": [],
                    "risks": [],
                }
            ),
            encoding="utf-8",
        )
        return path

    def test_routes_roda_rom_and_rspec_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            impl = self._write_report(
                tmp_dir,
                "IMPLEMENT.json",
                [
                    "app/routes/orders.rb",
                    "lib/persistence/repositories/order_repo.rb",
                    "spec/routes/orders_spec.rb",
                    "README.md",
                ],
            )
            clean = self._write_report(
                tmp_dir,
                "CLEAN.json",
                [
                    "lib/persistence/repositories/order_repo.rb",
                    "db/migrate/001_create_orders.rb",
                    "docs/architecture.md",
                ],
            )

            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "route", str(impl), str(clean)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            output = json.loads(proc.stdout)
            self.assertEqual(
                output,
                {
                    "production_files": [
                        "app/routes/orders.rb",
                        "db/migrate/001_create_orders.rb",
                        "lib/persistence/repositories/order_repo.rb",
                    ],
                    "spec_files": ["spec/routes/orders_spec.rb"],
                },
            )

    def test_routes_single_implement_report_when_cleaner_skipped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            impl = self._write_report(
                tmp_dir,
                "IMPLEMENT.json",
                [
                    "lib/my_app/orders.rb",
                    "spec/my_app/orders_spec.rb",
                    "README.md",
                ],
            )

            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "route", str(impl)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            output = json.loads(proc.stdout)
            self.assertEqual(
                output,
                {
                    "production_files": ["lib/my_app/orders.rb"],
                    "spec_files": ["spec/my_app/orders_spec.rb"],
                },
            )

    def test_fails_closed_on_traversal_absolute_and_backslashes(self) -> None:
        bad_paths = [
            "../etc/passwd",
            "/etc/passwd",
            "lib\\orders.rb",
            "lib/./orders.rb",
            "",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            for idx, bad in enumerate(bad_paths):
                report = self._write_report(tmp_dir, f"bad_{idx}.json", [bad])
                proc = subprocess.run(
                    [sys.executable, str(SCRIPT), "route", str(report)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertNotEqual(proc.returncode, 0, msg=f"Expected failure for {bad!r}")


class HardenerSandboxTests(unittest.TestCase):
    def _make_repo(self, root: Path) -> Path:
        repo = root / "target_repo"
        (repo / "lib").mkdir(parents=True)
        (repo / "spec").mkdir(parents=True)
        (repo / "lib" / "orders.rb").write_text("# frozen_string_literal: true\n", encoding="utf-8")
        (repo / "spec" / "orders_spec.rb").write_text("# frozen_string_literal: true\n", encoding="utf-8")
        return repo

    def test_blocks_production_writes_and_allows_spec_writes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = self._make_repo(Path(tmp))

            # 1. Production write must fail inside the sandbox.
            prod_write = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "run",
                    "--repo",
                    str(repo),
                    "--",
                    "sh",
                    "-c",
                    "echo '# mutated' >> lib/orders.rb",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(prod_write.returncode, 0, msg="Production write unexpectedly succeeded")
            self.assertEqual(
                (repo / "lib" / "orders.rb").read_text(encoding="utf-8"),
                "# frozen_string_literal: true\n",
            )

            # 2. Spec write (including new spec file) must succeed.
            spec_write = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "run",
                    "--repo",
                    str(repo),
                    "--",
                    "sh",
                    "-c",
                    "echo '# new spec' > spec/new_orders_spec.rb",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(spec_write.returncode, 0, msg=spec_write.stderr)
            self.assertEqual(
                (repo / "spec" / "new_orders_spec.rb").read_text(encoding="utf-8"),
                "# new spec\n",
            )

    def test_rejects_symlinked_spec_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            repo = tmp_dir / "repo"
            (repo / "lib").mkdir(parents=True)
            os.symlink(repo / "lib", repo / "spec")

            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "run",
                    "--repo",
                    str(repo),
                    "--",
                    "/bin/true",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("symlinked spec root", proc.stderr)

    def test_rejects_hard_linked_spec_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = self._make_repo(Path(tmp))
            os.link(repo / "lib" / "orders.rb", repo / "spec" / "sneaky_link.rb")

            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "run",
                    "--repo",
                    str(repo),
                    "--",
                    "/bin/true",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("hard-linked file", proc.stderr)


if __name__ == "__main__":
    unittest.main()
