#!/usr/bin/env python3
"""Scan a repository for high-risk credential patterns.

Reports findings without copying the secret itself. This is a heuristic signal,
not a substitute for a secrets-management audit or dedicated secret-scanning tool.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "vendor", ".venv", "venv", "dist", "build", "target", "coverage", "__pycache__"}

PATTERNS = {
    "aws_access_key_id": re.compile(r"AKIA[0-9A-Z]{16}", re.I),
    "aws_secret_access_key": re.compile(r"[\"']?[A-Za-z0-9/+=]{40}[\"']?"),
    "private_key": re.compile(r"-----BEGIN (RSA |DSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "api_key_generic": re.compile(r"(?:api[_-]?key|apikey)\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{16,}[\"']?", re.I),
    "bearer_token": re.compile(r"(?:bearer|token)\s+[A-Za-z0-9_\-\.]{20,}", re.I),
    "password_assignment": re.compile(r"(?:password|passwd|pwd)\s*[:=]\s*[\"'][^\"\n]{8,}[\"']", re.I),
    "database_url": re.compile(r"(?:postgres|mysql|mongodb|redis|amqp)://[^:]+:[^@]+@", re.I),
    "generic_secret": re.compile(r"(?:secret|jwt|auth)\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{20,}[\"']?", re.I),
}

FALSE_POSITIVE_PATHS = (
    ".lock", "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "Gemfile.lock", "Cargo.lock"
)


def is_binary(path: Path) -> bool:
    try:
        return b"\0" in path.read_bytes()[:4096]
    except OSError:
        return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--output", default="secret-scan.json")
    parser.add_argument("--max-file-bytes", type=int, default=2_000_000)
    args = parser.parse_args()
    root = Path(args.root).resolve()

    findings: list[dict[str, Any]] = []
    files_scanned = 0

    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if not path.is_file():
            continue
        if path.name.lower().endswith(FALSE_POSITIVE_PATHS):
            continue
        try:
            if path.stat().st_size > args.max_file_bytes:
                continue
        except OSError:
            continue
        if is_binary(path):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        files_scanned += 1
        lines = text.splitlines()
        for line_no, line in enumerate(lines, start=1):
            for name, pattern in PATTERNS.items():
                for match in pattern.finditer(line):
                    if name == "aws_secret_access_key" and not any(c.isdigit() for c in match.group(0)):
                        # ponytail: base64-alphabet run with no digit is almost always prose/paths, not a key
                        continue
                    # Redact the matched value so we never emit the secret itself.
                    snippet_start = max(0, match.start() - 10)
                    snippet_end = min(len(line), match.end() + 10)
                    prefix = line[snippet_start:match.start()]
                    suffix = line[match.end():snippet_end]
                    redacted = f"{prefix}[REDACTED]{suffix}"
                    findings.append({
                        "file": rel.as_posix(),
                        "line": line_no,
                        "pattern": name,
                        "context_hash": hashlib.sha256(line.encode()).hexdigest()[:16],
                        "context_redacted": redacted,
                    })

    payload = {
        "root": str(root),
        "limitations": [
            "Heuristic regex patterns produce false positives and false negatives.",
            "Only textual files are scanned; encrypted or obfuscated secrets are not detected.",
            "Context is redacted; manual review of the original file is required.",
            "Does not replace a dedicated secrets scanner or vault audit.",
        ],
        "summary": {
            "files_scanned": files_scanned,
            "findings": len(findings),
            "findings_by_pattern": {name: sum(1 for f in findings if f["pattern"] == name) for name in PATTERNS},
        },
        "findings": findings,
    }
    Path(args.output).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2))
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main())
