#!/usr/bin/env python3
"""Detect infrastructure-as-code coverage signals in a repository.

This is a heuristic, repository-only scan. It does not query cloud APIs or compare
against actual deployed resources.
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

IAC_FILES = {
    "terraform": re.compile(r"\.tf$"),
    "pulumi": re.compile(r"(Pulumi\.|index\.ts|index\.py|index\.go)"),
    "cloudformation": re.compile(r"(template\.yaml|template\.json|\.cf\.json|\.cf\.yaml)$"),
    "serverless": re.compile(r"serverless\.(yml|yaml|json)$"),
    "arm": re.compile(r"\.json$"),  # Bicep/ARM heuristic below
    "cdk": re.compile(r"cdk\.json$"),
}

MANIFEST_FILES = {
    "kubernetes": re.compile(r"(\.yaml|\.yml)$"),
    "helm": re.compile(r"Chart\.yaml$"),
    "ansible": re.compile(r"\.yml$|\.yaml$"),
    "puppet": re.compile(r"\.pp$"),
    "chef": re.compile(r"\.rb$"),
}


def looks_like_arm(text: str) -> bool:
    return '"$schema"' in text and ('deploymentTemplate' in text.lower() or 'resources' in text.lower())


def looks_like_kubernetes(text: str) -> bool:
    return "apiVersion:" in text and "kind:" in text


def looks_like_ansible(text: str) -> bool:
    return "hosts:" in text and ("tasks:" in text or "roles:" in text)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT_DIR / "iac-coverage.json"))
    args = parser.parse_args()
    root = Path(args.root).resolve()

    iac_counts: dict[str, int] = {name: 0 for name in IAC_FILES}
    manifest_counts: dict[str, int] = {name: 0 for name in MANIFEST_FILES}
    iac_files: list[dict[str, Any]] = []
    manifest_files: list[dict[str, Any]] = []
    arm_candidates = []
    kubernetes_candidates = []
    ansible_candidates = []

    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if not path.is_file():
            continue
        rel_text = rel.as_posix()
        for name, pattern in IAC_FILES.items():
            if pattern.search(rel_text):
                iac_counts[name] += 1
                iac_files.append({"type": name, "path": rel_text})
        for name, pattern in MANIFEST_FILES.items():
            if pattern.search(rel_text):
                try:
                    text = path.read_text(encoding="utf-8", errors="replace")
                except OSError:
                    continue
                if name == "kubernetes" and looks_like_kubernetes(text):
                    manifest_counts[name] += 1
                    manifest_files.append({"type": name, "path": rel_text})
                    kubernetes_candidates.append(rel_text)
                elif name == "ansible" and looks_like_ansible(text):
                    manifest_counts[name] += 1
                    manifest_files.append({"type": name, "path": rel_text})
                    ansible_candidates.append(rel_text)
                elif name == "helm" and "apiVersion:" in text:
                    manifest_counts[name] += 1
                    manifest_files.append({"type": name, "path": rel_text})
        if rel_text.lower().endswith(".json") and iac_counts["arm"] == 0:
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
                if looks_like_arm(text):
                    arm_candidates.append(rel_text)
            except OSError:
                pass

    if arm_candidates:
        iac_counts["arm"] = len(arm_candidates)
        for path in arm_candidates:
            iac_files.append({"type": "arm", "path": path})

    has_any_iac = any(iac_counts.values()) or any(manifest_counts.values())

    payload = {
        "root": str(root),
        "limitations": [
            "Repository-only scan; no cloud API comparison is performed.",
            "Counts are heuristic and may include sample or test files.",
            "Coverage does not imply correctness, drift absence, or production usage.",
        ],
        "summary": {
            "has_iac_signals": has_any_iac,
            "iac_files_by_type": {k: v for k, v in iac_counts.items() if v},
            "manifest_files_by_type": {k: v for k, v in manifest_counts.items() if v},
            "total_iac_files": len(iac_files),
            "total_manifest_files": len(manifest_files),
        },
        "iac_files": iac_files,
        "manifest_files": manifest_files,
    }
    _ensure_parent(Path(args.output)).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())