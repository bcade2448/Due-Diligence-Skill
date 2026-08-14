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

SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "vendor", ".venv", "venv", "dist", "build",
    "target", "coverage", "__pycache__", ".terraform", ".next", ".nuxt", ".turbo",
    ".cache", ".pytest_cache", ".mypy_cache", "site-packages", "htmlcov",
    "playwright-report", "test-results", ".gradle", "Pods", "DerivedData",
}

PATTERNS = {
    "aws_access_key_id": re.compile(r"AKIA[0-9A-Z]{16}", re.I),
    "aws_secret_access_key": re.compile(r"[\"']?[A-Za-z0-9/+=]{40}[\"']?"),
    # NOTE: the 40-char run above is only reported when AWS_SECRET_CONTEXT also
    # matches the surrounding line. Without that gate it matches every sha256,
    # subresource-integrity hash and base64 blob in the tree. Measured on a
    # 13.7k-file monorepo: 6,135 of 6,377 findings were this pattern, all noise.
    "private_key": re.compile(r"-----BEGIN (RSA |DSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "api_key_generic": re.compile(r"(?:api[_-]?key|apikey)\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{16,}[\"']?", re.I),
    "bearer_token": re.compile(r"(?:bearer|token)\s+[A-Za-z0-9_\-\.]{20,}", re.I),
    "password_assignment": re.compile(r"(?:password|passwd|pwd)\s*[:=]\s*[\"'][^\"\n]{8,}[\"']", re.I),
    "database_url": re.compile(r"(?:postgres|mysql|mongodb|redis|amqp)://[^:]+:[^@]+@", re.I),
    "generic_secret": re.compile(r"(?:secret|jwt|auth)\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{20,}[\"']?", re.I),
}

FALSE_POSITIVE_PATHS = (
    ".lock", "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock",
    "Gemfile.lock", "Cargo.lock", "composer.lock", "packages.lock.json",
    "go.sum", "flake.lock", "pubspec.lock", "podfile.lock", "skills-lock.json",
    # Generated reports and design binaries: high base64 density, zero secrets.
    ".min.js", ".min.css", ".map", ".ai", ".psd", ".sketch", ".fig", ".pdf",
    ".ipynb", ".svg", ".woff", ".woff2", ".ttf", ".eot",
)

# An AWS secret access key is a 40-char base64 run. So is a sha256, an SRI hash,
# and a chunk of any base64 blob. Only report the run when the line also names a
# credential, which is what distinguishes a real key from an integrity digest.
AWS_SECRET_CONTEXT = re.compile(
    r"aws.{0,20}secret|secret.{0,20}access.{0,20}key|aws_secret|"
    r"credential|SecretAccessKey|aws.{0,10}key",
    re.I,
)


def is_binary(path: Path) -> bool:
    try:
        return b"\0" in path.read_bytes()[:4096]
    except OSError:
        return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT_DIR / "secret-scan.json"))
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
                    if name == "aws_secret_access_key":
                        # A digit filter alone is not enough - sha256 digests have
                        # digits too. Require the line to actually name a credential.
                        if not any(c.isdigit() for c in match.group(0)):
                            continue
                        if not AWS_SECRET_CONTEXT.search(line):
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
            "findings_by_path_prefix": dict(sorted(
                Counter("/".join(f["file"].split("/")[:2]) for f in findings).items(),
                key=lambda kv: -kv[1],
            )[:20]),
        },
        "findings": findings,
    }
    _ensure_parent(Path(args.output)).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2))
    return 0 if not findings else 1


if __name__ == "__main__":
    sys.exit(main())