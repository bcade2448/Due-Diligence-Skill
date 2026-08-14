#!/usr/bin/env python3
"""Inventory dependencies declared in common package manifests.

Uses only the Python standard library. Produces JSON and optional CSV. It does
not contact package registries and therefore does not claim vulnerability,
latest-version, or transitive-dependency completeness.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any, Iterable

# Default outputs land in ./.diligence/ rather than the caller's working
# directory. These scripts are routinely pointed at a repository under review,
# and writing analysis artifacts into someone else's tree is both surprising and
# a source of accidental commits.
DEFAULT_OUTPUT_DIR = Path(".diligence")


def _ensure_parent(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    return path

SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "vendor", ".venv", "venv", "dist", "build", "target", "__pycache__"}


def walk(root: Path, names: set[str]) -> Iterable[Path]:
    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file() and path.name in names:
            yield path


def add(rows: list[dict[str, Any]], source: Path, ecosystem: str, scope: str, name: str, constraint: str, direct: bool = True) -> None:
    name = name.strip()
    if not name:
        return
    rows.append({
        "source": str(source),
        "ecosystem": ecosystem,
        "scope": scope,
        "name": name,
        "constraint": constraint.strip(),
        "direct": direct,
    })


def parse_package_json(path: Path, rows: list[dict[str, Any]]) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    for key in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
        for name, version in (data.get(key) or {}).items():
            add(rows, path, "npm", key, name, str(version))


def parse_requirements(path: Path, rows: list[dict[str, Any]]) -> None:
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith(("-r", "--requirement", "-c", "--constraint")):
            continue
        if line.startswith(("git+", "http://", "https://", "-e ")):
            add(rows, path, "python", "runtime", line, "source-reference")
            continue
        marker_split = line.split(";", 1)[0].strip()
        match = re.match(r"^([A-Za-z0-9_.-]+(?:\[[^\]]+\])?)\s*(.*)$", marker_split)
        if match:
            add(rows, path, "python", "runtime", match.group(1), match.group(2) or "unspecified")


def parse_pyproject(path: Path, rows: list[dict[str, Any]]) -> None:
    try:
        import tomllib
    except ImportError:  # pragma: no cover
        return
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    project = data.get("project") or {}
    for dep in project.get("dependencies") or []:
        match = re.match(r"^([A-Za-z0-9_.-]+(?:\[[^\]]+\])?)\s*(.*)$", dep)
        if match:
            add(rows, path, "python", "runtime", match.group(1), match.group(2) or "unspecified")
    for group, deps in (project.get("optional-dependencies") or {}).items():
        for dep in deps:
            match = re.match(r"^([A-Za-z0-9_.-]+(?:\[[^\]]+\])?)\s*(.*)$", dep)
            if match:
                add(rows, path, "python", f"optional:{group}", match.group(1), match.group(2) or "unspecified")
    poetry = ((data.get("tool") or {}).get("poetry") or {})
    for key, scope in (("dependencies", "runtime"), ("dev-dependencies", "development")):
        for name, spec in (poetry.get(key) or {}).items():
            if name.lower() == "python":
                continue
            add(rows, path, "python", scope, name, json.dumps(spec, sort_keys=True) if isinstance(spec, dict) else str(spec))


def parse_go_mod(path: Path, rows: list[dict[str, Any]]) -> None:
    text = path.read_text(encoding="utf-8", errors="replace")
    block = False
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("require ("):
            block = True
            continue
        if block and line == ")":
            block = False
            continue
        if line.startswith("require "):
            line = line[len("require "):]
        elif not block:
            continue
        parts = line.split()
        if len(parts) >= 2:
            add(rows, path, "go", "runtime", parts[0], parts[1], "// indirect" not in line)


def parse_cargo(path: Path, rows: list[dict[str, Any]]) -> None:
    import tomllib
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    for section in ("dependencies", "dev-dependencies", "build-dependencies"):
        for name, spec in (data.get(section) or {}).items():
            add(rows, path, "rust", section, name, json.dumps(spec, sort_keys=True) if isinstance(spec, dict) else str(spec))


def parse_pom(path: Path, rows: list[dict[str, Any]]) -> None:
    import xml.etree.ElementTree as ET
    root = ET.parse(path).getroot()
    ns = ""
    if root.tag.startswith("{"):
        ns = root.tag.split("}", 1)[0] + "}"
    for dep in root.findall(f".//{ns}dependency"):
        group = dep.findtext(f"{ns}groupId") or ""
        artifact = dep.findtext(f"{ns}artifactId") or ""
        version = dep.findtext(f"{ns}version") or "unspecified"
        scope = dep.findtext(f"{ns}scope") or "runtime"
        add(rows, path, "maven", scope, f"{group}:{artifact}", version)


def parse_gemfile(path: Path, rows: list[dict[str, Any]]) -> None:
    pattern = re.compile(r"^\s*gem\s+['\"]([^'\"]+)['\"](?:\s*,\s*['\"]([^'\"]+)['\"])?")
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        match = pattern.match(line)
        if match:
            add(rows, path, "ruby", "runtime", match.group(1), match.group(2) or "unspecified")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT_DIR / "dependency-inventory.json"))
    parser.add_argument("--csv", dest="csv_path")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    rows: list[dict[str, Any]] = []
    parsers = {
        "package.json": parse_package_json,
        "pyproject.toml": parse_pyproject,
        "go.mod": parse_go_mod,
        "Cargo.toml": parse_cargo,
        "pom.xml": parse_pom,
        "Gemfile": parse_gemfile,
    }
    errors: list[dict[str, str]] = []
    for path in walk(root, set(parsers) | {"requirements.txt", "requirements-dev.txt", "requirements-prod.txt"}):
        try:
            rel = path.relative_to(root)
            if path.name.startswith("requirements") and path.suffix == ".txt":
                parse_requirements(rel if False else path, rows)
            else:
                parsers[path.name](path, rows)
        except Exception as exc:
            errors.append({"source": str(path.relative_to(root)), "error": str(exc)})
    for row in rows:
        try:
            row["source"] = str(Path(row["source"]).resolve().relative_to(root))
        except ValueError:
            pass
    rows.sort(key=lambda r: (r["ecosystem"], r["name"].lower(), r["source"]))
    payload = {
        "root": str(root),
        "limitations": [
            "Declared direct dependencies only unless a manifest explicitly marks otherwise.",
            "No registry, vulnerability database, or latest-version lookup was performed.",
            "Generated or vendored directories were skipped.",
        ],
        "summary": {
            "dependency_records": len(rows),
            "unique_dependencies": len({(r["ecosystem"], r["name"].lower()) for r in rows}),
            "ecosystems": sorted({r["ecosystem"] for r in rows}),
            "parse_errors": len(errors),
        },
        "dependencies": rows,
        "errors": errors,
    }
    _ensure_parent(Path(args.output)).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    if args.csv_path:
        with Path(args.csv_path).open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=["source", "ecosystem", "scope", "name", "constraint", "direct"])
            writer.writeheader(); writer.writerows(rows)
    print(json.dumps(payload["summary"], indent=2))
    return 0 if not errors else 2


if __name__ == "__main__":
    sys.exit(main())