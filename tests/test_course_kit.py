"""Automated test suite for the Course Kit universal CLI and multi-harness adapters."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
CLI_BIN = KIT_ROOT / "course-kit"


class CourseKitCLITests(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(CLI_BIN), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_init_and_all_harness_adapters(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "sample-course"
            res = self.run_cli(
                "init",
                str(target),
                "--title",
                "Test Systems Course",
                "--lessons",
                "4",
                "--hours",
                "5-6",
                "--harness",
                "all",
            )
            self.assertEqual(res.returncode, 0, msg=res.stderr + res.stdout)

            # Governance & lesson stubs
            self.assertTrue((target / "course_manifest.json").is_file())
            self.assertTrue((target / "STYLE_GUIDE.md").is_file())
            self.assertTrue((target / "01_course_plan.md").is_file())
            self.assertTrue((target / "modules" / "01_problem_framing" / "README.md").is_file())
            self.assertTrue((target / "modules" / "04_end_to_end_capstone" / "README.md").is_file())

            # Multi-harness adapter outputs
            self.assertTrue((target / "CLAUDE.md").is_file())
            self.assertTrue((target / ".claude" / "agents" / "simulated-learner.md").is_file())
            self.assertIn("model: haiku", (target / ".claude" / "agents" / "simulated-learner.md").read_text())
            self.assertTrue((target / ".claude" / "skills" / "deterministic-course-linter" / "SKILL.md").is_file())
            self.assertTrue((target / ".cursor" / "rules" / "course-kit.mdc").is_file())
            self.assertTrue((target / ".github" / "copilot-instructions.md").is_file())
            self.assertTrue((target / ".github" / "agents" / "blind-lesson-auditor.agent.md").is_file())
            self.assertTrue((target / ".agents" / "skills" / "course-architect" / "SKILL.md").is_file())
            self.assertTrue((target / ".agents" / "plugins" / "course-kit" / "plugin.json").is_file())

            # Deterministic verifier passes on fresh scaffold with --allow-placeholders --skip-exec
            ver = self.run_cli("verify", "--repo-root", str(target), "--allow-placeholders", "--skip-exec")
            self.assertEqual(ver.returncode, 0, msg=ver.stderr + ver.stdout)


if __name__ == "__main__":
    unittest.main()
