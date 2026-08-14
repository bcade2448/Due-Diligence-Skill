#!/usr/bin/env python3
"""Check migration file consistency across common database migration frameworks.

Identifies migration directories, counts migration files, detects sequence gaps,
and flags duplicated version numbers. Repository-only; does not connect to databases.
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

MIGRATION_PATTERNS = [
    ("alembic", re.compile(r"^(\d{4,})_.+\.py$"), ["alembic", "versions"]),
    ("django", re.compile(r"^(\d{4})_.+\.py$"), ["migrations"]),
    ("flyway", re.compile(r"^(V\d+).*\.sql$"), ["db/migration", "flyway", "migrations"]),
    ("liquibase", re.compile(r".*\.xml$|.*\.yaml$|.*\.sql$"), ["db/changelog", "liquibase"]),
    ("knex", re.compile(r"^(\d{14})_.+\.js$"), ["migrations"]),
    ("typeorm", re.compile(r".*\.ts$|.*\.js$"), ["migration", "migrations"]),
    ("prisma", re.compile(r".*\.sql$"), ["prisma/migrations"]),
    ("ef", re.compile(r"^(\d{14})_.+\.cs$"), ["Migrations"]),
]

# Directory-name matching alone misses hand-rolled migration systems, which are
# common and are exactly the thing a diligence reviewer must not undercount. This
# detector keys on FILE SHAPE instead of directory name: a directory holding
# several NNN_name.sql files is a numbered-SQL migration set wherever it lives.
# Measured gap: a repo with 71 migrations in infra/sql/ reported 0 for this
# system while false-matching five frameworks it does not use.
CUSTOM_SQL_PATTERN = re.compile(r"^(\d{3,})[_-].+\.sql$", re.I)
CUSTOM_SQL_MIN_FILES = 3


def looks_like_migration_dir(path: Path, candidate_names: list[str]) -> bool:
    parts = [p.lower() for p in path.parts]
    return any(name.lower() in parts for name in candidate_names)


def extract_version(pattern: re.Pattern, filename: str) -> str | None:
    """Return the captured version, or None.

    The typeorm and liquibase patterns are extension matchers with no capture
    group, so an unguarded match.group(1) raises IndexError and aborts the whole
    run. Any repository with a migrations/ directory containing .ts files hit
    this.
    """
    match = pattern.match(filename)
    if not match or not match.groups():
        return None
    return match.group(1)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT_DIR / "migration-consistency.json"))
    args = parser.parse_args()
    root = Path(args.root).resolve()

    framework_hits: dict[str, list[dict[str, Any]]] = {}

    for dir_path in root.rglob("*"):
        if not dir_path.is_dir():
            continue
        rel = dir_path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        sql_files = [p for p in dir_path.iterdir() if p.is_file() and CUSTOM_SQL_PATTERN.match(p.name)]
        if len(sql_files) >= CUSTOM_SQL_MIN_FILES:
            framework_hits.setdefault("custom-sql", []).append({
                "directory": rel.as_posix(),
                "migrations": [{
                    "file": f.relative_to(root).as_posix(),
                    "filename": f.name,
                    "version": CUSTOM_SQL_PATTERN.match(f.name).group(1),
                } for f in sorted(sql_files, key=lambda x: x.name)],
            })

        for framework, pattern, candidate_names in MIGRATION_PATTERNS:
            if looks_like_migration_dir(dir_path, candidate_names):
                files = [p for p in dir_path.iterdir() if p.is_file()]
                migrations = []
                for f in files:
                    version = extract_version(pattern, f.name)
                    migrations.append({
                        "file": f.relative_to(root).as_posix(),
                        "filename": f.name,
                        "version": version,
                    })
                if migrations:
                    framework_hits.setdefault(framework, []).append({
                        "directory": rel.as_posix(),
                        "migrations": migrations,
                    })

    # Analyze each framework for gaps and duplicates
    analysis: dict[str, Any] = {}
    for framework, dirs in framework_hits.items():
        all_versions = []
        duplicates = []
        for d in dirs:
            versions = [m["version"] for m in d["migrations"] if m["version"]]
            seen = set()
            for v in versions:
                if v in seen:
                    duplicates.append({"directory": d["directory"], "version": v})
                seen.add(v)
            all_versions.extend(versions)

        # Numeric ordering checks for frameworks with numeric versions
        numeric_versions = []
        for v in all_versions:
            try:
                numeric_versions.append(int(re.sub(r"[^0-9]", "", v)))
            except ValueError:
                pass
        gaps = []
        if len(numeric_versions) >= 2:
            numeric_versions = sorted(set(numeric_versions))
            for i in range(1, len(numeric_versions)):
                if numeric_versions[i] - numeric_versions[i - 1] > 1:
                    gaps.append((numeric_versions[i - 1], numeric_versions[i]))

        versioned = sum(1 for d in dirs for m in d["migrations"] if m["version"])
        total = sum(len(d["migrations"]) for d in dirs)
        analysis[framework] = {
            "directories": len(dirs),
            "total_migrations": total,
            "files_with_extracted_version": versioned,
            # A framework whose pattern extracted no versions matched on directory
            # name alone. Reporting that as "detected" invents a stack the project
            # does not use, so it is labelled rather than asserted.
            "signal": "confirmed" if versioned else "weak-directory-name-match-only",
            "duplicate_versions": duplicates,
            "sequence_gaps": gaps,
        }

    payload = {
        "root": str(root),
        "limitations": [
            "Repository-only scan; does not connect to databases or validate applied migrations.",
            "Version ordering is heuristic and may not reflect the actual migration tool semantics.",
            "Custom migration naming conventions other than NNN_name.sql may be missed.",
            "A framework listed under frameworks_weak_signal_only matched a directory name but no file versions; treat it as unconfirmed rather than as part of the stack.",
        ],
        "summary": {
            "frameworks_detected": sorted(f for f, a in analysis.items() if a["signal"] == "confirmed"),
            "frameworks_weak_signal_only": sorted(f for f, a in analysis.items() if a["signal"] != "confirmed"),
            "directories_with_migrations": sum(len(dirs) for dirs in framework_hits.values()),
            "total_migration_files": sum(len(d["migrations"]) for dirs in framework_hits.values() for d in dirs),
            "frameworks_with_duplicates": [f for f, a in analysis.items() if a["duplicate_versions"]],
            "frameworks_with_gaps": [f for f, a in analysis.items() if a["sequence_gaps"]],
        },
        "frameworks": analysis,
    }
    _ensure_parent(Path(args.output)).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())