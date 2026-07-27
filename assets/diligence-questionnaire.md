# Technical Due Diligence Questionnaire

Request documentary or system evidence for each answer. Mark unavailable items explicitly rather than leaving blanks.

## Company, product, and transaction context

1. What business capabilities and customer workflows are technically mission-critical?
2. What scale, geographies, customer segments, and regulatory obligations must the platform support during the next 24 months?
3. Which technical claims are material to valuation, differentiation, customer commitments, or the transaction thesis?
4. What technology, personnel, contracts, data, models, domains, and accounts are expected to transfer?
5. Which systems or functions are excluded from the transaction or dependent on a parent, founder, contractor, or affiliate?

## Architecture and product

1. Provide current architecture and data-flow diagrams, including trust boundaries and external dependencies.
2. Identify every production application, service, data store, queue, scheduled job, integration, and administrative interface.
3. Which components are single points of failure or cannot be rebuilt from source and documented configuration?
4. How are tenancy, authorization boundaries, version compatibility, migrations, and backward compatibility handled?
5. Which parts of the system are known prototypes, temporary implementations, or scheduled for replacement?
6. Provide peak and normal workload characteristics, capacity limits, and the evidence supporting scalability claims.

## Software development and quality

1. Provide source repositories, branch protections, code ownership rules, and release procedures.
2. Describe the test strategy and provide recent coverage, integration, performance, and regression results.
3. How are code review, dependency updates, schema migrations, feature flags, and rollback controlled?
4. Identify material technical debt, unsupported components, end-of-life runtimes, and recurring defects.
5. Provide the last 12 months of release history and material production incidents caused by software changes.

## Infrastructure, reliability, and operations

1. Provide cloud account structure, infrastructure-as-code, network diagrams, and environment inventories.
2. What availability, latency, recovery, and data-loss objectives are promised or internally targeted?
3. Provide monitoring, alerting, on-call, incident response, postmortem, backup, and disaster-recovery evidence.
4. When was the last clean-room deployment and restoration test? Provide results and exceptions.
5. Identify manually maintained resources, shared credentials, snowflake servers, and undocumented operational procedures.
6. Provide 12 months of infrastructure spend by service, environment, customer, or workload where available.

## Security and privacy

1. Provide security policies, risk assessments, penetration tests, vulnerability reports, and remediation status.
2. How are identity, privileged access, service accounts, secrets, keys, and customer administrative access managed?
3. Provide data classification, retention, deletion, encryption, residency, subprocessors, and privacy-flow documentation.
4. Describe secure development, dependency scanning, container scanning, logging, endpoint protection, and patch management.
5. List known incidents, reportable events, customer security commitments, and unresolved audit exceptions.
6. Demonstrate tenant isolation and authorization enforcement for material customer-data paths.

## Data, integrations, and analytics

1. Identify authoritative data stores, schemas, ownership, lineage, quality controls, and retention rules.
2. Which external APIs, data providers, customer systems, or licenses are operationally or commercially critical?
3. How are imports, exports, deletions, reconciliation, replay, idempotency, and failed integrations handled?
4. Can customer data and derived data be separated, exported, and deleted according to contract?
5. Identify data migrations, backfills, manual corrections, and known consistency defects.

## AI and ML

1. Inventory production and material research models, versions, purposes, owners, and deployment environments.
2. Provide training data provenance, rights, consent restrictions, transformations, and deletion obligations.
3. Provide reproducible training and evaluation instructions, environment specifications, checkpoints, seeds, and benchmark artifacts.
4. Distinguish internal results, independently reproduced results, synthetic tests, and customer production evidence.
5. Describe model routing, fallbacks, monitoring, drift detection, safety controls, rollback, and human review.
6. Identify third-party models, datasets, weights, licenses, usage restrictions, and model-provider dependencies.
7. Provide inference cost, latency, throughput, accelerator requirements, and capacity evidence at expected scale.
8. Explain how customer data, prompts, outputs, telemetry, and feedback are retained or used for training.

## Intellectual property and third parties

1. Identify founders, employees, contractors, universities, customers, and vendors that contributed material code, models, data, inventions, or designs.
2. Provide invention-assignment and contractor work-product records for technical contributors.
3. Provide open-source and commercial dependency inventories, license reviews, and unresolved obligations.
4. Identify source-available, reciprocal, research-only, noncommercial, field-of-use, and data-license restrictions.
5. Which critical systems depend on nontransferable accounts, personal accounts, credits, licenses, or contracts?

## Engineering organization

1. Provide the engineering organization, role responsibilities, employment status, location, tenure, and planned retention.
2. Map code, infrastructure, data, security, and on-call ownership to named roles.
3. Identify systems understood or operated by only one person.
4. Describe hiring constraints, contractor reliance, roadmap capacity, and succession plans.
5. Demonstrate that a qualified engineer other than the primary author can deploy, operate, and modify each critical system.

## Roadmap and investment

1. Provide the 12- to 24-month product and technical roadmap with staffing and capital assumptions.
2. Which roadmap items are required to meet existing contracts, regulatory obligations, or scale expectations?
3. What deferred maintenance or modernization work is embedded in the roadmap?
4. What technical investment is expected during the first 100 days and first year after the transaction?
5. Which milestones depend on unproven research, unavailable hires, vendor approvals, or future financing?
