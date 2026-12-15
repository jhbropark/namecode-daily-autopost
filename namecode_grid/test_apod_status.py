"""Regression tests for explicit blocked/failed/pending/held states."""
import unittest

from publish_status import classify


class PublishStatusTests(unittest.TestCase):
    def test_schedule_without_approval_is_held(self):
        result = classify("", event="schedule", approved=False, token_present=True)
        self.assertEqual(result["state"], "held")
        self.assertEqual(result["reason"], "manual_publish_approval_required")

    def test_instagram_restriction_is_blocked(self):
        result = classify(
            "OAuthException code 25 subcode 2207050: User access is restricted",
            channel="instagram", approved=True, token_present=True,
        )
        self.assertEqual(result["state"], "blocked")
        self.assertEqual(result["reason"], "instagram_user_access_restricted")

    def test_facebook_expired_token_is_unavailable(self):
        result = classify(
            "401 OAuthException code 190 subcode 460: Session has expired",
            channel="facebook", approved=True, token_present=True,
        )
        self.assertEqual(result["state"], "unavailable")
        self.assertEqual(result["reason"], "meta_token_invalid_or_expired")

    def test_media_poll_timeout_is_pending_not_failed(self):
        result = classify(
            "container not ready (timed out)", channel="instagram",
            approved=True, token_present=True,
        )
        self.assertEqual(result["state"], "pending")
        self.assertEqual(result["reason"], "remote_processing_or_poll_timeout")

    def test_missing_secret_is_unavailable(self):
        result = classify("", channel="facebook", approved=True, token_present=False)
        self.assertEqual(result["state"], "unavailable")
        self.assertEqual(result["reason"], "token_not_configured")

    def test_acceptance_is_not_live_proof(self):
        result = classify(
            "[ok] published media id: 123\npermalink: https://instagram.com/reel/x",
            channel="instagram", approved=True, outcome="success", token_present=True,
        )
        self.assertEqual(result["state"], "accepted")
        self.assertIn("live visibility still requires verification", result["evidence"])


if __name__ == "__main__":
    unittest.main()
