#!/usr/bin/env python3
"""Extract test coverage signals from a repository.

Counts test files, locates coverage report artifacts, and reports coverage percentages
when available. Does not run tests or generate coverage itself.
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

SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "vendor", ".venv", "venv", "dist", "build", "target", "coverage", "__pycache__"}

TEST_PATTERNS = (
    re.compile(r"(^|/)(tests?|specs?)(/|$)", re.I),
    re.compile(r"(^|[._-])(test|spec)([._-]|$)", re.I),
)

COVERAGE_REPORTS = {
    "coverage.xml": re.compile(r'rate="([0-9.]+)"'),
    "lcov.info": re.compile(r"LF:(\d+)\nLH:(\d+)"),
    "coverage.json": None,
    "jacoco.xml": re.compile(r'<counter type="LINE" missed="(\d+)" covered="(\d+)"'),
}


def is_test_file(path: Path) -> bool:
    return any(pattern.search(path.as_posix()) for pattern in TEST_PATTERNS)


def parse_coverage_xml(text: str) -> dict[str, Any] | None:
    rates = []
    for match in re.finditer(r'rate="([0-9.]+)"', text):
        try:
            rates.append(float(match.group(1)))
        except ValueError:
            pass
    if rates:
        return {"format": "coverage.xml", "line_rate": round(max(rates), 4)}
    return None


def parse_lcov(text: str) -> dict[str, Any] | None:
    lf = sum(int(m.group(1)) for m in re.finditer(r"LF:(\d+)", text))
    lh = sum(int(m.group(1)) for m in re.finditer(r"LH:(\d+)", text))
    if lf > 0:
        return {"format": "lcov.info", "line_rate": round(lh / lf, 4), "lines_found": lf, "lines_hit": lh}
    return None


def parse_jacoco(text: str) -> dict[str, Any] | None:
    missed = sum(int(m.group(1)) for m in re.finditer(r'<counter type="LINE" missed="(\d+)" covered="(\d+)"', text))
    covered = sum(int(m.group(2)) for m in re.finditer(r'<counter type="LINE" missed="(\d+)" covered="(\d+)"', text))
    total = missed + covered
    if total > 0:
        return {"format": "jacoco.xml", "line_rate": round(covered / total, 4), "lines_total": total, "lines_covered": covered}
    return None


def parse_coverage_json(path: Path) -> dict[str, Any] | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and "totals" in data and isinstance(data["totals"], dict):
            pct = data["totals"].get("percent_covered")
            if pct is not None:
                return {"format": "coverage.json", "line_rate": round(pct / 100.0 if pct > 1 else pct, 4)}
    except Exception:
        pass
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT_DIR / "test-coverage.json"))
    args = parser.parse_args()
    root = Path(args.root).resolve()

    test_files = []
    coverage_reports: list[dict[str, Any]] = []
    config_signals = []

    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if not path.is_file():
            continue
        if is_test_file(path):
            test_files.append(rel.as_posix())
        if path.name in COVERAGE_REPORTS:
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            parsed = None
            if path.name == "coverage.xml":
                parsed = parse_coverage_xml(text)
            elif path.name == "lcov.info":
                parsed = parse_lcov(text)
            elif path.name == "jacoco.xml":
                parsed = parse_jacoco(text)
            elif path.name == "coverage.json":
                parsed = parse_coverage_json(path)
            coverage_reports.append({
                "file": rel.as_posix(),
                "parsed": parsed,
            })
        if path.name.lower() in {".coveragerc", "pytest.ini", "jest.config.js", "karma.conf.js", "vitest.config.ts", "vitest.config.js"}:
            config_signals.append(rel.as_posix())

    payload = {
        "root": str(root),
        "limitations": [
            "Test-file presence does not establish coverage or test quality.",
            "Coverage percentages are extracted from existing reports, not independently generated.",
            "Missing coverage reports do not prove absence of testing.",
        ],
        "summary": {
            "test_files": len(test_files),
            "coverage_report_files": len(coverage_reports),
            "coverage_reports_with_parsed_rate": sum(1 for r in coverage_reports if r["parsed"]),
            "test_config_signals": len(config_signals),
        },
        "test_files_sample": test_files[:100],
        "coverage_reports": coverage_reports,
        "test_config_signals": config_signals,
    }
    _ensure_parent(Path(args.output)).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())