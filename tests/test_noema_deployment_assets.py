from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class NoemaDeploymentAssetsTests(unittest.TestCase):
    def test_backend_verifier_compiles_without_executing(self) -> None:
        script = ROOT / "deploy" / "verify-noema-backend.py"
        result = subprocess.run(
            [sys.executable, "-m", "py_compile", str(script)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_verifier_checks_private_config_and_services_without_echoing_secrets(self) -> None:
        content = (ROOT / "deploy" / "verify-noema-backend.py").read_text(encoding="utf-8")
        for required in (
            "/etc/noema/noema-upload.env",
            "NOEMA_UPLOAD_TOKEN",
            "OPENAI_API_KEY",
            "NOEMA_CORS_ORIGINS",
            "noema-upload-api.service",
            "noema.service",
            "127.0.0.1:8766/health",
            "stat.st_uid != 0",
        ):
            self.assertIn(required, content)
        self.assertNotIn("print(api_key)", content)
        self.assertNotIn("print(token)", content)

    def test_caddy_only_proxies_api_paths_to_loopback(self) -> None:
        content = (ROOT / "deploy" / "Caddyfile.example").read_text(encoding="utf-8")
        self.assertIn("@api path /api/*", content)
        self.assertIn("reverse_proxy 127.0.0.1:8766", content)
        self.assertIn('respond "not found" 404', content)
        self.assertNotIn("0.0.0.0:8766", content)
        self.assertNotIn("request_body", content)

    def test_georgian_backend_runbook_covers_production_boundaries(self) -> None:
        content = (ROOT / "docs" / "NOEMA_BACKEND_DEPLOYMENT_GE.md").read_text(encoding="utf-8")
        for required in (
            "PR ჯერ Draft-ია",
            "NOEMA_UPLOAD_TOKEN",
            "OPENAI_API_KEY",
            "NOEMA_CORS_ORIGINS",
            "root:root",
            "owner-only",
            "/var/lib/noema",
            "rollback",
        ):
            self.assertIn(required, content)


if __name__ == "__main__":
    unittest.main()
