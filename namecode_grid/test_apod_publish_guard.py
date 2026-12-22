import unittest
from pathlib import Path


WORKFLOW = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "namecode-reel-publish.yml"


class ReelPublishGuardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = WORKFLOW.read_text(encoding="utf-8")

    def test_external_publish_defaults_to_false(self):
        self.assertIn('publish:
        description: "Explicit approval to perform external posting (true/false)"', self.text)
        self.assertIn('        default: "false"', self.text)

    def test_instagram_and_facebook_require_explicit_publish(self):
        self.assertIn("github.event.inputs.publish == 'true'", self.text)
        self.assertGreaterEqual(self.text.count("github.event.inputs.publish == 'true'"), 2)

    def test_status_artifact_is_written(self):
        self.assertIn("namecode_grid/publish_status.py", self.text)
        self.assertIn("namecode-reel-publication-status-", self.text)
        self.assertIn("if-no-files-found: error", self.text)


if __name__ == "__main__":
    unittest.main()
