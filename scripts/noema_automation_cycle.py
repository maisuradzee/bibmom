#!/usr/bin/env python3
"""Run NOEMA's scheduled repository-health cycle without changing research status.

This is an integrity/build monitor, not an AI literature-search agent. It validates
research records, builds the safe static site, and writes a machine-readable report.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_step(name: str, command: list[str]) -> dict[str, object]:
    print(f"\n=== {name} ===", flush=True)
    completed = subprocess.run(command, cwd=ROOT, text=True, check=False)
    result = {"name": name, "command": command, "returncode": completed.returncode}
    if completed.returncode:
        raise RuntimeError(f"{name} failed with exit code {completed.returncode}")
    return result


def main() -> int:
    report: dict[str, object] = {
        "system": "NOEMA",
        "cycle_type": "scheduled_integrity_and_build",
        "started_at": datetime.now(timezone.utc).isoformat(),
        "commit_sha": os.environ.get("GITHUB_SHA", "local"),
        "research_generation": False,
        "publication_changed": False,
        "steps": [],
    }
    try:
        steps = [
            ("draft_integrity", [sys.executable, "scripts/validate_drafts.py"]),
            ("public_catalogue_integrity", [sys.executable, "scripts/validate_research.py"]),
            ("safe_static_site_build", [sys.executable, "scripts/build_site.py", "--output", "_site"]),
        ]
        for name, command in steps:
            report["steps"].append(run_step(name, command))
        catalogue = json.loads((ROOT / "data" / "research.json").read_text(encoding="utf-8"))
        items = catalogue.get("research", [])
        report["catalogue"] = {
            "total": len(items),
            "preliminary": sum(item.get("status") == "preliminary" for item in items),
            "published": sum(item.get("status") == "published" for item in items),
            "updated_at": catalogue.get("updated_at"),
        }
        report["result"] = "success"
    except Exception as exc:
        report["result"] = "failure"
        report["error"] = str(exc)
        print(f"NOEMA automation cycle failed: {exc}", file=sys.stderr)
    report["finished_at"] = datetime.now(timezone.utc).isoformat()
    output = ROOT / "noema-automation-report.json"
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as stream:
            stream.write("# NOEMA automation cycle\n\n")
            stream.write(f"- Result: **{report['result']}**\n")
            stream.write(f"- Commit: `{report['commit_sha']}`\n")
            stream.write("- Research generation: **not enabled in this cycle**\n")
            stream.write("- Publication changes: **none**\n")
            if "catalogue" in report:
                counts = report["catalogue"]
                stream.write(f"- Catalogue: {counts['total']} total; {counts['preliminary']} preliminary; {counts['published']} published\n")
            if "error" in report:
                stream.write(f"- Error: `{report['error']}`\n")
    return 0 if report["result"] == "success" else 1


if __name__ == "__main__":
    raise SystemExit(main())
