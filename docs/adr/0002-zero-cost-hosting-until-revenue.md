# ADR 0002: Zero-Cost Hosting Until Revenue

- Status: Accepted
- Decision date: 2026-12-16
- Decision owners: Project owner
- Scope: GLM Farm Game hosting and operational infrastructure

## Context

The project has no hosting budget before its first revenue. The project must be developed and, where legally and operationally appropriate, launched using genuinely free infrastructure until revenue is available. Once revenue arrives, the project may move to stronger paid infrastructure, but the first payment is not automatically sufficient to fund a sustainable production setup.

This is a budget constraint and deployment policy. It does not mean free-tier services provide production-grade reliability, unlimited capacity, or guaranteed continuity.

## Decision

Adopt a **Zero-Cost Until Revenue** policy:

1. Before the first game revenue, hosting and infrastructure spending is zero. Use free plans only; do not create paid subscriptions or incur usage charges.
2. The initial deployment may use a static web host/CDN, a serverless or edge API, and a free PostgreSQL offering. Provider selection is deferred until current plan terms and technical limits are checked.
3. Before using any free plan for a public commercial release, verify that its terms permit the intended use. Check quotas, CPU/runtime limits, database limits, inactivity suspension, backups, support, data export, and service continuity risks.
4. Keep game domain logic independent of hosting providers. Separate the web client, API, and database deployment boundaries. Use provider-neutral interfaces and portable data formats.
5. Treat free-tier capacity as unproven until representative load tests are run. Published request quotas must not be translated directly into claims about daily active users or concurrent players.
6. Monitor consumption and errors. Define safe limits, rate limits, graceful degradation, and a response plan for quota exhaustion or provider suspension.
7. After the first revenue, evaluate a paid server and/or managed database. Upgrade only when available revenue can sustainably cover recurring infrastructure, backups, monitoring, and migration costs while retaining a reasonable cash buffer.
8. Preserve player data during migration. Require verified backups, restore tests, schema compatibility checks, integrity checks, and a rollback plan before switching production traffic.
9. If no free provider both permits the intended commercial use and meets the minimum data-safety requirements, do not silently accept the risk. Reduce the public launch scope or defer commercial launch until a compliant option is affordable.

## Consequences

### Benefits

- No hosting expenditure is required before the first revenue.
- The project can validate its core gameplay loop before committing to recurring infrastructure costs.
- Provider-neutral boundaries reduce migration cost and vendor lock-in.
- Upgrade decisions can be based on measured usage and actual revenue.

### Costs and risks

- Free plans may sleep, suspend, throttle, change quotas, or provide limited support.
- Database backup and recovery may require manual work or separate free tooling.
- Free-tier terms may restrict commercial use or impose usage limits that make a public launch unsuitable.
- A successful launch may outgrow free quotas before revenue is sufficient to fund migration.
- Zero hosting spend does not eliminate development, payment, domain, moderation, security, or operational costs.

## Rejected alternatives

- **Use a paid server before revenue:** rejected because it violates the current zero-capital constraint.
- **Tie the game permanently to one free provider:** rejected because quotas and terms can change and migration would become unnecessarily difficult.
- **Assume a request quota guarantees player capacity:** rejected because database throughput, CPU time, concurrency, bandwidth, and request patterns determine real capacity.

## Acceptance criteria

This policy is considered implemented in project planning when:

- Deployment documentation identifies the exact free plans and their current restrictions before public release.
- No required production feature depends on a paid service before revenue.
- The API and game domain can be deployed independently.
- A backup and restore procedure is documented and tested before valuable player progression is exposed.
- A representative load test and quota monitoring are in place before increasing public traffic.
- A post-revenue migration plan includes costs, data integrity checks, and rollback steps.
