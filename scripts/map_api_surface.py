#!/usr/bin/env python3
"""Map the API surface declared in source code for common web frameworks.

Heuristic extraction of routes, endpoints, and handler signatures from Express,
FastAPI, Flask, Django, and Spring Boot files. Results are indicative only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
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

SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "vendor", ".venv", "venv", "dist", "build", "target", "__pycache__"}

# Framework-specific patterns. Order matters for labeling.
FRAMEWORKS = [
    (
        "fastapi",
        re.compile(
            r"@(?:app|router)\.(get|post|put|patch|delete|head|options|websocket)\s*\(\s*[r\"']([^\"']+)[\"']",
            re.I,
        ),
        ".py",
    ),
    (
        "flask",
        re.compile(
            r"@(?:app|blueprint|bp)\.(route|get|post|put|patch|delete|head|options)\s*\(\s*[r\"']([^\"']+)[\"']",
            re.I,
        ),
        ".py",
    ),
    (
        "django",
        re.compile(r"path\s*\(\s*[r\"']([^\"']+)[\"']\s*,\s*([^,)]+)"),
        ".py",
    ),
    (
        "express",
        re.compile(
            r"(?:app|router)\.(get|post|put|patch|delete|head|options|all|use)\s*\(\s*[r\"']([^\"']+)[\"']",
            re.I,
        ),
        ".js",
    ),
    (
        "express-ts",
        re.compile(
            r"(?:app|router)\.(get|post|put|patch|delete|head|options|all|use)\s*\(\s*[r\"']([^\"']+)[\"']",
            re.I,
        ),
        ".ts",
    ),
    (
        "spring",
        re.compile(
            r"@(?:RequestMapping|GetMapping|PostMapping|PutMapping|PatchMapping|DeleteMapping|HeadMapping|OptionsMapping)\s*\(\s*(?:value\s*=\s*)?[\"']([^\"']+)[\"']",
            re.I,
        ),
        ".java",
    ),
]


def detect_framework(path: Path) -> str | None:
    text = path.read_text(encoding="utf-8", errors="replace")
    for name, pattern, ext in FRAMEWORKS:
        if path.suffix.lower() == ext and pattern.search(text):
            return name
    return None


def extract_routes(path: Path, framework: str) -> list[dict[str, str]]:
    text = path.read_text(encoding="utf-8", errors="replace")
    routes = []
    for name, pattern, ext in FRAMEWORKS:
        if framework != name:
            continue
        for match in pattern.finditer(text):
            if framework == "django":
                routes.append({"method": "varies", "path": match.group(1), "handler": match.group(2).strip()})
            else:
                routes.append({"method": match.group(1).upper() if framework != "spring" else "varies", "path": match.group(2)})
    return routes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT_DIR / "api-surface.json"))
    args = parser.parse_args()
    root = Path(args.root).resolve()

    files_by_framework: dict[str, list[str]] = {}
    routes: list[dict[str, Any]] = []

    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if not path.is_file():
            continue
        if path.suffix.lower() not in {".py", ".js", ".ts", ".java"}:
            continue
        try:
            framework = detect_framework(path)
        except OSError:
            continue
        if not framework:
            continue
        files_by_framework.setdefault(framework, []).append(rel.as_posix())
        for route in extract_routes(path, framework):
            routes.append({"file": rel.as_posix(), "framework": framework, **route})

    # Simple deduplication by method+path+framework
    seen = set()
    unique_routes = []
    for r in routes:
        key = (r.get("framework"), r.get("method"), r.get("path"))
        if key not in seen:
            seen.add(key)
            unique_routes.append(r)

    payload = {
        "root": str(root),
        "limitations": [
            "Heuristic regex extraction; misses dynamically registered routes.",
            "Method detection is approximate, especially for Flask and Django.",
            "Nested blueprints/routers and prefixes are not resolved.",
            "Does not inspect actual runtime behavior or authentication enforcement.",
        ],
        "summary": {
            "frameworks_detected": sorted(files_by_framework.keys()),
            "files_with_routes": sum(len(v) for v in files_by_framework.values()),
            "unique_routes_extracted": len(unique_routes),
        },
        "files_by_framework": files_by_framework,
        "routes": unique_routes,
    }
    _ensure_parent(Path(args.output)).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())