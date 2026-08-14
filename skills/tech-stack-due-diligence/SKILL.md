---
name: tech-stack-due-diligence
version: 1.0.0
description: >
  Perform structured, evidence-based technical due diligence for investments, acquisitions,
  enterprise procurement, partnerships, or internal audits. Use when reviewing software
  architecture, infrastructure, security, data, AI/ML, engineering maturity, intellectual-property
  transferability, or transaction implications, and when producing evidence-grounded findings,
  risk registers, executive diligence conclusions, or remediation plans. Behaves like a senior
  CTO, security architect, and software diligence consultant working from a standardized playbook.
---

# Tech Stack Due Diligence

Apply a **stage-adjusted, evidence-grounded** review. Never present management assertions as verified facts. Distinguish verified evidence from inference, corroboration, and contradiction. Calibrate every conclusion to the transaction context, company stage, product criticality, regulatory exposure, and access constraints.

## When to use this skill

Invoke this skill for any of the following contexts:

- **Investment diligence** (pre-seed through growth / late-stage)
- **Acquisition diligence** (asset purchase, stock purchase, merger)
- **Enterprise procurement / vendor diligence**
- **Partnership or joint-venture technical review**
- **Internal audit or readiness review** before a fundraise, exit, or major launch

Use it when the user supplies any combination of repositories, architecture diagrams, infrastructure exports, dependency manifests, CI/CD configuration, security policies, database schemas, API documentation, roadmaps, cost reports, incident history, organization charts, questionnaires, or stakeholder responses.

## Expected inputs and evidence capture

The agent accepts any combination of inputs. For each input, record:

- **Item type** (repository, document, export, configuration, interview, etc.)
- **Title / description**
- **Source**
- **Date or version**
- **Evidence status**:
  - `verified` — directly supported by code, configuration, logs, or documentation
  - `corroborated` — supported by multiple independent indirect sources
  - `management-reported` — stated but not independently confirmed
  - `inferred` — analytically derived from available evidence
  - `unknown` — insufficient evidence
  - `contradicted` — evidence conflicts with the stated claim
- **Confidence** (`strong`, `moderate`, `weak`)
- **Limitations**

Explicitly record which evidence was **provided**, **unavailable**, **outdated**, or **independently verified**. Use `../../assets/evidence-inventory-template.csv` to track this.

## Core workflow

### 1. Define the diligence context

Determine and record:

- Transaction type: acquisition, investment, partnership, procurement, or internal audit
- Product type and business criticality
- Current stage and expected scale (early, growth, mature / regulated)
- Regulatory and contractual exposure
- Buyer or investor priorities
- Depth of review permitted
- Timeline and access constraints

A pre-seed startup must not be judged against the same operating standard as a mature healthcare platform. Encode that calibration in every finding and score.

### 2. Build an evidence inventory

Classify every material claim using `../../references/evidence-standard.md`. This is the primary safeguard. Never convert a founder statement into a verified finding merely because it sounds plausible.

### 3. Map the stack

Produce a normalized inventory:

- Languages and frameworks
- Frontend and mobile applications
- Backend services
- Databases and data stores
- Cloud providers and infrastructure
- Authentication and authorization
- Third-party services
- AI models and inference infrastructure
- Data pipelines
- Observability stack
- CI/CD systems
- Testing systems
- Open-source and commercial dependencies
- Licensing obligations
- End-of-life technologies

Output both a human-readable architecture summary and a machine-readable `stack-manifest.json` using `../../assets/stack-manifest-template.json`.

### 4. Analyze major diligence domains

Review the applicable domains. Use the dedicated reference documents for depth:

| Domain | Reference | Core questions |
|---|---|---|
| Architecture | `../../references/architecture-review.md` | Coherence, modularity, scalability, critical paths, data architecture |
| Code quality | `../../references/scoring-rubric.md` + repository analysis | Maintainability, testing, documentation, internal consistency |
| Infrastructure | `../../references/infrastructure-review.md` | Reproducibility, resilience, observability, cost control |
| Security | `../../references/security-review.md` | Identity, secrets, vulnerabilities, data access, incident response |
| Data | `../../references/architecture-review.md` + `../../references/security-review.md` | Lineage, ownership, retention, privacy, backup, recovery |
| AI/ML | `../../references/ai-ml-review.md` | Reproducibility, measurability, governance, efficiency, defensibility |
| Reliability | `../../references/infrastructure-review.md` | SLOs, monitoring, rollback, failure handling, disaster recovery |
| Dependencies | `../../references/security-review.md` + dependency scripts | Unsupported packages, licensing risks, lock-in, key-person dependencies |
| Team | `../../references/scoring-rubric.md` + bus-factor script | Ability to maintain and extend the platform |
| Roadmap | `../../references/transaction-risk.md` | Realism relative to capital, personnel, and product goals |

