#!/usr/bin/env python3
"""Generate an offline repository profile for technical due diligence."""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter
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

SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "vendor", ".venv", "venv", "dist", "build", "target", "coverage", "__pycache__"}
EXTENSIONS = {
    ".py": "Python", ".js": "JavaScript", ".jsx": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript",
    ".go": "Go", ".rs": "Rust", ".java": "Java", ".kt": "Kotlin", ".kts": "Kotlin", ".cs": "C#",
    ".rb": "Ruby", ".php": "PHP", ".swift": "Swift", ".m": "Objective-C", ".mm": "Objective-C++",
    ".c": "C", ".h": "C/C++ Header", ".cc": "C++", ".cpp": "C++", ".hpp": "C++ Header",
    ".sql": "SQL", ".sh": "Shell", ".bash": "Shell", ".ps1": "PowerShell", ".tf": "Terraform",
    ".yaml": "YAML", ".yml": "YAML", ".json": "JSON", ".toml": "TOML", ".md": "Markdown",
}
TEST_PATTERNS = (re.compile(r"(^|/)(tests?|specs?)(/|$)", re.I), re.compile(r"(^|[._-])(test|spec)([._-]|$)", re.I))
GENERATED_MARKERS = ("generated file", "do not edit", "code generated")


def git(root: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True, timeout=20)
        return result.stdout.strip()
    except Exception:
        return None


def is_binary(path: Path) -> bool:
    try:
        return b"\0" in path.read_bytes()[:4096]
    except OSError:
        return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT_DIR / "repository-analysis.json"))
    parser.add_argument("--max-file-bytes", type=int, default=2_000_000)
    args = parser.parse_args()
    root = Path(args.root).resolve()
    language_files: Counter[str] = Counter(); language_lines: Counter[str] = Counter()
    total_files = total_lines = test_files = doc_files = todo_count = 0
    large_files: list[dict[str, Any]] = []; generated_files = 0
    config_signals: dict[str, list[str]] = {"ci": [], "containers": [], "iac": [], "dependency_manifests": [], "observability": []}
    signal_names = {
        "ci": {".github/workflows", ".gitlab-ci.yml", "Jenkinsfile", "azure-pipelines.yml", ".circleci"},
        "containers": {"Dockerfile", "docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml"},
        "iac": {"terraform", "pulumi", "cloudformation", "serverless.yml", "serverless.yaml", "cdk.json"},
        "dependency_manifests": {"package.json", "pyproject.toml", "requirements.txt", "go.mod", "Cargo.toml", "pom.xml", "Gemfile"},
        "observability": {"prometheus.yml", "grafana", "datadog", "sentry.properties", "otel", "opentelemetry"},
    }
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        rel_text = rel.as_posix()
        for category, markers in signal_names.items():
            if any(marker.lower() in rel_text.lower() for marker in markers):
                if rel_text not in config_signals[category]: config_signals[category].append(rel_text)
        if not path.is_file():
            continue
        total_files += 1
        try: size = path.stat().st_size
        except OSError: continue
        if size > args.max_file_bytes:
            large_files.append({"path": rel_text, "bytes": size})
            continue
        language = EXTENSIONS.get(path.suffix.lower())
        if not language or is_binary(path):
            continue
        try: text = path.read_text(encoding="utf-8", errors="replace")
        except OSError: continue
        lines = text.count("\n") + (1 if text else 0)
        total_lines += lines; language_files[language] += 1; language_lines[language] += lines
        lowered = text[:500].lower()
        if any(marker in lowered for marker in GENERATED_MARKERS): generated_files += 1
        if any(pattern.search(rel_text) for pattern in TEST_PATTERNS): test_files += 1
        if path.suffix.lower() == ".md" or path.name.lower().startswith("readme"): doc_files += 1
        todo_count += len(re.findall(r"\b(?:TODO|FIXME|HACK|XXX)\b", text, re.I))
    contributors = git(root, "shortlog", "-sne", "--all")
    commit_count = git(root, "rev-list", "--count", "HEAD")
    last_commit = git(root, "log", "-1", "--format=%cI")
    branch = git(root, "rev-parse", "--abbrev-ref", "HEAD")
    def framework_from_signals() -> list[str]:
        frameworks: list[str] = []
        all_signals = [s for v in config_signals.values() for s in v]
        joined = ",".join(all_signals).lower()
        if "requirements.txt" in joined or "pyproject.toml" in joined:
            frameworks.append("python")
        if "package.json" in joined:
            frameworks.append("node-js")
        if "go.mod" in joined:
            frameworks.append("go")
        if "cargo.toml" in joined:
            frameworks.append("rust")
        if "pom.xml" in joined:
            frameworks.append("java-maven")
        if "gemfile" in joined:
            frameworks.append("ruby")
        return frameworks

    stack_manifest = {
        "languages": [{"name": lang["language"], "share": lang["line_share"]} for lang in sorted(
            [
                {"language": lang, "files": language_files[lang], "lines": language_lines[lang], "line_share": round(language_lines[lang] / total_lines, 4) if total_lines else 0}
                for lang in sorted(language_lines, key=language_lines.get, reverse=True)
            ],
            key=lambda x: x["line_share"], reverse=True,
        )],
        "frameworks_inferred": framework_from_signals(),
        "infrastructure": {
            "ci_cd": config_signals.get("ci", []),
            "containers": config_signals.get("containers", []),
            "iac": config_signals.get("iac", []),
            "observability": config_signals.get("observability", []),
        },
        "dependencies": {
            "manifests": config_signals.get("dependency_manifests", []),
        },
        "notes": [
            "Inferred from repository contents only.",
            "Does not represent runtime architecture or deployed services.",
        ],
    }

    payload = {
        "root": str(root),
        "limitations": [
            "Line counts are physical lines, not semantic complexity measurements.",
            "Test-file presence does not establish coverage or test quality.",
            "Configuration-file presence does not establish operational effectiveness.",
            "Generated and vendored content may not be fully identifiable.",
        ],
        "summary": {
            "files_seen": total_files, "text_lines": total_lines, "test_files": test_files, "documentation_files": doc_files,
            "todo_fixme_markers": todo_count, "generated_files_detected": generated_files, "large_files_skipped": len(large_files),
            "git_commit_count": int(commit_count) if commit_count and commit_count.isdigit() else None,
            "git_last_commit": last_commit, "git_branch": branch,
            "git_contributor_records": len(contributors.splitlines()) if contributors else None,
        },
        "stack_manifest": stack_manifest,
        "languages": [
            {"language": lang, "files": language_files[lang], "lines": language_lines[lang], "line_share": round(language_lines[lang] / total_lines, 4) if total_lines else 0}
            for lang in sorted(language_lines, key=language_lines.get, reverse=True)
        ],
        "configuration_signals": {k: sorted(v) for k, v in config_signals.items()},
        "large_files_skipped": sorted(large_files, key=lambda x: x["bytes"], reverse=True)[:100],
        "git_contributors_raw": contributors.splitlines()[:100] if contributors else [],
    }
    _ensure_parent(Path(args.output)).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())