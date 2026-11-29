from __future__ import annotations
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "noema005-artifact-cleanup.yml"

class ArtifactCleanupWorkflowSecurityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = WORKFLOW.read_text(encoding="utf-8")

    def test_cleanup_is_manual_only_not_pull_request_triggered(self):
        self.assertIn("workflow_dispatch:", self.text)
        self.assertNotRegex(self.text, r"(?m)^\s*pull_request(?:_target)?:")
        self.assertNotIn("workflow_run:", self.text)

    def test_manual_dispatch_requires_explicit_confirmation(self):
        self.assertRegex(self.text, r"(?s)confirm:.*?required:\s*true.*?type:\s*string")
        self.assertIn("DELETE-LEGACY-ARTIFACTS", self.text)
        self.assertIn("Require explicit destructive-action confirmation", self.text)

    def test_confirmation_step_precedes_any_artifact_delete_action(self):
        self.assertLess(
            self.text.index("Require explicit destructive-action confirmation"),
            self.text.index("Delete only the six listed legacy experiment artifacts"),
        )
        self.assertIn("if [[ \"$CONFIRM\" != \"DELETE-LEGACY-ARTIFACTS\" ]]", self.text)

    def test_write_permission_is_job_scoped(self):
        global_block = self.text.split("jobs:", 1)[0]
        job_block = self.text.split("delete-legacy-unsanitized-artifacts:", 1)[1]
        global_lines = global_block.splitlines()
        job_lines = job_block.splitlines()
        self.assertIn("permissions:", global_lines)
        self.assertIn("  contents: read", global_lines)
        self.assertNotIn("actions: write", global_block)
        self.assertIn("    permissions:", job_lines)
        self.assertIn("      actions: write", job_lines)

    def test_dispatch_cannot_select_arbitrary_run_or_artifact_ids(self):
        self.assertNotIn("inputs.run_id", self.text)
        self.assertNotIn("inputs.artifact_id", self.text)
        self.assertNotIn("github.event.inputs.run_id", self.text)
        self.assertNotIn("github.event.inputs.artifact_id", self.text)
        self.assertIn("const runIds = [", self.text)

    def test_only_six_fixed_run_ids_are_targeted(self):
        run_ids = re.findall(r"^\s+(\d{11})[,]?$", self.text, re.MULTILINE)
        self.assertEqual(len(run_ids), 6)
        self.assertEqual(len(set(run_ids)), 6)
        self.assertIn('artifact.name.startsWith("noema005-threaded-")', self.text)
        self.assertIn('artifact.name.startsWith("noema005-arm64-")', self.text)
        self.assertNotIn("deleteWorkflowRun", self.text)

if __name__ == "__main__":
    unittest.main()
