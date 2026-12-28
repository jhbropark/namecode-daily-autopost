#!/usr/bin/env python3
"""Regression tests for subject-first Krea reel prompts."""
import unittest

from krea_reel import build_prompt


class KreaPromptGateTests(unittest.TestCase):
    def test_reviewed_subject_precedes_motion_and_style(self):
        prompt = build_prompt(
            {
                "visual_subject": "Geminid Meteors over the Mangyu Waterfall",
                "visual_context": "Meteor streaks cross a waterfall valley under a star field.",
                "prompt": "legacy prompt text",
            },
            "Slow pull-back reveal.",
        )
        subject = "PRIMARY SUBJECT (must remain recognizable in every frame): Geminid Meteors over the Mangyu Waterfall."
        self.assertIn(subject, prompt)
        self.assertLess(prompt.index("PRIMARY SUBJECT"), prompt.index("MOTION (secondary to subject preservation)"))
        self.assertLess(prompt.index("MOTION (secondary to subject preservation)"), prompt.index("Dark astronomical scene"))
        self.assertIn("Meteor streaks cross a waterfall valley", prompt)

    def test_identity_drift_constraints_are_always_present(self):
        prompt = build_prompt({"visual_subject": "Aurora over a mountain lake"}, "Orbital drift.")
        for term in ("humanoid", "angel", "winged figure", "No subject replacement", "no identity drift"):
            self.assertIn(term, prompt)

    def test_fallback_still_names_the_start_image(self):
        prompt = build_prompt({}, "Particle drift.")
        self.assertIn("PRIMARY SUBJECT: the provided start image and its original subject.", prompt)
        self.assertIn("Animate the provided start image without changing its identity", prompt)


if __name__ == "__main__":
    unittest.main()
