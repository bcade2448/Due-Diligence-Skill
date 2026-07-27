# Evidence Standard

## Purpose

Use this standard to determine what can be asserted, how strongly it can be asserted, and how confidence must be communicated in a technical due diligence report. Apply it to every material finding, score, conclusion, and recommendation.

## Governing principles

1. Separate evidence from interpretation.
2. Prefer direct, reproducible evidence over narrative claims.
3. Record both the presence and absence of requested evidence.
4. Do not treat polished documentation as proof that a control operates.
5. Do not treat missing documentation as proof that a control does not exist.
6. Identify contradictions explicitly rather than silently choosing one source.
7. Calibrate conclusions to the company stage, product criticality, regulatory exposure, and transaction context.
8. Preserve an audit trail from conclusion to evidence source.

## Evidence classifications

### Verified

Use when the reviewer directly inspects authoritative evidence and can reproduce or independently confirm the conclusion.

Examples:

- Repository configuration demonstrates branch protection.
- A deployment pipeline successfully runs from a clean environment.
- Cloud configuration shows encryption is enabled.
- Logs demonstrate restoration from backup.
- A benchmark can be rerun from code, model artifacts, and documented data.

Required attributes:

- Source identifier
- Collection date
- Reviewer or automated method
- Scope and limitations
- Reproduction steps when applicable

### Corroborated

Use when multiple independent sources support the same conclusion, but direct verification is incomplete.

Examples:

- Architecture diagrams, infrastructure code, and service manifests align.
- Interview statements match repository history and incident records.
- Cost reports align with documented service topology.

Do not use corroborated when all sources originate from the same unverified narrative.

### Management-reported

Use when a founder, executive, engineer, or document states a claim that has not been independently confirmed.

Examples:

- “The platform supports 10 million users.”
- “Recovery takes under one hour.”
- “No customer data is used for model training.”

State the source and avoid converting the statement into fact.

### Inferred

Use when the conclusion is analytically derived from available evidence but is not directly demonstrated.

Examples:

- A single maintainer for a critical service suggests key-person concentration.
- A rapidly growing database without archival controls suggests future cost pressure.
- Lack of deterministic model packaging suggests reproducibility risk.

Label the inference and state the reasoning chain.

### Unknown

Use when evidence is absent, inaccessible, outdated, or insufficient to support a conclusion.

Unknown is not equivalent to compliant, noncompliant, safe, or unsafe.

### Contradicted

Use when credible evidence conflicts with a stated claim or another authoritative source.

Examples:

- Management states all infrastructure is codified, but production resources exist outside infrastructure as code.
- Documentation says customer data is deleted after processing, while storage records show persistent copies.

Describe each conflicting source and request resolution.

## Evidence strength hierarchy

Use the following order as a default, while accounting for context:

1. Reproducible execution or live system observation
2. Authoritative configuration, source code, logs, or signed records
3. Independent third-party reports or attestations
4. Consistent evidence from multiple internal systems
5. Current technical documentation
6. Historical documentation
7. Structured stakeholder interview
8. Informal assertion

A lower-ranked source can still be decisive when it is the authoritative record for the question.

## Evidence freshness

Classify freshness relative to system change rate:

- Current: reflects the present production state
- Recent: likely representative, with no material intervening change identified
- Stale: may no longer describe the system
- Historical: useful only for trend or incident analysis
- Undated: confidence must be reduced

Do not use a fixed age threshold for all evidence. A six-month-old security scan may be stale, while a two-year-old incorporation document may remain current.

## Evidence completeness

For each domain, record:

- Requested evidence
- Evidence received
- Evidence unavailable
- Evidence intentionally withheld
- Evidence requiring follow-up
- Sampling limitations

Use a coverage statement such as:

> The review covered three of four production repositories, the primary AWS account, and the current CI/CD configuration. Mobile source code, historical incident records, and the secondary disaster-recovery account were not provided.

## Sampling rules

When full inspection is impractical:

1. Define the population.
2. Explain the sample-selection method.
3. Include critical and high-change components.
4. Avoid samples chosen solely by management.
5. State what cannot be generalized from the sample.
6. Increase sampling when evidence is inconsistent.

## Finding evidence record

Every material finding must contain:

- Finding ID
- Claim or condition
- Evidence classification
- Evidence sources
- Observation date
- Affected systems
- Scope limitations
- Confidence level
- Contradictory evidence, if any
- Reviewer interpretation

## Confidence scale

### Strong

Use when direct evidence is current, authoritative, consistent, and sufficiently complete.

### Moderate

Use when evidence is credible but incomplete, sampled, indirect, or partially stale.

### Weak

Use when evidence relies primarily on assertions, inference, limited access, or conflicting sources.

Confidence must describe confidence in the finding, not the severity of the risk.

## Claim language

Use calibrated language:

- Strong: “The configuration demonstrates...”
- Moderate: “Available evidence indicates...”
- Weak: “The review could not verify...” or “Management reports...”
- Inference: “This suggests...” followed by the basis
- Contradiction: “This conflicts with...”

Avoid categorical terms such as “secure,” “scalable,” “compliant,” or “production-ready” without defining the tested scope.

## Negative evidence

Absence of evidence may itself be relevant when a reasonable organization should retain the evidence. Examples include:

- No restore-test record for a critical system
- No dependency inventory for distributed commercial software
- No model provenance record for a proprietary AI product
- No incident history despite known outages

Frame the finding as a control or evidence deficiency, not as proof that the underlying event never occurred.

## Independent reproducibility

For claims involving performance, resilience, security, or AI/ML outcomes, prefer clean-room reproduction. Record:

- Hardware and software environment
- Source revision
- Dataset or test corpus
- Configuration and parameters
- Random seeds
- Artifact hashes
- Measurement method
- Exclusions and failed runs
- Variance across repeated runs

## Data handling

Do not copy secrets, personal data, customer content, or regulated data into the report. Record only the minimum evidence needed. Redact credentials and use secure identifiers for restricted artifacts.

## Evidence retention

Retain, where authorized:

- Evidence index
- Hashes of reviewed artifacts
- Commands and scripts used
- Generated outputs
- Interview notes
- Exceptions and unresolved requests

Do not retain restricted source material beyond the engagement terms.

## Quality-control checklist

Before finalizing a conclusion, verify:

- The evidence supports the exact wording.
- The classification is accurate.
- Confidence is independent of severity.
- Scope and freshness are stated.
- Contradictions are disclosed.
- The business consequence is not overstated.
- A third party could trace the conclusion to its sources.
