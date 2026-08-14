#!/usr/bin/env python3
"""Inspect container-related files in a repository.

Identifies Dockerfiles, compose files, base images, exposed ports, and provenance
signals. Does not build or scan images.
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

IMAGE_PATTERN = re.compile(r"^\s*FROM\s+(.+?)(?:\s+AS\s+\S+)?\s*$", re.I | re.M)
PORT_PATTERN = re.compile(r"^\s*EXPOSE\s+(.+)$", re.I | re.M)
HEALTHCHECK_PATTERN = re.compile(r"^\s*HEALTHCHECK", re.I | re.M)
ARG_PATTERN = re.compile(r"^\s*ARG\s+(.+)$", re.I | re.M)
ENV_PATTERN = re.compile(r"^\s*ENV\s+(.+)$", re.I | re.M)


def extract_dockerfile(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="replace")
    return {
        "path": path.name,
        "base_images": [m.strip() for m in IMAGE_PATTERN.findall(text)],
        "exposed_ports": [port.strip() for group in PORT_PATTERN.findall(text) for port in group.split()],
        "has_healthcheck": bool(HEALTHCHECK_PATTERN.search(text)),
        "args": [m.strip() for m in ARG_PATTERN.findall(text)],
        "envs": [m.strip() for m in ENV_PATTERN.findall(text)],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT_DIR / "container-inspection.json"))
    args = parser.parse_args()
    root = Path(args.root).resolve()

    dockerfiles: list[dict[str, Any]] = []
    compose_files: list[dict[str, Any]] = []
    image_provenance: list[dict[str, Any]] = []

    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if not path.is_file():
            continue
        if path.name.lower() == "dockerfile":
            dockerfiles.append(extract_dockerfile(path))
        if path.name.lower() in {"docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml"}:
            compose_files.append({"path": rel.as_posix()})
        if path.name.lower() in {".dockerignore", "containerfile"}:
            image_provenance.append({"path": rel.as_posix(), "type": path.name.lower()})

    payload = {
        "root": str(root),
        "limitations": [
            "Only inspects repository files; images are not built or scanned.",
            "Base image versions may be inferred from tags but not verified against registries.",
            "Compose files are listed but not parsed for service topology or secrets.",
        ],
        "summary": {
            "dockerfiles": len(dockerfiles),
            "compose_files": len(compose_files),
            "other_provenance_files": len(image_provenance),
        },
        "dockerfiles": dockerfiles,
        "compose_files": compose_files,
        "other_provenance_files": image_provenance,
    }
    _ensure_parent(Path(args.output)).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())