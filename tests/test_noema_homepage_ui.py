from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HTML_PATH = ROOT / "index.html"


class NoemaHomepageUiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = HTML_PATH.read_text(encoding="utf-8")

    def test_search_field_precedes_chat_panel(self) -> None:
        search = self.html.index('id="noema-search-form"')
        chat = self.html.index('id="noema-chat-form"')
        self.assertLess(search, chat)

    def test_search_and_chat_controls_have_unique_ids(self) -> None:
        ids = re.findall(r'\bid="([^"]+)"', self.html)
        self.assertEqual(len(ids), len(set(ids)))
        for element_id in (
            "noema-search-input",
            "noema-search-results",
            "noema-chat-log",
            "noema-chat-input",
            "noema-chat-send",
            "noema-chat-status",
            "noema-api-base",
            "noema-api-token",
        ):
            self.assertIn(element_id, ids)

    def test_chat_remains_disabled_until_explicit_activation(self) -> None:
        self.assertIn('id="noema-chat-input"', self.html)
        self.assertRegex(self.html, r'<input[^>]*id="noema-chat-input"[^>]*disabled')
        self.assertRegex(self.html, r'<button[^>]*id="noema-chat-send"[^>]*disabled')
        self.assertIn("const CHAT_ACTIVATION_ENABLED = false;", self.html)
        self.assertIn("ჩატის გააქტიურება გადადებულია", self.html)
        self.assertIn("api('/api/v1/chat'", self.html)

    def test_chat_posts_only_to_authenticated_noema_api(self) -> None:
        self.assertIn("api('/api/v1/chat'", self.html)
        self.assertIn("headers: authHeaders({ 'Content-Type': 'application/json' })", self.html)
        self.assertIn("window.addEventListener('pagehide'", self.html)
        self.assertIn("tokenInput.value = '';", self.html)

    def test_search_ranks_title_hits_and_links_to_the_matched_item(self) -> None:
        self.assertIn("const targetLink = card.querySelector('a[href]');", self.html)
        self.assertIn("href: targetLink ? targetLink.getAttribute('href')", self.html)
        self.assertIn("title.startsWith(term)", self.html)
        self.assertIn("localeCompare(b.entry.title, 'ka-GE')", self.html)
        self.assertIn("noema:research-index-ready", self.html)
        self.assertIn("noema:discussion-index-ready", self.html)

    def test_provider_secret_is_not_embedded_in_static_website(self) -> None:
        self.assertNotIn("OPENAI_API_KEY", self.html)
        self.assertNotIn("api.openai.com/v1/responses", self.html)

    def test_search_matches_all_words_and_uses_dom_text(self) -> None:
        self.assertIn("query.split(/\\s+/)", self.html)
        self.assertIn("entry.title + ' ' + entry.text", self.html)
        self.assertIn("name.textContent", self.html)


if __name__ == "__main__":
    unittest.main()
