"""Regression contract for manifest generation automation."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REVO = ROOT / ".github" / "workflows" / "revo-obhod.yml"
WAVE6 = ROOT / ".github" / "workflows" / "wave6-t17-manifest-freshness.yml"


class ManifestAutomationContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.revo = REVO.read_text(encoding="utf-8")
        cls.wave6 = WAVE6.read_text(encoding="utf-8")

    def test_revo_uses_canonical_generator_after_staging(self):
        staged = self.revo.index("            git add -A")
        build = self.revo.index("            make manifest", staged)
        check = self.revo.index("            make manifest-check", build)
        stage_manifest = self.revo.index("            git add MANIFEST_SHA256.txt", check)
        self.assertLess(staged, build)
        self.assertLess(build, check)
        self.assertLess(check, stage_manifest)
        self.assertNotIn("sed -i", self.revo)
        self.assertNotIn("sha256sum", self.revo)

    def test_wave6_is_premerge_gate_not_racing_push_gate(self):
        self.assertIn("  pull_request:", self.wave6)
        self.assertIn("  workflow_dispatch:", self.wave6)
        self.assertNotIn("  push:\\n    branches:", self.wave6)


if __name__ == "__main__":
    unittest.main(verbosity=2)