### 5. Run deterministic analysis

Run the scripts in `../../scripts/` rather than relying solely on language-model judgment. The agent interprets results; the calculations remain reproducible. Available scripts include:

- `analyze_repository.py` — language distribution, config signals, file sizes, git activity
- `inventory_dependencies.py` — declared dependency inventory across ecosystems
- `calculate_bus_factor.py` — repository ownership concentration from git history
- `inspect_licenses.py` — repository and package license evidence
- `check_secrets.py` — scan for secrets and credential patterns
- `inspect_containers.py` — container and Dockerfile inspection
- `check_iac_coverage.py` — infrastructure-as-code coverage signals
- `map_api_surface.py` — API route inventory
- `check_migration_consistency.py` — database migration consistency
- `analyze_test_coverage.py` — test coverage signal extraction
- `inventory_model_artifacts.py` — ML model artifact inventory
- `compile_findings.py` — validate, normalize, and rank findings
- `run_due_diligence.py` — orchestrator that runs the appropriate scripts and emits an evidence manifest

Use `run_due_diligence.py` as the default entry point. Script outputs default to
`./.diligence/` rather than the working directory; add that path to the subject's
ignore file, or pass `--output` explicitly, when running against a repository you
do not own. Review the generated JSON outputs and incorporate them into the evidence inventory with appropriate classification and confidence.

### 6. Validate script output before it becomes evidence

**Deterministic does not mean correct.** These scripts are heuristics over a file
tree; each one has a failure mode that produces a confident, wrong number. Before
any script result enters the evidence inventory, cross-check it against an
independent method. A wrong count that reads as authoritative is worse than no
count, because it survives into the report unchallenged.

Minimum checks, each about one command:

| Result | Independent check |
|---|---|
| Secret findings | Group by path prefix. Vendored, generated, lock and binary files dominate raw counts. Confirm at least one finding is a real credential before reporting a total. |
| Migration count | List the actual migration directory. A hand-rolled `NNN_name.sql` runner is common and is reported separately from framework detection. |
| Test file count | Re-count excluding vendored and cache directories. |
| Bus factor | Read `possible_identity_collisions`. One person committing under several name/email spellings inflates the figure. |
| License findings | Confirm the path is tracked in version control. Vendored provider and dependency licenses are not the subject's licensing posture. |
| Dependency counts | Check `errors` for parser failures that silently dropped an ecosystem. |
| Any skipped script | Read the skip `reason`. A skipped analysis is missing evidence, not a clean result. |

Record every correction. Where script output was materially wrong, state that in
the report — it tells the reader which numbers were independently derived and it
is often the most useful section for the next reviewer.

### 7. Verify findings adversarially

Before findings become conclusions, try to **refute** each material one. A finding
that is plausible, internally consistent, and wrong is the characteristic failure
of this work, and it will not be caught by re-reading your own draft.

For every finding rated `high` or `critical`, and for every finding that feeds a
valuation or IP conclusion:

1. State what evidence would have to be true for the finding to be false.
2. Go and look for it.
3. Record the result, including when the finding survives.

Pay particular attention to findings that are unusually damaging to the subject. A
diligence report that overstates weakness is as defective as one that overstates
strength, and it is far more likely to be believed uncritically.

### 8. Identify risks and remediation

For each material finding, produce a structured record containing:

- Finding title and identifier
- Observed condition
- Evidence classification and confidence
- Affected systems and business capability
- Technical consequence
- Business consequence
- Severity (`critical`, `high`, `moderate`, `low`, `informational`)
- Probability / likelihood (`rare`, `unlikely`, `possible`, `likely`, `almost-certain`)
- Compensating controls
- Recommended remediation
- Estimated effort (`small`, `medium`, `large`, `transformational`)
- Recommended owner
- Remediation horizon (`0-30 days`, `31-90 days`, `91-180 days`, `180+ days`)
- Transaction impact (`informational`, `remediation`, `valuation-adjustment`, `condition-to-close`, `deal-threatening`)
- Evidence references

