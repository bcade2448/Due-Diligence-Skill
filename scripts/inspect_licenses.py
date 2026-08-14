#!/usr/bin/env python3
"""Inspect repository license evidence and flag review-sensitive license text."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# Default outputs land in ./.diligence/ rather than the caller's working
# directory. These scripts are routinely pointed at a repository under review,
# and writing analysis artifacts into someone else's tree is both surprising and
# a source of accidental commits.
DEFAULT_OUTPUT_DIR = Path(".diligence")


def _ensure_parent(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    return path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "vendor", "dist", "build", "target"}
LICENSE_NAMES = {"license", "license.txt", "license.md", "copying", "copying.txt", "notice", "notice.txt"}
PATTERNS = {
    "MIT": r"permission is hereby granted, free of charge",
    "Apache-2.0": r"apache license\s+version 2\.0",
    "BSD": r"redistribution and use in source and binary forms",
    "GPL-family": r"gnu (?:affero )?general public license",
    "MPL-2.0": r"mozilla public license\s+version 2\.0",
    "EPL": r"eclipse public license",
    "Unlicense": r"this is free and unencumbered software released into the public domain",
}
REVIEW_SENSITIVE = {"GPL-family", "MPL-2.0", "EPL"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT_DIR / "license-inspection.json"))
    args = parser.parse_args()
    root = Path(args.root).resolve(); records = []
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts) or not path.is_file(): continue
        if path.name.lower() not in LICENSE_NAMES and not path.name.lower().startswith(("license-", "copying-", "notice-")): continue
        text = path.read_text(encoding="utf-8", errors="replace")[:200_000]
        detected = [name for name, pattern in PATTERNS.items() if re.search(pattern, text, re.I)]
        records.append({
            "path": rel.as_posix(), "detected_license_families": detected or ["Unknown"],
            "review_sensitive": any(name in REVIEW_SENSITIVE for name in detected), "sha256": __import__("hashlib").sha256(text.encode()).hexdigest(),
        })
    package_licenses = []
    for path in root.rglob("package.json"):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts): continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if data.get("license"):
                package_licenses.append({"path": rel.as_posix(), "declared_license": data["license"]})
        except Exception: pass
    warnings = []
    if not records and not package_licenses: warnings.append("No repository-level license evidence was found.")
    if any(r["review_sensitive"] for r in records): warnings.append("Potential reciprocal or notice-sensitive license text requires qualified legal review.")
    payload = {
        "root": str(root),
        "limitations": [
            "This is a text-pattern inventory, not a legal opinion.",
            "It does not resolve transitive dependency licenses or license compatibility.",
            "Unknown and custom licenses require manual review.",
        ],
        "summary": {"license_files": len(records), "declared_package_licenses": len(package_licenses), "warnings": len(warnings)},
        "repository_license_evidence": records, "package_license_declarations": package_licenses, "warnings": warnings,
    }
    _ensure_parent(Path(args.output)).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2))
    return 0


if __name__ == "__main__": sys.exit(main())