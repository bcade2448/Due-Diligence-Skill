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

# Default outputs land in ./.diligence/ rather than the caller's working
# directory. These scripts are routinely pointed at a repository under review,
# and writing analysis artifacts into someone else's tree is both surprising and
# a source of accidental commits.
DEFAULT_OUTPUT_DIR = Path(".diligence")


def _ensure_parent(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    return path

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


def should_run(entry: dict[str, Any], repo: Path) -> tuple[bool, str]:
    """Return (run, reason). The reason is recorded verbatim in the manifest.

    A skip reason must say which precondition failed. "not triggered by
    repository signals" was previously emitted for every skip, which sent at
    least one reviewer looking in the wrong place: the real cause was that .git
    is a FILE, not a directory, in a git worktree.
    """
    if entry.get("always"):
        return True, "always"
    if "requires_dir" in entry:
        target = entry["requires_dir"]
        # .git is a file in worktrees and submodules, so exists() not is_dir().
        if (repo / target).exists():
            return True, f"{target} present"
        return False, f"precondition not met: {target} not found at repository root"
    if "requires_file" in entry:
        names = entry["requires_file"]
        if isinstance(names, str):
            names = [names]
        found = [n for n in names if (repo / n).is_file()]
        if found:
            return True, f"{found[0]} present"
        return False, (
            f"precondition not met: none of {', '.join(names)} at repository root. "
            "Nested files are not detected; run this script directly against the "
            "subdirectory if the project keeps them elsewhere."
        )
    return True, "no precondition"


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
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT_DIR / "evidence-manifest.json"))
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
        run, reason = should_run(entry, repo)
        if not run:
            manifest["scripts"].append({
                "name": entry["name"],
                "script": entry["script"],
                "ran": False,
                "reason": reason,
            })
            continue
        result = run_script(repo, entry["script"])
        manifest["scripts"].append({
            "name": entry["name"],
            "script": entry["script"],
            "ran": True,
            "result": result,
        })

    _ensure_parent(Path(args.output)).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    skipped = [s for s in manifest["scripts"] if not s.get("ran")]
    failed = [s for s in manifest["scripts"]
              if s.get("ran") and (s.get("result") or {}).get("status") != "success"]
    print(json.dumps({
        "root": str(repo),
        "scripts_run": len(manifest["scripts"]) - len(skipped),
        "scripts_skipped": len(skipped),
        "output": str(Path(args.output).resolve()),
    }, indent=2))
    # Skips and failures are surfaced on stderr as well as in the manifest. A
    # silently absent analysis reads downstream as "nothing to report", which is
    # the opposite of what a skip means.
    for s in skipped:
        print(f"SKIPPED {s['name']}: {s['reason']}", file=sys.stderr)
    for s in failed:
        r = s.get("result") or {}
        print(f"FAILED  {s['name']}: {r.get('status')} {r.get('error', '')}".rstrip(), file=sys.stderr)
    if skipped or failed:
        print(
            f"\n{len(skipped)} skipped, {len(failed)} failed. Review these before "
            "treating the manifest as complete coverage.",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())