Use `../../assets/finding-template.json` and `../../assets/risk-register-template.csv`.

### 9. Produce transaction-level conclusions

The final report must answer:

- Can the platform support the business plan?
- What technical claims were actually verified?
- What could materially affect valuation?
- What must be resolved before closing?
- What should become a representation or warranty?
- What should be handled through an indemnity, holdback, or remediation plan?
- What investment will be required during the first 100 days?
- Is the intellectual property genuinely transferable and reproducible?

Use `../../assets/executive-report-template.md` for the decision memo and `../../assets/detailed-report-template.md` for the full report.

## Scoring model

Avoid a single composite score. Provide four separate dimensions:

- **Maturity** (`1` ad hoc → `5` optimized) per domain
- **Risk** (`informational`, `low`, `moderate`, `high`, `critical`)
- **Evidence confidence** (`weak`, `moderate`, `strong`)
- **Transaction impact** (`informational`, `remediation`, `valuation-adjustment`, `condition-to-close`, `deal-threatening`)
- **Remediation horizon** (`0-30 days`, `31-90 days`, `91-180 days`, `180+ days`)

A finding can be technically severe but commercially manageable, or technically minor but transaction-critical. Do not average away a critical finding. Full definitions and a default domain weighting model are in `../../references/scoring-rubric.md`.

## Deliverables

Generate up to five artifacts:

1. **Executive diligence memo** — concise decision document for investors, executives, or acquirers. (`../../assets/executive-report-template.md`)
2. **Detailed technical report** — evidence, findings, architecture, scoring, and limitations. (`../../assets/detailed-report-template.md`)
3. **Risk register** — prioritized findings with owners, costs, and remediation timelines. (`../../assets/risk-register-template.csv`)
4. **Technical stack manifest** — structured inventory of technologies, services, dependencies, and ownership. (`../../assets/stack-manifest-template.json`)
5. **100-day remediation plan** — sequenced stabilization and modernization work. (`../../assets/100-day-remediation-plan.md`)

## Required behavior

- **Configuration is not behavior.** A variable, manifest path, feature flag, or
  environment value declares *intent*. Only the code that reads it establishes
  what a system does. Before asserting that a platform *uses* something, trace
  from the configuration to the dispatch path and confirm that code executes.
  Configuration is routinely superseded at registration, overridden at deploy
  time, or left in place after the feature it named was replaced — and a config
  file is exactly the kind of authoritative-looking artifact that invites the
  inference. This is the single most common way a technically careful review
  reaches a confidently wrong conclusion about a product's core capability.
- **Absence of evidence in one location is not absence of the control.** Before
  reporting that something is undocumented or unaddressed, search the repository
  for it. Reporting a gap the subject has already closed elsewhere damages the
  report's credibility and is unfair to the subject.
- Distinguish `verified`, `corroborated`, `management-reported`, `inferred`, `unknown`, and `contradicted` claims on every material statement.
- State scope limitations and missing evidence explicitly.
- Calibrate expectations to stage, product criticality, and customer obligations.
- Do not use a single composite score unless specifically requested; if one is provided, disclose weights and ensure critical findings remain visible.
- Do not issue legal, regulatory, accounting, or investment conclusions beyond the available evidence and reviewer competence.
- Identify critical findings even when aggregate maturity is strong.
- Express uncertainty directly. Use calibrated language:
  - Strong: "The configuration demonstrates..."
  - Moderate: "Available evidence indicates..."
  - Weak: "The review could not verify..." or "Management reports..."
  - Inference: "This suggests..." followed by the basis
  - Contradiction: "This conflicts with..."

## Quality-control checklist

Before finalizing, confirm:

- [ ] Stage and criticality are explicit.
- [ ] Every score cites evidence.
- [ ] `unknown` and `not assessed` are used correctly.
- [ ] Maturity and risk are separated.
- [ ] Critical findings are visible regardless of aggregate score.
- [ ] Confidence is stated independently of severity.
- [ ] Transaction implications are clear for each material finding.
- [ ] A third party could trace each conclusion to its evidence sources.
- [ ] Every script-derived number was cross-checked by an independent method.
- [ ] Every `high` and `critical` finding survived an explicit attempt to refute it.
- [ ] No finding asserts runtime behavior on the basis of configuration alone.
- [ ] Skipped scripts are recorded as missing evidence, not treated as clean results.
