from __future__ import annotations

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class NoemaDeploymentAssetsTests(unittest.TestCase):
    def test_backend_verifier_does_not_require_chat_provider_key(self) -> None:
        script = ROOT / "deploy" / "verify-noema-backend.py"
        spec = importlib.util.spec_from_file_location("noema_backend_verifier", script)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertFalse(module.chat_provider_is_configured({
            "NOEMA_UPLOAD_TOKEN": "a" * 64,
            "NOEMA_CORS_ORIGINS": "https://example.test",
        }))
        self.assertTrue(module.chat_provider_is_configured({
            "OPENAI_API_KEY": "sk-" + "a" * 40,
        }))
        with self.assertRaises(ValueError):
            module.chat_provider_is_configured({"OPENAI_API_KEY": "REPLACE_WITH_KEY"})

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


    def test_render_container_keeps_api_loopback_and_shared_persistent_state(self) -> None:
        dockerfile = (ROOT / "deploy" / "render" / "Dockerfile").read_text(encoding="utf-8")
        entrypoint = (ROOT / "deploy" / "render" / "entrypoint.sh").read_text(encoding="utf-8")
        proxy = (ROOT / "deploy" / "render" / "Caddyfile").read_text(encoding="utf-8")
        blueprint = (ROOT / "render.yaml").read_text(encoding="utf-8")
        self.assertIn("COPY noema_core/ /app/noema_core/", dockerfile)
        self.assertIn("127.0.0.1 --port 8766", entrypoint)
        self.assertIn("NOEMA_JOBS_DB", entrypoint)
        self.assertIn("NOEMA_INTAKE_DIR", entrypoint)
        self.assertIn("reverse_proxy 127.0.0.1:8766", proxy)
        self.assertIn("healthCheckPath: /healthz", blueprint)
        self.assertIn("mountPath: /var/lib/noema", blueprint)
        self.assertIn("sizeGB: 10", blueprint)
        self.assertIn("autoDeploy: false", blueprint)
        self.assertIn("sync: false", blueprint)
        self.assertNotIn("key: OPENAI_API_KEY", blueprint)
        env_example = (ROOT / "deploy" / "noema-upload.env.example").read_text(encoding="utf-8")
        self.assertNotIn("OPENAI_API_KEY=", env_example)
        self.assertNotIn("0.0.0.0:8766", entrypoint + proxy)

    def test_render_entrypoint_has_valid_bash_syntax(self) -> None:
        script = ROOT / "deploy" / "render" / "entrypoint.sh"
        result = subprocess.run(
            ["bash", "-n", str(script)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)


    def test_render_runbook_documents_billing_and_secret_boundaries(self) -> None:
        content = (ROOT / "docs" / "NOEMA_RENDER_DEPLOYMENT_GE.md").read_text(encoding="utf-8")
        for required in (
            "need_payment_info",
            "Persistent Disk",
            "NOEMA_UPLOAD_TOKEN",
            "NOEMA_CORS_ORIGINS",
            "OPENAI_API_KEY",
            "owner-only",
            "auto deploy",
            "ჩატის გააქტიურება განზრახ გადადებულია",
            "OPENAI_API_KEY ჯერ არ შეავსოთ",
            "არ ჩაატაროთ live AI chat smoke test",
        ):
            self.assertIn(required, content)

if __name__ == "__main__":
    unittest.main()
