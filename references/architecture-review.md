# Architecture Review

## Purpose

Assess whether the technical architecture is coherent, maintainable, resilient, appropriately scalable, and capable of supporting the stated business plan. Evaluate fitness for purpose rather than conformity to a preferred architecture style.

## Required context

Establish before scoring:

- Product and customer segments
- Critical user journeys
- Availability and latency expectations
- Current and projected scale
- Data sensitivity and regulatory exposure
- Deployment environments
- Engineering team size and experience
- Roadmap and transaction thesis

## Evidence to request

- Current architecture diagrams
- Service and repository inventory
- API specifications
- Data-flow diagrams
- Infrastructure-as-code repositories
- Deployment manifests
- Database schemas and migration history
- Queue, cache, and event topology
- Observability dashboards
- Capacity plans and load-test results
- Incident and postmortem records
- Architecture decision records
- Third-party service inventory

## Review dimensions

### System decomposition

Determine whether components have clear responsibilities and stable boundaries.

Review:

- Coupling and cohesion
- Shared database dependencies
- Hidden cross-service contracts
- Circular dependencies
- Duplicate business logic
- Boundary ownership
- Versioning strategy
- Compatibility management

Do not assume microservices are superior. A well-structured monolith may be lower risk than fragmented services.

### Critical paths

Map end-to-end flows for:

- Authentication
- Core product transaction
- Data ingestion and processing
- Billing or entitlement
- Administrative actions
- Model inference, where applicable
- Failure and rollback paths

For each path, identify dependencies, state transitions, timeout behavior, retry behavior, and recovery mechanism.

### Scalability

Assess scalability against stated demand, not hypothetical internet scale.

Review:

- Horizontal and vertical scaling limits
- Stateful bottlenecks
- Database query patterns and index strategy
- Partitioning and sharding readiness
- Queue throughput and backpressure
- Cache invalidation and consistency
- Large-object handling
- Rate limiting
- Tenant isolation
- Load-test realism
- Cost elasticity

Classify scaling evidence as demonstrated, modeled, asserted, or unknown.

### Reliability and fault tolerance

Review:

- Single points of failure
- Redundancy across zones or regions
- Retry storms and cascading failure risk
- Circuit breakers and bulkheads
- Graceful degradation
- Idempotency
- Data consistency under failure
- Backup and restoration
- Disaster-recovery architecture
- Dependency outage behavior

Distinguish design intent from tested behavior.

### Data architecture

Review:

- Systems of record
- Data ownership
- Transaction boundaries
- Consistency requirements
- Schema evolution
- Data duplication
- Retention and deletion
- Analytical versus transactional workloads
- Lineage and provenance
- Multi-tenant isolation

Identify irreversible or high-cost migrations.

### Integration architecture

Review:

- External API dependencies
- Webhooks and event contracts
- Authentication methods
- Versioning and deprecation
- Retry and replay behavior
- Vendor lock-in
- Data portability
- Failure isolation

Estimate business exposure to each critical third party.

### Deployment architecture

Review:

- Environment parity
- Reproducibility
- Infrastructure as code
- Immutable artifacts
- Configuration management
- Rollback behavior
- Progressive delivery
- Database migration safety
- Secret injection
- Manual production steps

### Observability architecture

Review whether operators can detect and diagnose failures.

Inspect:

- Metrics, logs, and traces
- Correlation identifiers
- Service-level indicators
- Alert quality
- Dashboard coverage
- Business-event monitoring
- Log retention
- Sensitive-data exposure in telemetry

### Evolution and maintainability

Review:

- Architecture decision records
- Deprecated components
- Upgrade paths
- Refactoring constraints
- Testability
- Local development setup
- Build and deployment duration
- Team ownership
- Cognitive load

## AI/ML architecture considerations

When the product includes AI or machine learning, review:

- Separation of training, evaluation, packaging, and serving
- Model registry and artifact versioning
- Feature and dataset versioning
- Online/offline consistency
- Hardware dependencies
- Batch versus real-time paths
- Model fallback behavior
- Determinism and reproducibility
- Drift monitoring
- Human review boundaries
- Safety and policy enforcement
- Inference cost and capacity

## Architecture risk patterns

Common patterns include:

- Critical shared database with weak ownership boundaries
- Production resources created manually
- Single-region deployment for a mission-critical product
- Unbounded synchronous dependency chains
- Non-idempotent retries
- Unversioned APIs or model artifacts
- Business logic embedded in client applications
- Irreplaceable third-party service
- Architecture understood by one person
- Roadmap dependent on an unproven platform rewrite

## Fitness-for-stage calibration

### Early stage

Accept manual controls and architectural simplicity when risks are known, reversible, and aligned with current scale. Require clarity around the path to the next stage.

### Growth stage

Expect repeatable deployment, clear ownership, tested recovery, capacity evidence, and reduction of critical concentration risks.

### Mature or regulated stage

Expect formal service objectives, strong change controls, evidence of resilience, traceable data flows, and sustained operational governance.

## Architecture finding format

For each finding, state:

- Current condition
- Evidence and confidence
- Affected business capability
- Failure or scaling scenario
- Likelihood and impact
- Existing compensating controls
- Recommended remediation
- Estimated effort and sequencing
- Whether remediation is required before close or post-close

## Deliverable requirements

Include:

- Current-state architecture summary
- Critical-path diagram or narrative
- Top architectural strengths
- Top architectural risks
- Scalability constraints
- Resilience gaps
- Major modernization dependencies
- 12- to 24-month architectural implications

## Review checklist

- Does the architecture match the product's actual needs?
- Are critical dependencies and failure modes known?
- Is scaling supported by evidence?
- Can the system be reproduced and recovered?
- Are data ownership and consistency explicit?
- Can the team safely evolve the system?
- Are major claims verified rather than asserted?
