# AI and Machine Learning Review

## Purpose

Assess whether AI and machine-learning capabilities are technically credible, reproducible, lawful to operate, economically viable, and defensible. Separate model performance from product value and distinguish proprietary capability from assembled third-party services.

## Evidence to request

- Model and system architecture
- Training and evaluation code
- Dataset inventory and provenance
- Data-use rights and restrictions
- Model cards or equivalent documentation
- Experiment tracking records
- Source revisions and environment specifications
- Model registry and artifact hashes
- Benchmark definitions and raw results
- Baselines and ablation studies
- Inference-service configuration
- Hardware utilization and cost reports
- Monitoring and drift reports
- Human-review procedures
- Safety tests
- Third-party model and dataset licenses
- Patent or invention records where relevant

## Review dimensions

### Problem formulation

Determine whether:

- The target problem is clearly defined.
- The objective function matches customer value.
- Evaluation metrics reflect real-world performance.
- Failure costs are understood.
- AI is necessary or merely decorative.

### Data provenance and rights

Review:

- Dataset origin
- Collection method
- Consent and contractual rights
- Licensing
- Personal or regulated data
- Customer-data use
- Labeling process
- Data quality
- Retention and deletion
- Geographic restrictions
- Synthetic data
- Dataset versioning

Escalate uncertainty about rights to use training or evaluation data.

### Experimental rigor

Review:

- Train, validation, and test separation
- Leakage controls
- Baseline selection
- Statistical significance
- Multiple-run variance
- Hyperparameter selection
- Ablation studies
- Failure analysis
- Benchmark representativeness
- Reproduction instructions
- Negative results

A favorable benchmark is not sufficient when the benchmark is proprietary, unrepresentative, or irreproducible.

### Reproducibility

Determine whether an independent reviewer can recreate the result using:

- Exact source revision
- Environment definition
- Dataset version
- Configuration
- Random seeds
- Model checkpoint
- Hardware specification
- Evaluation script
- Artifact hashes

Classify reproducibility as clean-room verified, internally reproducible, partially reproducible, management-reported, or unknown.

### Model and system performance

Review:

- Accuracy or task-specific quality
- Latency
- Throughput
- Memory use
- Hardware utilization
- Reliability under load
- Performance by segment
- Degradation under distribution shift
- Error severity
- Calibration and confidence
- Comparison to non-ML alternatives

For compression systems, include rate-distortion performance, encode and decode latency, real entropy coding, hardware environment, resolution, content classes, and fallback behavior.

### Production serving

Review:

- Model packaging
- Registry and versioning
- Deployment process
- Rollback
- Canary or shadow testing
- Batch and online consistency
- Feature availability
- Autoscaling
- Hardware dependencies
- Failure handling
- Fallback path
- Tenant isolation
- Observability

### Monitoring and lifecycle management

Review:

- Input distribution monitoring
- Performance drift
- Data quality
- Output quality
- Bias or safety metrics
- Alert thresholds
- Retraining triggers
- Deprecation
- Rollback
- Human escalation

### Economics

Review:

- Training cost
- Inference cost
- Cost per customer or unit
- Hardware availability
- Utilization
- Egress and storage impact
- Third-party API pricing
- Cost sensitivity to growth
- Margin implications

A technically superior model may still be commercially unattractive if serving economics are weak.

### Defensibility and intellectual property

Review:

- Proprietary architecture or methods
- Unique data rights
- Trade-secret controls
- Employee and contractor assignment
- Open-source obligations
- Third-party model restrictions
- Patent posture
- Ease of replication
- Dependence on commodity foundation models
- Operational know-how

Avoid equating complexity with defensibility.

### Safety, fairness, and human oversight

Review as applicable:

- Harm scenarios
- Protected-class performance
- Unsafe output controls
- Human override
- Explainability
- Appeals and correction
- Red-team testing
- Abuse detection
- Auditability

### AI claims verification

For each public or transaction claim, record:

- Exact claim
- Evidence supporting it
- Tested conditions
- Exclusions
- Confidence
- Whether an independent party reproduced it

Examples:

- “Best-in-class” requires a defined comparison set and current, reproducible evidence.
- “Runs on-device” requires device-specific tests, thermal behavior, memory use, and sustained performance.
- “Does not train on customer data” requires architecture, policy, and operational evidence.

## AI/ML risk patterns

- Test-set leakage
- Benchmark cherry-picking
- Missing dataset rights
- Unversioned checkpoints
- Training environment known by one researcher
- No model rollback
- Hidden dependence on a third-party API
- Performance claims based on simulated rather than real outputs
- Costs measured on underutilized or subsidized hardware
- No monitoring after deployment
- Customer data used beyond contractual scope
- Model behavior not separable from manually curated demonstrations

## Finding format

Include:

- Claim or capability reviewed
- Evidence classification and confidence
- Evaluation conditions
- Observed result
- Limitations
- Business relevance
- Technical and legal exposure
- Remediation or validation step
- Transaction recommendation

## Review checklist

- Is the AI problem well formulated?
- Are data rights traceable?
- Can results be reproduced independently?
- Are benchmarks representative and fair?
- Is the serving architecture reliable and economical?
- Are models versioned, monitored, and reversible?
- Is the capability truly proprietary or readily substitutable?
- Are public claims narrower than or equal to the evidence?
