#!/usr/bin/env python3
"""Orchestrator for tech-stack due-diligence deterministic analysis scripts.

Discovers which sub-scripts are relevant for the supplied repository, runs them,
and writes a consolidated evidence manifest. All sub-scripts are expected to use
only the Python standard library and to accept `--output <path>`.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent

SCRIPTS = [
    {
        "name": "repository_profile",
        "script": "analyze_repository.py",
        "always": True,
    },
    {
        "name": "dependency_inventory",
        "script": "inventory_dependencies.py",
        "always": True,
    },
    {
        "name": "bus_factor",
        "script": "calculate_bus_factor.py",
        "always": False,
        "requires_dir": ".git",
    },
    {
        "name": "license_inspection",
        "script": "inspect_licenses.py",
        "always": True,
    },
    {
        "name": "secret_scan",
        "script": "check_secrets.py",
        "always": True,
    },
    {
        "name": "container_inspection",
        "script": "inspect_containers.py",
        "always": False,
        "requires_file": ["Dockerfile", "docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml"],
    },
    {
        "name": "iac_coverage",
        "script": "check_iac_coverage.py",
        "always": True,
    },
    {
        "name": "api_surface",
        "script": "map_api_surface.py",
        "always": True,
    },
    {
        "name": "migration_consistency",
        "script": "check_migration_consistency.py",
        "always": True,
    },
    {
        "name": "test_coverage",
        "script": "analyze_test_coverage.py",
        "always": True,
    },
    {
        "name": "model_artifacts",
        "script": "inventory_model_artifacts.py",
        "always": True,
    },
]


def should_run(entry: dict[str, Any], repo: Path) -> bool:
    if entry.get("always"):
        return True
    if "requires_dir" in entry:
        return (repo / entry["requires_dir"]).is_dir()
    if "requires_file" in entry:
        names = entry["requires_file"]
        if isinstance(names, str):
            names = [names]
        return any((repo / name).is_file() for name in names)
    return True


def run_script(repo: Path, script: str) -> dict[str, Any]:
    path = ROOT / script
    if not path.is_file():
        return {"status": "missing", "error": f"Script not found: {path}"}
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as tmp:
        output = Path(tmp.name)
    try:
        result = subprocess.run(
            [sys.executable, str(path), str(repo), "--output", str(output)],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if result.returncode != 0 and not output.exists():
            return {
                "status": "failed",
                "exit_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
            }
        data = json.loads(output.read_text(encoding="utf-8"))
        data["status"] = "success"
        return data
    except subprocess.TimeoutExpired:
        return {"status": "timeout", "error": "Script exceeded 120 seconds"}
    except Exception as exc:
        return {"status": "error", "error": str(exc)}
    finally:
        try:
            output.unlink(missing_ok=True)
        except Exception:
            pass


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--output", default="evidence-manifest.json")
    args = parser.parse_args()
    repo = Path(args.root).resolve()

    manifest: dict[str, Any] = {
        "root": str(repo),
        "limitations": [
            "Heuristic signal generation only; presence of a file does not prove control effectiveness.",
            "No external vulnerability databases or cloud APIs are contacted by default.",
            "Coverage and bus-factor estimates are proxies that require human interpretation.",
        ],
        "scripts": [],
    }

    for entry in SCRIPTS:
        if not should_run(entry, repo):
            manifest["scripts"].append({
                "name": entry["name"],
                "script": entry["script"],
                "ran": False,
                "reason": "not triggered by repository signals",
            })
            continue
        result = run_script(repo, entry["script"])
        manifest["scripts"].append({
            "name": entry["name"],
            "script": entry["script"],
            "ran": True,
            "result": result,
        })

    Path(args.output).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "root": str(repo),
        "scripts_run": sum(1 for s in manifest["scripts"] if s.get("ran")),
        "scripts_skipped": sum(1 for s in manifest["scripts"] if not s.get("ran")),
        "output": str(Path(args.output).resolve()),
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
