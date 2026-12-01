#!/usr/bin/env python3
"""Post-deployment NOEMA backend verifier; never prints secret values."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = Path(os.environ.get("NOEMA_ENV_FILE", "/etc/noema/noema-upload.env"))


def fail(message: str) -> None:
    print("NOEMA verification failed: " + message, file=sys.stderr)
    raise SystemExit(1)


def read_environment(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, sep, value = line.partition("=")
        if not sep or not re.fullmatch(r"[A-Z_][A-Z0-9_]*", key):
            fail("invalid environment-file syntax on line " + str(number))
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if "\n" in value or "\r" in value:
            fail("invalid environment value on line " + str(number))
        values[key] = value
    return values


def chat_provider_is_configured(values: dict[str, str]) -> bool:
    """Return whether a valid optional chat key is present.

    File intake and structural audit do not depend on the AI chat provider.
    An absent key is the expected state while chat activation is deferred.
    """
    api_key = values.get("OPENAI_API_KEY", "")
    if not api_key:
        return False
    if len(api_key) < 20 or any(x in api_key for x in ("REPLACE_WITH", "YOUR_", "CHANGE_ME")):
        raise ValueError("OPENAI_API_KEY is present but invalid or still contains a placeholder")
    return True


def main() -> int:
    if os.name != "posix" or not Path("/run/systemd/system").exists():
        fail("Linux with systemd is required")
    if os.geteuid() != 0:
        fail("run with sudo/root so ownership and systemd can be checked")
    if not (ROOT / "noema_core").is_dir():
        fail("repository root was not found")
    if not ENV_FILE.is_file() or ENV_FILE.is_symlink():
        fail("the protected environment file is missing or is a symlink")
    stat = ENV_FILE.stat()
    if stat.st_uid != 0:
        fail("the environment file must be owned by root")
    if stat.st_mode & 0o777 not in (0o400, 0o600):
        fail("the environment file must have mode 0400 or 0600")

    values = read_environment(ENV_FILE)
    token = values.get("NOEMA_UPLOAD_TOKEN", "")
    if len(token) < 32 or any(x in token for x in ("REPLACE_WITH", "CHANGE_ME")):
        fail("NOEMA_UPLOAD_TOKEN is missing, a placeholder, or shorter than 32 characters")

    try:
        chat_configured = chat_provider_is_configured(values)
    except ValueError as exc:
        fail(str(exc))

    origins = [x.strip() for x in values.get("NOEMA_CORS_ORIGINS", "").split(",") if x.strip()]
    if not origins:
        fail("NOEMA_CORS_ORIGINS must contain the exact HTTPS website origin")
    for origin in origins:
        parsed = urlsplit(origin)
        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or "*" in parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.path not in ("", "/")
            or parsed.query
            or parsed.fragment
        ):
            fail("NOEMA_CORS_ORIGINS contains an invalid origin; use exact HTTPS origins only")

    for unit in ("noema.service", "noema-upload-api.service"):
        result = subprocess.run(
            ["systemctl", "is-active", "--quiet", unit],
            check=False,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            fail(unit + " is not active")

    try:
        with urlopen("http://127.0.0.1:8766/health", timeout=5) as response:
            health = json.loads(response.read(8192).decode("utf-8"))
    except (OSError, URLError, ValueError) as exc:
        fail("local API health check failed (" + type(exc).__name__ + ")")
    if health.get("healthy") is not True:
        fail("local API health endpoint did not return healthy=true")

    print("Protected environment configuration: OK")
    print("NOEMA worker and API services: active")
    print("Loopback API health: healthy")
    print(
        "AI chat provider: configured"
        if chat_configured
        else "AI chat provider: not configured (activation deferred)"
    )
    print("NOEMA backend verification passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
