import os
import unittest
from unittest.mock import patch

from app.config import Settings, get_settings, load_local_env
from app.main import chat_disabled, health


class SecurityTests(unittest.TestCase):
    def test_secret_hidden_in_repr(self):
        secret = "unit-test-only"
        self.assertNotIn(secret, repr(Settings(google_api_key=secret)))

    def test_unknown_model_rejected(self):
        with patch.dict(os.environ, {"GEMINI_LLM_MODEL": "unapproved"}):
            with self.assertRaises(ValueError):
                get_settings()

    def test_higher_limits_rejected(self):
        with patch.dict(os.environ, {"GLOBAL_REQUESTS_PER_DAY": "21"}):
            with self.assertRaises(ValueError):
                get_settings()

    def test_production_does_not_load_file(self):
        with patch.dict(os.environ, {"RENDER": "true"}), patch("app.config.load_dotenv") as loader:
            load_local_env()
            loader.assert_not_called()

    def test_local_path_independent_of_working_directory(self):
        with patch.dict(os.environ, {"APP_ENV": "development", "RENDER": "false"}), patch("app.config.load_dotenv") as loader:
            load_local_env()
            self.assertTrue(loader.call_args.args[0].is_absolute())
            self.assertFalse(loader.call_args.kwargs["override"])

    def test_public_ai_route_always_blocked(self):
        with patch.dict(os.environ, {"AI_ENABLED": "true", "FREE_TIER_VERIFIED": "true"}):
            self.assertEqual(chat_disabled().status_code, 503)
        self.assertEqual(health(), {"status": "ok"})


if __name__ == "__main__":
    unittest.main()
