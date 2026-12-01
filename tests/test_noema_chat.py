from __future__ import annotations

import json
import os
import unittest
from io import BytesIO
from unittest.mock import patch
from urllib.error import HTTPError

from noema_core.chat import (
    ChatConfigurationError,
    ChatProviderError,
    create_chat_reply,
)


class FakeResponse:
    def __init__(self, payload: dict) -> None:
        self.data = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False

    def read(self, size: int = -1) -> bytes:
        return self.data[:size]


class NoemaChatClientTests(unittest.TestCase):
    def test_calls_responses_api_with_server_key_and_non_persistent_request(self) -> None:
        response = FakeResponse({
            "id": "resp_test",
            "status": "completed",
            "output": [{
                "type": "message",
                "role": "assistant",
                "content": [{"type": "output_text", "text": "გამარჯობა, NOEMA აქ არის."}],
            }],
        })
        environment = {
            "OPENAI_API_KEY": "sk-test-only-not-a-real-secret-key",
            "OPENAI_MODEL": "gpt-6.2-sol",
            "OPENAI_TIMEOUT_SECONDS": "30",
        }
        history = [{"role": "user", "content": "რა არის NOEMA?"}]
        with patch.dict(os.environ, environment, clear=True):
            with patch("noema_core.chat.urllib.request.urlopen", return_value=response) as mocked:
                reply = create_chat_reply("გააგრძელე", history)

        self.assertEqual(reply, "გამარჯობა, NOEMA აქ არის.")
        request = mocked.call_args.args[0]
        payload = json.loads(request.data.decode("utf-8"))
        self.assertEqual(request.full_url, "https://api.openai.com/v1/responses")
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.get_header("Authorization"), "Bearer sk-test-only-not-a-real-secret-key")
        self.assertEqual(payload["model"], "gpt-6.2-sol")
        self.assertFalse(payload["store"])
        self.assertEqual(payload["input"][0]["role"], "developer")
        self.assertIn("Respond in Georgian by default", payload["input"][0]["content"])
        self.assertEqual(payload["input"][1], history[0])
        self.assertEqual(payload["input"][-1], {"role": "user", "content": "გააგრძელე"})
        self.assertEqual(payload["reasoning"]["effort"], "medium")
        self.assertNotIn("instructions", payload)
        self.assertEqual(mocked.call_args.kwargs["timeout"], 30.0)

    def test_requires_server_side_api_key(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ChatConfigurationError):
                create_chat_reply("Hello")

    def test_rejects_invalid_timeout_configuration(self) -> None:
        with patch.dict(os.environ, {
            "OPENAI_API_KEY": "sk-test-only-not-a-real-secret-key",
            "OPENAI_TIMEOUT_SECONDS": "2",
        }, clear=True):
            with self.assertRaises(ChatConfigurationError):
                create_chat_reply("Hello")

    def test_provider_http_errors_do_not_expose_upstream_response_body(self) -> None:
        error = HTTPError(
            "https://api.openai.com/v1/responses",
            429,
            "rate limited",
            hdrs=None,
            fp=BytesIO(b'{"error":{"message":"private upstream detail"}}'),
        )
        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-test-only-not-a-real-secret-key"}, clear=True):
            with patch("noema_core.chat.urllib.request.urlopen", side_effect=error):
                with self.assertRaises(ChatProviderError) as raised:
                    create_chat_reply("Hello")
        self.assertNotIn("private upstream detail", str(raised.exception))

    def test_rejects_empty_assistant_output(self) -> None:
        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-test-only-not-a-real-secret-key"}, clear=True):
            with patch("noema_core.chat.urllib.request.urlopen", return_value=FakeResponse({"output": []})):
                with self.assertRaises(ChatProviderError):
                    create_chat_reply("Hello")


if __name__ == "__main__":
    unittest.main()
