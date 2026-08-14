#!/usr/bin/env python3
"""Estimate repository ownership concentration from Git history.

The result is an analytical signal, not a definitive personnel-risk conclusion.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

# Default outputs land in ./.diligence/ rather than the caller's working
# directory. These scripts are routinely pointed at a repository under review,
# and writing analysis artifacts into someone else's tree is both surprising and
# a source of accidental commits.
DEFAULT_OUTPUT_DIR = Path(".diligence")


def _ensure_parent(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def split_identity(identity: str) -> tuple[str, str]:
    """Split "Name <email>" into a normalized (name, email) pair."""
    name, _, email = identity.partition("<")
    return name.strip().lower(), email.rstrip(">").strip().lower()


def find_identity_collisions(identities: list[str]) -> list[dict]:
    """Group git identities that are probably the same human.

    %aN/%aE already honour .mailmap, so this only fires where no .mailmap entry
    exists - which is the common case. Two signals are used: a shared email
    address under different display names, and a shared display name under
    different addresses. Both are reported for a human to confirm; neither is
    treated as proof.

    This matters because bus factor is a headline personnel-risk number. A repo
    where one person committed under four spellings reports a bus factor of 2
    when the true value is 1.
    """
    by_email: dict[str, list[str]] = defaultdict(list)
    by_name: dict[str, list[str]] = defaultdict(list)
    for ident in identities:
        name, email = split_identity(ident)
        if email:
            by_email[email].append(ident)
        if name:
            by_name[name].append(ident)
    collisions = []
    for email, group in sorted(by_email.items()):
        if len(group) > 1:
            collisions.append({"basis": "shared-email", "value": email, "identities": sorted(group)})
    for name, group in sorted(by_name.items()):
        if len(group) > 1:
            collisions.append({"basis": "shared-display-name", "value": name, "identities": sorted(group)})
    return collisions


def run_git(root: Path, args: list[str]) -> str:
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True, timeout=60).stdout


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT_DIR / "bus-factor.json"))
    parser.add_argument("--since", help="Git date expression, e.g. '24 months ago'")
    parser.add_argument("--threshold", type=float, default=0.5, help="Cumulative contribution share used for the estimate")
    args = parser.parse_args(); root = Path(args.root).resolve()
    try:
        log_args = ["log", "--format=@@%aN <%aE>", "--numstat", "--no-merges"]
        if args.since: log_args.insert(1, f"--since={args.since}")
        text = run_git(root, log_args)
    except Exception as exc:
        payload = {
            "root": str(root), "threshold": args.threshold, "since": args.since,
            "limitations": [
                "Commit authorship is an imperfect proxy for current system knowledge and operational ownership.",
                "Pairing, squashing, bots, migrations, generated code, and renamed identities can distort results.",
                "Validate personnel risk through interviews, documentation, on-call ownership, and clean-room exercises.",
            ],
            "summary": {"authors": 0, "commits": 0, "changed_lines": 0, "estimated_bus_factor": 0, "git_history_available": False},
            "contributors_needed_for_threshold": [],
            "contributors": [],
            "error": f"Git history unavailable: {exc}",
        }
        _ensure_parent(Path(args.output)).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(payload["summary"], indent=2)); return 0
    commits: Counter[str] = Counter(); lines: Counter[str] = Counter(); current = None
    for raw in text.splitlines():
        if raw.startswith("@@"):
            current = raw[2:].strip(); commits[current] += 1
        elif current:
            parts = raw.split("\t")
            if len(parts) >= 3 and parts[0].isdigit() and parts[1].isdigit(): lines[current] += int(parts[0]) + int(parts[1])
    total_lines = sum(lines.values()); total_commits = sum(commits.values())
    ranked = sorted(set(commits) | set(lines), key=lambda a: (lines[a], commits[a]), reverse=True)
    cumulative = 0; bus_factor = 0
    details = []
    for author in ranked:
        share = lines[author] / total_lines if total_lines else commits[author] / total_commits if total_commits else 0
        cumulative += share; bus_factor += 1
        details.append({"author": author, "commits": commits[author], "changed_lines": lines[author], "ownership_share": round(share, 4), "cumulative_share": round(cumulative, 4)})
        if cumulative >= args.threshold: break
    all_details = []
    for author in ranked:
        share = lines[author] / total_lines if total_lines else commits[author] / total_commits if total_commits else 0
        all_details.append({"author": author, "commits": commits[author], "changed_lines": lines[author], "ownership_share": round(share, 4)})
    collisions = find_identity_collisions(ranked)
    merged_identities = {i for c in collisions for i in c["identities"]}
    # Lower bound: if every flagged collision is the same person, how many
    # distinct humans clear the threshold?
    bus_factor_if_merged = max(1, bus_factor - max(0, len(merged_identities) - len(collisions))) if collisions else bus_factor
    payload = {
        "root": str(root), "threshold": args.threshold, "since": args.since,
        "limitations": [
            "Commit authorship is an imperfect proxy for current system knowledge and operational ownership.",
            "Pairing, squashing, bots, migrations, generated code, and renamed identities can distort results.",
            "estimated_bus_factor counts GIT IDENTITIES, not people. Where possible_identity_collisions is non-empty, treat estimated_bus_factor as an UPPER BOUND and confirm the true figure with a human before reporting it.",
            "Validate personnel risk through interviews, documentation, on-call ownership, and clean-room exercises.",
        ],
        "summary": {
            "authors": len(ranked), "commits": total_commits, "changed_lines": total_lines,
            "estimated_bus_factor": bus_factor,
            "identity_collisions_detected": len(collisions),
            "estimated_bus_factor_if_collisions_merged": bus_factor_if_merged,
        },
        "possible_identity_collisions": collisions,
        "contributors_needed_for_threshold": details, "contributors": all_details,
    }
    _ensure_parent(Path(args.output)).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2)); return 0


if __name__ == "__main__": sys.exit(main())