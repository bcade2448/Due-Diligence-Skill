# Security Review

## Purpose

Assess material security risk, control design, operating effectiveness, and transaction exposure. This review is not a penetration test, compliance certification, or legal opinion unless separately scoped.

## Scope framing

Establish:

- Products and environments in scope
- Data classifications
- Customer and regulatory obligations
- Threat model
- Shared-responsibility boundaries
- Prior audits or certifications
- Known incidents and open findings
- Access limitations

## Evidence to request

- Security policies and standards
- Asset inventory
- Data-flow diagrams
- Identity provider configuration
- Access-control matrices
- Cloud security configuration
- Vulnerability scan results
- Penetration-test reports
- Secure development lifecycle documentation
- Dependency and container scans
- Secret-management configuration
- Incident-response plan and exercises
- Security incident history
- Backup and restore evidence
- Vendor risk records
- Compliance reports
- Data retention and deletion procedures

## Review domains

### Governance and ownership

Review:

- Named security responsibility
- Risk acceptance process
- Policy approval and review cadence
- Security training
- Exception management
- Board or executive reporting
- Security roadmap and budget

Small companies may not need a dedicated security team, but accountability must be explicit.

### Asset and data inventory

Determine whether the organization knows:

- What systems exist
- Where sensitive data resides
- Who owns each system
- Which vendors process data
- Which assets are internet-exposed
- Which systems are unsupported or unmanaged

### Identity and access management

Review:

- Single sign-on coverage
- Multi-factor authentication
- Privileged access
- Role design
- Joiner, mover, and leaver process
- Service accounts
- Shared credentials
- Break-glass access
- Access review cadence
- Customer tenant isolation

### Application security

Review:

- Authentication and authorization enforcement
- Input validation and output encoding
- Session and token handling
- API authorization
- File upload and processing controls
- Rate limiting
- Security headers
- SSRF, injection, and deserialization exposure
- Administrative interfaces
- Abuse prevention

### Secure software development lifecycle

Review:

- Code review requirements
- Branch protection
- Static and dynamic analysis
- Dependency scanning
- Secret scanning
- Threat modeling
- Security test coverage
- Release approval
- Vulnerability remediation targets
- Developer security training

### Cloud and infrastructure security

Review:

- Account and project separation
- Network segmentation
- Public exposure
- Encryption
- Key management
- Logging
- Baseline configuration
- Workload identity
- Container and orchestration security
- Infrastructure drift
- Administrative access

### Secrets and key management

Review:

- Storage location
- Rotation
- Scope and least privilege
- Exposure in repositories, logs, and build systems
- Production versus development separation
- Revocation process
- Customer-managed keys, where promised

### Vulnerability management

Review:

- Discovery sources
- Triage ownership
- Severity methodology
- Remediation service levels
- Exception process
- Patch cadence
- External exposure prioritization
- Verification of closure

A scan without remediation governance is not an effective program.

### Logging, detection, and response

Review:

- Security event logging
- Centralization and retention
- Alert coverage
- On-call response
- Incident classification
- Evidence preservation
- Customer notification procedures
- Tabletop exercises
- Lessons learned and remediation

### Data protection and privacy engineering

Review:

- Encryption in transit and at rest
- Data minimization
- Retention and deletion
- Backup copies
- Production data in development
- Personal and regulated data handling
- Customer data segregation
- Data export and erasure
- Model training or analytics use of customer data

Do not make legal compliance conclusions without qualified counsel.

### Third-party and supply-chain risk

Review:

- Critical vendors
- Open-source dependencies
- Software bill of materials
- Package provenance
- Build integrity
- Vendor access
- Subprocessor management
- Contractual security obligations
- Concentration risk

### Business continuity and recovery

Review security implications of:

- Ransomware
- Credential compromise
- Cloud account loss
- Source-code compromise
- Data corruption
- Key-person loss

## AI/ML security considerations

Review:

- Model and dataset provenance
- Training-data authorization
- Model artifact integrity
- Prompt injection or adversarial input, where relevant
- Model extraction and inversion risk
- Data leakage through outputs or logs
- Tenant isolation during inference
- Third-party model terms
- Safety filter bypass
- Model supply-chain dependencies
- Reproducible deployment and rollback

## Severity guidance

### Critical

A credible path exists to catastrophic data loss, systemic compromise, regulatory exposure, or prolonged business interruption, with weak or absent controls.

### High

A material compromise or outage is plausible and would cause substantial business harm.

### Moderate

The weakness is meaningful but constrained by likelihood, impact, or compensating controls.

### Low

The weakness has limited impact or is primarily a maturity improvement.

Do not determine severity from vulnerability scanner labels alone.

## Transaction-sensitive findings

Escalate findings involving:

- Undisclosed breaches
- Material customer-data misuse
- Systemic tenant-isolation failures
- Unlicensed or unauthorized software
- Inability to revoke former employee access
- Unsupported critical infrastructure
- Unverified compliance representations
- Security obligations that exceed actual controls
- Unresolved high-risk penetration-test findings

## Finding format

Include:

- Control objective
- Observed condition
- Evidence classification and confidence
- Threat scenario
- Likelihood and impact
- Affected data and systems
- Compensating controls
- Remediation
- Validation method
- Transaction recommendation

## Review limitations

State explicitly whether the engagement included:

- Source-code review
- Configuration review
- External scanning
- Penetration testing
- Social engineering
- Production access
- Compliance mapping

Never imply these activities occurred when they did not.

## Review checklist

- Are critical assets and data known?
- Is privileged access controlled and reviewable?
- Are vulnerabilities found and remediated?
- Can incidents be detected and contained?
- Are customer promises consistent with actual controls?
- Are software and AI supply chains traceable?
- Do any findings materially affect transaction value or closing conditions?
