# Scoring Rubric

## Purpose

Provide a consistent scoring system without collapsing complex diligence into a misleading single number. Score maturity, risk, evidence confidence, and transaction impact separately.

## Scoring principles

1. Score only the reviewed scope.
2. Calibrate expectations to stage and criticality.
3. Keep evidence confidence separate from control maturity.
4. Do not average away a critical finding.
5. Explain every score with evidence.
6. Use “not assessed” rather than guessing.
7. Treat scores as decision aids, not objective truth.

## Maturity scale

### 1 — Ad hoc

Processes are informal, person-dependent, inconsistently executed, or undocumented. Outcomes rely heavily on individual knowledge.

### 2 — Repeatable

Core practices are performed with some consistency, but coverage, documentation, automation, or ownership remains incomplete.

### 3 — Defined

Practices are documented, owned, and generally implemented across the relevant scope. Exceptions are known and managed.

### 4 — Measured

Performance and control effectiveness are monitored with meaningful metrics. Failures and deviations drive systematic improvement.

### 5 — Optimized

Practices are deeply integrated, continuously improved, and demonstrably effective under changing conditions.

A score of 5 is not expected for most startups and should not be treated as the default target.

## Risk severity scale

### Critical

A credible scenario could cause catastrophic business interruption, major legal or regulatory exposure, loss of core intellectual property, systemic customer harm, or invalidation of the transaction thesis.

### High

A plausible scenario could cause substantial financial, operational, security, customer, or roadmap harm.

### Moderate

The issue is material but constrained by likelihood, impact, scope, or compensating controls.

### Low

The issue has limited impact or represents a reasonable improvement opportunity.

### Observation

No present material risk is identified, but the matter is relevant context or an emerging concern.

## Likelihood scale

- Rare: exceptional circumstances required
- Unlikely: plausible but not expected
- Possible: meaningful chance under foreseeable conditions
- Likely: expected without intervention
- Almost certain: occurring now or expected imminently

Use qualitative judgment unless sufficient data supports quantitative probability.

## Evidence confidence scale

### Strong

Current, authoritative, direct, consistent, and sufficiently complete evidence.

### Moderate

Credible evidence with sampling, indirect verification, limited gaps, or minor staleness.

### Weak

Assertions, inference, incomplete access, stale evidence, or unresolved contradiction dominate.

## Transaction impact scale

1. Informational
2. Post-close remediation
3. Valuation or budget adjustment
4. Covenant, representation, indemnity, or holdback
5. Condition to close or deal-threatening

## Remediation horizon

- Immediate: 0-30 days
- Near term: 31-90 days
- Medium term: 91-180 days
- Long term: more than 180 days

## Effort scale

### Small

Usually localized work by one owner with limited coordination.

### Medium

Multiple components or teams, moderate testing, or process change.

### Large

Cross-functional program, architectural change, significant migration, or external dependency.

### Transformational

Major platform, organizational, or product redesign.

Do not convert these labels into precise cost without engagement-specific inputs.

## Domain scorecard

Score each applicable domain independently:

- Architecture
- Code quality and maintainability
- Infrastructure and operations
- Security
- Data governance
- AI/ML
- Reliability and continuity
- Dependencies and licensing
- Engineering organization
- Roadmap feasibility

For each domain record:

- Maturity score
- Inherent risk
- Residual risk
- Evidence confidence
- Top strengths
- Top findings
- Stage-adjusted target

## Inherent and residual risk

- Inherent risk: exposure before considering controls
- Residual risk: exposure after considering existing controls

A high-inherent-risk business may be acceptable when controls are effective. A low-complexity business may still have high residual risk when basic controls are absent.

## Stage-adjusted targets

### Early stage

Typical target: maturity 2 to 3 in critical areas, with existential risks controlled and a credible path forward.

### Growth stage

Typical target: maturity 3 to 4 in critical areas, with repeatability, ownership, and measured operational performance.

### Mature or regulated stage

Typical target: maturity 4 or greater in critical control areas, with sustained evidence of effectiveness.

These are guidelines, not automatic pass thresholds.

## Overall assessment

Do not calculate a simple arithmetic average as the primary conclusion. Use a structured synthesis:

- Technical thesis supported, partially supported, weakly supported, or not supported
- Number and nature of critical and high findings
- Evidence coverage and confidence
- Required pre-close actions
- Expected remediation burden
- Capacity of the team to execute remediation

An optional weighted score may be used only when weights are disclosed and critical findings remain visible.

## Suggested weighting model

When a numeric summary is required, tailor weights to the transaction. A default software-platform profile may use:

- Architecture: 15%
- Infrastructure and reliability: 15%
- Security: 15%
- Code quality: 10%
- Data governance: 10%
- AI/ML: 10% when applicable
- Dependencies and licensing: 10%
- Engineering organization: 10%
- Roadmap feasibility: 5%

Redistribute the AI/ML weight when not applicable. Never use a weighted total to override a critical finding.

## Scoring examples

### Example A

A pre-seed product uses a coherent monolith, manual deployment, and one primary engineer. Architecture maturity may be 2 or 3, while key-person residual risk is high. The system should not be labeled poor solely because it is not distributed.

### Example B

A mature platform has extensive policies but cannot produce restore-test evidence. Documentation maturity may be high, but recovery control effectiveness and evidence confidence are lower.

### Example C

An AI company reports superior model performance but cannot reproduce the result from retained artifacts. AI/ML maturity may be 1 or 2, evidence confidence weak, and transaction impact potentially 4 or 5.

## Quality-control checklist

- Are stage and criticality explicit?
- Does each score cite evidence?
- Are unknown and not assessed used correctly?
- Are maturity and risk separated?
- Are critical findings visible regardless of aggregate score?
- Is confidence stated?
- Is the transaction implication clear?
