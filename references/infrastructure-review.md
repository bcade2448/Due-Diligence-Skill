# Infrastructure Review

## Purpose

Assess whether infrastructure is reproducible, resilient, observable, secure, cost-aware, and operable by the current or acquiring team.

## Evidence to request

- Cloud account and subscription inventory
- Infrastructure-as-code repositories
- Network diagrams
- Compute, storage, database, and queue inventories
- Kubernetes or container manifests
- CI/CD configuration
- Environment and configuration management
- Backup policies and restore tests
- Disaster-recovery plans and exercises
- Monitoring and alerting configuration
- Service-level objectives
- Capacity and load-test results
- Cloud cost and utilization reports
- Vendor contracts and commitments
- Incident records
- Runbooks

## Review dimensions

### Ownership and account structure

Review:

- Legal and administrative ownership of cloud accounts
- Root or owner access
- Separation of production and nonproduction
- Billing ownership
- Access recovery
- Domain and certificate ownership
- Third-party managed accounts

Transaction risk is elevated when critical accounts are personally owned or cannot be transferred.

### Infrastructure as code

Determine:

- Coverage of production resources
- Drift between code and deployed state
- State-file protection
- Review and approval controls
- Module quality and reuse
- Environment reproducibility
- Secret handling
- Destructive change safeguards

Classify resources as codified, partially codified, manual, or unknown.

### Compute and orchestration

Review:

- Workload placement
- Autoscaling
- Resource limits
- Scheduling constraints
- Image provenance
- Patch strategy
- Node or host lifecycle
- Stateful workloads
- GPU or accelerator dependencies
- Cold-start behavior
- Capacity reservations

### Network architecture

Review:

- Public exposure
- Segmentation
- Ingress and egress controls
- Private connectivity
- DNS dependencies
- Load balancing
- Web application firewall
- DDoS protections
- Cross-region connectivity
- Administrative access paths

### Data stores

Review:

- Availability configuration
- Replication
- Backup coverage
- Point-in-time recovery
- Restore testing
- Scaling limits
- Encryption
- Maintenance and upgrades
- Connection management
- Data residency
- Vendor portability

### Storage and object lifecycle

Review:

- Durability requirements
- Versioning
- Retention
- Lifecycle policies
- Replication
- Access controls
- Large-object performance
- Egress costs
- Orphaned data
- Customer deletion propagation

### Deployment and release operations

Review:

- Artifact immutability
- Environment promotion
- Approval gates
- Automated tests
- Rollback
- Feature flags
- Progressive delivery
- Database migration sequencing
- Emergency changes
- Release traceability

### Reliability engineering

Review:

- Service-level indicators and objectives
- Error budgets
- Availability and latency history
- Failure-domain isolation
- Dependency timeouts
- Capacity headroom
- Chaos or resilience testing
- Runbook quality
- On-call coverage

### Backup and disaster recovery

Do not accept backup configuration as proof of recoverability.

Review:

- Recovery point objective
- Recovery time objective
- Backup scope
- Cross-account or cross-region protection
- Encryption and immutability
- Restore testing
- Dependency recovery order
- Credential and key recovery
- Communication plan
- Exercise outcomes

### Observability

Review:

- Metrics, logs, and traces
- Retention
- Alert routing
- Noise and false positives
- Coverage of critical paths
- Business-level monitoring
- Cost of telemetry
- Sensitive-data handling
- Root-cause capability

### Cost and efficiency

Review:

- Cost by product, tenant, environment, and service
- Unit economics
- Idle resources
- Storage growth
- Data-transfer charges
- Reserved commitments
- Vendor discounts
- GPU utilization
- Autoscaling efficiency
- Cost anomalies
- Forecast assumptions

Avoid treating low cost as inherently positive if it results from fragile or undersized infrastructure.

### Operational ownership

Review:

- On-call responsibility
- Runbooks
- Escalation paths
- Access to production
- Vendor support
- Maintenance windows
- Key-person dependencies
- Operational training

## Infrastructure risk patterns

- Production account owned by an individual
- No tested restore process
- Manual deployment from a developer workstation
- Single availability zone for critical state
- Unbounded cloud spend
- Unsupported database version
- Secrets embedded in deployment files
- Infrastructure state stored insecurely
- No mapping between service cost and customer value
- Critical GPU capacity dependent on spot availability
- Observability that detects symptoms but not causes

## Stage calibration

### Early stage

Accept simple infrastructure when it is documented, recoverable, and proportionate. Focus on existential risks and near-term scaling constraints.

### Growth stage

Expect codified infrastructure, repeatable deployments, tested restores, service ownership, cost attribution, and meaningful resilience.

### Mature or regulated stage

Expect formal objectives, change governance, multi-layer recovery, sustained control evidence, and audited operational processes.

## Finding format

Include:

- Infrastructure component
- Current condition
- Evidence and confidence
- Failure scenario
- Business impact
- Existing controls
- Remediation
- Cost and effort range
- Required sequencing
- Transaction relevance

## Review checklist

- Can the environment be recreated from authoritative sources?
- Can critical data be restored within stated objectives?
- Are failure domains understood and tested?
- Is deployment repeatable and reversible?
- Can operators diagnose incidents quickly?
- Are infrastructure costs attributable and forecastable?
- Can ownership and access transfer cleanly in a transaction?
