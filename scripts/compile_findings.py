#!/usr/bin/env python3
"""Validate, normalize, rank, and compile due-diligence finding JSON files."""
from __future__ import annotations

import argparse
import json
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

SEVERITY = {"informational": 0, "low": 1, "moderate": 2, "high": 3, "critical": 4}
LIKELIHOOD = {"rare": 0, "unlikely": 1, "possible": 2, "likely": 3, "almost-certain": 4}
CONFIDENCE = {"weak": 1, "moderate": 2, "strong": 3}
IMPACT = {"informational": 0, "remediation": 1, "valuation-adjustment": 2, "condition-to-close": 3, "deal-threatening": 4}
REQUIRED = ["id", "title", "observed_condition", "evidence_classification", "confidence", "severity", "likelihood", "transaction_impact", "recommendation"]


def load(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and "findings" in data: data = data["findings"]
    if not isinstance(data, list): raise ValueError("Expected a JSON array or an object containing 'findings'.")
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT_DIR / "compiled-findings.json"))
    parser.add_argument("--markdown")
    args = parser.parse_args(); findings = []; errors = []
    for name in args.inputs:
        path = Path(name)
        try:
            for index, finding in enumerate(load(path)):
                missing = [key for key in REQUIRED if finding.get(key) in (None, "", [])]
                if missing:
                    errors.append({"source": str(path), "index": index, "error": f"Missing: {', '.join(missing)}"}); continue
                sev = str(finding["severity"]).lower(); like = str(finding["likelihood"]).lower(); conf = str(finding["confidence"]).lower(); impact = str(finding["transaction_impact"]).lower()
                invalid = []
                if sev not in SEVERITY: invalid.append("severity")
                if like not in LIKELIHOOD: invalid.append("likelihood")
                if conf not in CONFIDENCE: invalid.append("confidence")
                if impact not in IMPACT: invalid.append("transaction_impact")
                if invalid:
                    errors.append({"source": str(path), "index": index, "error": f"Invalid enum: {', '.join(invalid)}"}); continue
                normalized = dict(finding); normalized.update({"severity": sev, "likelihood": like, "confidence": conf, "transaction_impact": impact, "source_file": str(path)})
                normalized["priority_score"] = SEVERITY[sev] * LIKELIHOOD[like] + IMPACT[impact] * 3
                findings.append(normalized)
        except Exception as exc: errors.append({"source": str(path), "error": str(exc)})
    seen = set(); duplicates = []
    for f in findings:
        if f["id"] in seen: duplicates.append(f["id"])
        seen.add(f["id"])
    # Severity leads the sort. The rubric's own rule is "do not average away a
    # critical finding", but a severity x likelihood product does exactly that: a
    # critical/possible scores 8 while a high/almost-certain scores 12, so the
    # only critical finding in a set can land fourth. Sorting severity-first keeps
    # every critical at the top regardless of likelihood, with priority_score
    # ordering within each severity band.
    findings.sort(key=lambda f: (SEVERITY[f["severity"]], f["priority_score"], CONFIDENCE[f["confidence"]]), reverse=True)
    critical = [f["id"] for f in findings if f["severity"] == "critical"]
    unreferenced = [f["id"] for f in findings if not f.get("evidence_references")]
    payload = {"summary": {
        "valid_findings": len(findings), "validation_errors": len(errors),
        "duplicate_ids": sorted(set(duplicates)),
        "critical_findings": critical,
        "findings_without_evidence_references": unreferenced,
    }, "findings": findings, "errors": errors}
    _ensure_parent(Path(args.output)).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    if args.markdown:
        lines = ["# Compiled Technical Due Diligence Findings", "", f"Valid findings: {len(findings)}", ""]
        if critical:
            lines += [f"> **{len(critical)} CRITICAL finding(s): {', '.join(critical)}** - these are listed first and must not be averaged into an aggregate score.", ""]
        for f in findings:
            lines += [f"## {f['id']}: {f['title']}", "", f"**Severity:** {f['severity']}  ", f"**Likelihood:** {f['likelihood']}  ", f"**Confidence:** {f['confidence']}  ", f"**Transaction impact:** {f['transaction_impact']}  ", f"**Priority score:** {f['priority_score']}", "", f["observed_condition"], "", "**Recommendation**", "", f["recommendation"], ""]
        Path(args.markdown).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2)); return 0 if not errors and not duplicates else 2


if __name__ == "__main__": sys.exit(main())