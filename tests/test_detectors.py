#!/usr/bin/env python3
"""Regression tests for detector accuracy.

Every case here is drawn from a real repository shape that produced a materially
wrong result before the accompanying fixes. Standard library only, matching the
constraint on scripts/.

    python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


def run(script: str, root: Path, *extra: str) -> dict:
    out = root / "_out.json"
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS / script), str(root), "--output", str(out), *extra],
        capture_output=True, text=True, timeout=120,
    )
    assert out.exists(), f"{script} produced no output.\nstdout={proc.stdout}\nstderr={proc.stderr}"
    return json.loads(out.read_text())


class SecretScanTest(unittest.TestCase):
    def test_integrity_hash_is_not_an_aws_secret(self):
        """A 40-char base64 run in a lock file is a digest, not a credential.

        This single pattern produced 6,135 of 6,377 findings on a real monorepo.
        """
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "skills-lock.json").write_text(
                '{"integrity": "sha384-oqVuAfXRKap7fdgcCY5uykM6+R9Gqbd1", '
                '"hash": "aB3dEfGhIjKlMnOpQrStUvWxYz0123456789abcd"}\n'
            )
            (root / "notes.md").write_text(
                "The digest is aB3dEfGhIjKlMnOpQrStUvWxYz0123456789abcd for that build.\n"
            )
            data = run("check_secrets.py", root)
        self.assertEqual(data["summary"]["findings_by_pattern"]["aws_secret_access_key"], 0)

    def test_real_aws_secret_in_context_is_still_reported(self):
        """The context gate must not suppress an actual credential."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "config.env").write_text(
                "AWS_SECRET_ACCESS_KEY=aB3dEfGhIjKlMnOpQrStUvWxYz0123456789abcd\n"
            )
            data = run("check_secrets.py", root)
        self.assertGreaterEqual(data["summary"]["findings_by_pattern"]["aws_secret_access_key"], 1)

    def test_secret_value_is_never_emitted(self):
        secret = "aB3dEfGhIjKlMnOpQrStUvWxYz0123456789abcd"
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "config.env").write_text(f"aws_secret_access_key={secret}\n")
            data = run("check_secrets.py", root)
        self.assertNotIn(secret, json.dumps(data))


class MigrationDetectorTest(unittest.TestCase):
    def test_numbered_sql_outside_a_migrations_directory_is_found(self):
        """A hand-rolled runner in infra/sql/ was previously invisible."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sql = root / "infra" / "sql"
            sql.mkdir(parents=True)
            for i in range(1, 8):
                (sql / f"{i:03d}_change.sql").write_text("select 1;\n")
            data = run("check_migration_consistency.py", root)
        self.assertIn("custom-sql", data["summary"]["frameworks_detected"])
        self.assertEqual(data["frameworks"]["custom-sql"]["total_migrations"], 7)

    def test_directory_name_match_alone_is_not_a_detection(self):
        """A dir called migrations/ with unparsable files is a weak signal.

        Previously this reported django/typeorm/flyway as part of the stack.
        """
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            mig = root / "src" / "migrations"
            mig.mkdir(parents=True)
            (mig / "index.ts").write_text("export {};\n")
            (mig / "helpers.ts").write_text("export {};\n")
            data = run("check_migration_consistency.py", root)
        self.assertNotIn("typeorm", data["summary"]["frameworks_detected"])
        self.assertIn("typeorm", data["summary"]["frameworks_weak_signal_only"])


class BusFactorTest(unittest.TestCase):
    def test_one_person_under_several_identities_is_flagged(self):
        """Reported bus factor 2 for a single-author repository."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            for i, (name, email) in enumerate([
                ("Jane Doe", "jane@example.com"),
                ("J. Doe", "jane@example.com"),
                ("Jane Doe", "jane.doe@work.example"),
            ]):
                (root / f"f{i}.txt").write_text("x\n" * (50 * (i + 1)))
                subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
                subprocess.run(
                    ["git", "-C", str(root), "-c", f"user.name={name}",
                     "-c", f"user.email={email}", "commit", "-qm", f"c{i}"], check=True)
            data = run("calculate_bus_factor.py", root)
        self.assertGreater(data["summary"]["identity_collisions_detected"], 0)
        self.assertEqual(data["summary"]["estimated_bus_factor_if_collisions_merged"], 1)
        bases = {c["basis"] for c in data["possible_identity_collisions"]}
        self.assertIn("shared-email", bases)


class OrchestratorTest(unittest.TestCase):
    def test_git_worktree_does_not_suppress_bus_factor(self):
        """.git is a FILE in a worktree; is_dir() silently skipped the analysis."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / ".git").write_text("gitdir: /elsewhere/.git/worktrees/wt\n")
            sys.path.insert(0, str(SCRIPTS))
            try:
                import importlib
                mod = importlib.import_module("run_due_diligence")
                importlib.reload(mod)
                entry = next(e for e in mod.SCRIPTS if e["name"] == "bus_factor")
                should, reason = mod.should_run(entry, root)
            finally:
                sys.path.remove(str(SCRIPTS))
        self.assertTrue(should, f"bus_factor skipped in a worktree: {reason}")

    def test_skip_reason_names_the_precondition(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sys.path.insert(0, str(SCRIPTS))
            try:
                import importlib
                mod = importlib.import_module("run_due_diligence")
                importlib.reload(mod)
                entry = next(e for e in mod.SCRIPTS if e["name"] == "container_inspection")
                should, reason = mod.should_run(entry, root)
            finally:
                sys.path.remove(str(SCRIPTS))
        self.assertFalse(should)
        self.assertIn("Dockerfile", reason)
        self.assertNotEqual(reason, "not triggered by repository signals")


class CompileFindingsTest(unittest.TestCase):
    BASE = {
        "observed_condition": "x", "evidence_classification": "verified",
        "confidence": "strong", "recommendation": "y",
    }

    def _compile(self, findings: list[dict]) -> dict:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            src = root / "f.json"
            src.write_text(json.dumps(findings))
            out = root / "compiled.json"
            subprocess.run(
                [sys.executable, str(SCRIPTS / "compile_findings.py"), str(src), "--output", str(out)],
                capture_output=True, text=True, timeout=60,
            )
            return json.loads(out.read_text())

    def test_critical_finding_sorts_first(self):
        """critical/possible previously ranked below high/almost-certain."""
        data = self._compile([
            {**self.BASE, "id": "F-HIGH", "title": "high", "severity": "high",
             "likelihood": "almost-certain", "transaction_impact": "remediation"},
            {**self.BASE, "id": "F-CRIT", "title": "crit", "severity": "critical",
             "likelihood": "possible", "transaction_impact": "condition-to-close"},
        ])
        self.assertEqual(data["findings"][0]["id"], "F-CRIT")
        self.assertEqual(data["summary"]["critical_findings"], ["F-CRIT"])

    def test_skill_documented_enums_are_accepted(self):
        """valuation-adjustment and rare are valid per SKILL.md but were rejected."""
        data = self._compile([
            {**self.BASE, "id": "F-1", "title": "t", "severity": "moderate",
             "likelihood": "rare", "transaction_impact": "valuation-adjustment"},
        ])
        self.assertEqual(data["summary"]["validation_errors"], 0)
        self.assertEqual(data["summary"]["valid_findings"], 1)


if __name__ == "__main__":
    unittest.main()
