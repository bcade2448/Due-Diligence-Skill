#!/usr/bin/env python3
"""Estimate repository ownership concentration from Git history.

The result is an analytical signal, not a definitive personnel-risk conclusion.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path


def run_git(root: Path, args: list[str]) -> str:
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True, timeout=60).stdout


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--output", default="bus-factor.json")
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
        Path(args.output).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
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
    payload = {
        "root": str(root), "threshold": args.threshold, "since": args.since,
        "limitations": [
            "Commit authorship is an imperfect proxy for current system knowledge and operational ownership.",
            "Pairing, squashing, bots, migrations, generated code, and renamed identities can distort results.",
            "Validate personnel risk through interviews, documentation, on-call ownership, and clean-room exercises.",
        ],
        "summary": {"authors": len(ranked), "commits": total_commits, "changed_lines": total_lines, "estimated_bus_factor": bus_factor},
        "contributors_needed_for_threshold": details, "contributors": all_details,
    }
    Path(args.output).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2)); return 0


if __name__ == "__main__": sys.exit(main())
