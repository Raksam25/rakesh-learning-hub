# SDET Domain: SaaS and Enterprise B2B

*Last updated: 2026-12-25.*

> Tenant isolation, SSO and SCIM, entitlements and metering, migrations and the data lifecycle. Part of the [SDET Domain Playbook](SDET_Domain_Playbook.md), which has the method for approaching an unfamiliar domain and the cross-domain comparison. Related domains: [Fintech and Payments](SDET_Domain_Fintech.md). General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [Vocabulary](#1-vocabulary)
2. [Lifecycle](#2-lifecycle)
3. [Top risks](#3-top-risks)
4. [Test scenarios worth having](#4-test-scenarios-worth-having)
5. [Test strategy](#5-test-strategy)
6. [Example: tenant isolation sweep](#6-example-tenant-isolation-sweep)
7. [Example: plan and entitlement matrix](#7-example-plan-and-entitlement-matrix)
8. [Case study: a multi-tenant SaaS from signup to invoice](#8-case-study-a-multi-tenant-saas-from-signup-to-invoice)
9. [Interview Questions with Answers](#9-interview-questions-with-answers)

---

## 1. Vocabulary

| Term | Meaning |
|---|---|
| **Tenant** | One customer organization using the shared service. |
| **Multi-tenancy models** | Shared database with a tenant column, schema per tenant, or database per tenant: a trade-off between isolation, cost and operations. |
| **Noisy neighbour** | One tenant's heavy usage slowing down the others. |
| **RBAC / ABAC** | Role-based / attribute-based access control. |
| **SSO** | Single sign-on through SAML or OpenID Connect, with the customer's identity provider. |
| **SCIM / JIT** | Automated user provisioning and deprovisioning / creating users at first login. |
| **Entitlement** | What a plan or contract allows: features, seats, limits and usage quotas. |
| **Metering** | Measuring usage (seats, API calls, storage) for billing and limits. |
| **Feature flag** | Runtime switch controlling a feature per tenant, plan or percentage. |
| **Expand / contract** | A migration pattern: add the new schema, run both, then remove the old one. |
| **Data residency** | A requirement to keep a tenant's data in a region. |
| **SOC 2 / ISO 27001** | Security audit and certification schemes that enterprise customers ask for. |
| **SLA / SLO** | The uptime or performance promise to customers / the internal target behind it. |

## 2. Lifecycle

```
Sign-up or sales-led onboarding -> Tenant provisioned (plan, region, SSO, SCIM) -> Users and roles
  -> Usage (features, API, integrations) -> Metering -> Invoice
  -> Plan change (upgrade, downgrade, seat change, trial end) -> Renewal or churn
  -> Offboarding (export, deletion, retention)
```

## 3. Top risks

| Risk | Why it happens |
|---|---|
| **Cross-tenant data exposure** | A missing tenant filter in one query, cache, search index, file path, background job or log. The most serious SaaS defect. |
| **Broken object-level authorization** | The API trusts a resource ID without checking ownership (IDOR/BOLA). |
| **Permission bugs** | Roles that grant too much, inheritance surprises, stale permissions after a role change. |
| **SSO and provisioning errors** | SAML assertion handling, clock skew, wrong attribute mapping, deprovisioned users who still have access. |
| **Entitlement mismatch** | A feature available on the wrong plan, or blocked on the right one; limits not enforced; downgrade leaves data in an odd state. |
| **Metering and billing errors** | Missed or double-counted usage, wrong proration, and invoices that do not match usage. |
| **Noisy neighbour** | No quotas or rate limits per tenant; one tenant's import job slows everyone. |
| **Upgrades and compatibility** | A deployment that breaks integrations, custom configuration or API clients; large tenants whose data migration takes hours. |
| **Data lifecycle** | Export is incomplete, deletion misses a store (search, cache, backups policy), retention is not honoured. |
| **Flag and config sprawl** | The number of flag and configuration combinations exceeds anything you can test fully. |
| **Integration marketplace** | Third-party apps with OAuth scopes, webhooks and rate limits. |
| **Residency and compliance** | Data processed or logged in the wrong region. |

## 4. Test scenarios worth having

**Tenant isolation**
- For every endpoint that takes a resource ID, a token from tenant B must not read, change or delete tenant A's resource (403 or 404; 404 avoids revealing existence). Generate these tests from the API specification (see section 6).
- Isolation beyond the API: search indexes, caches (the key includes the tenant), file storage paths, exports, background jobs and scheduled reports, email and webhook payloads, logs and analytics.
- Database-level protections (row-level security, schema or database per tenant) tested directly.

**Authentication and access**
- Roles: each role against each action as a matrix; permission changes apply immediately; least privilege defaults.
- SSO: valid and invalid assertions, expired and replayed assertions, tampered signatures, clock skew, wrong audience, IdP-initiated vs SP-initiated login, and fallback login rules.
- SCIM: create, update and **deprovision** (the user loses access, sessions end, and data is reassigned as designed).
- API keys and OAuth apps: scopes, rotation and revocation.

**Plans, entitlements and billing**
- A plan-by-feature matrix (see section 7), plus upgrade, downgrade, trial start and end, seat changes and cancellation.
- Metering: usage events are counted once (idempotent), late events land in the right period, and the invoice equals the metered usage and the price book.
- Limits and quotas: behaviour at, just below and above the limit; soft vs hard limits; the message and the upgrade path.

**Upgrades and compatibility**
- Zero-downtime deployment: old and new versions run together, with expand/contract database migrations tested on **production-sized** tenant data.
- API versioning and backward compatibility: consumer contract tests for public APIs and webhooks; a deprecation policy with tests for the old version.
- Customer-specific configuration and customization survive upgrades.

**Data lifecycle**
- Export is complete and in the documented format; import handles bad data without partial corruption.
- Deletion removes the tenant's or user's data from every store (database, search, cache, object storage, analytics) within the promised time; retention rules hold.
- Residency: a tenant in region A never has data processed or stored in region B.

**Non-functional**
- Noisy neighbour: a heavy tenant does not break the latency of the others (per-tenant rate limits and queues).
- Scale: a very large tenant (millions of records, thousands of users) for listing, search, permissions and reports.
- Reliability: SLO monitoring, failover and tenant-level restore.

## 5. Test strategy

| Layer | Approach |
|---|---|
| **Isolation** | Automated sweeps generated from the API specification, run on every build. Treat a failure as a release blocker. |
| **Authorization** | A permission matrix tested at the API level, since UI-only checks are bypassable. |
| **Entitlements and billing** | Table-driven tests over plans, features and usage, with a controllable clock for billing periods. |
| **Contract** | Consumer contracts for public APIs, webhooks and integrations. |
| **Migration** | Rehearse each migration on a copy of the largest tenants. |
| **Flags** | Pairwise combinations of the flags that interact, plus a test of the default and the all-on state. |
| **Production** | Canary releases by tenant, synthetic checks per region, and per-tenant error and latency monitoring. |
| **Security** | Dependency and image scanning, penetration tests, and the evidence collection that SOC 2 requires. |

## 6. Example: tenant isolation sweep

```java
static Stream<Endpoint> resourceEndpoints() {
    return OpenApi.load("openapi.yaml").operations().stream()
        .filter(op -> op.hasPathParameter("id"))          // every endpoint addressing a single resource
        .map(Endpoint::from);
}

@ParameterizedTest(name = "{0}")
@MethodSource("resourceEndpoints")
void tenantBCannotTouchTenantAResources(Endpoint e) {
    String idOfA = seed.createFor(tenantA, e.resourceType());

    Response r = call(e, idOfA, tokenFor(tenantB));

    assertThat(r.statusCode()).isIn(403, 404);                 // never 200 or 204
    assertThat(r.asString()).doesNotContain(seed.marker(idOfA));
    assertThat(seed.isUnchanged(tenantA, e.resourceType(), idOfA)).isTrue();   // a write or delete did not work either

    // control: the owner CAN make the same request, so the 403/404 was not a wrong URL or body
    assertThat(call(e, idOfA, tokenFor(tenantA)).statusCode()).isBetween(200, 299);
}

static Response call(Endpoint e, String id, String token) {
    RequestSpecification request = given().auth().oauth2(token);
    if (e.hasBody()) request.contentType(ContentType.JSON).body(e.sampleBody());   // a valid body
    return request.request(e.method(), e.path(), id);
}
```

The sweep scales with the API: a new endpoint is covered automatically as soon as it is in the specification.

## 7. Example: plan and entitlement matrix

```java
@ParameterizedTest(name = "{0}")
@CsvSource(delimiter = '|', textBlock = """
    # case                            | plan       | feature        | usage | expected
    free plan has no SSO              | FREE       | SSO            | 0     | DENIED
    team plan has no audit export     | TEAM       | AUDIT_EXPORT   | 0     | DENIED
    enterprise has SSO                | ENTERPRISE | SSO            | 0     | ALLOWED
    team seat limit, last seat        | TEAM       | ADD_SEAT       | 9     | ALLOWED
    team seat limit, over             | TEAM       | ADD_SEAT       | 10    | LIMIT_REACHED
    trial behaves as team             | TRIAL      | ADD_SEAT       | 9     | ALLOWED
    """)
void entitlementsFollowThePlan(String name, String plan, String feature, int usage, String expected) {
    Tenant t = tenants.create(Plan.valueOf(plan), usage);
    assertThat(entitlements.check(t, Feature.valueOf(feature)).name()).isEqualTo(expected);
}

@Test
void downgradeKeepsDataAndBlocksNewUse() {
    Tenant t = tenants.create(Plan.ENTERPRISE).withSsoConfigured();
    billing.changePlan(t, Plan.TEAM);

    assertThat(entitlements.check(t, Feature.SSO).name()).isEqualTo("DENIED");
    assertThat(sso.configurationFor(t)).isNotNull();          // configuration is kept, so an upgrade can restore it
}
```

## 8. Case study: a multi-tenant SaaS from signup to invoice

> A **composite reference architecture** built from common industry patterns, not any one vendor's system. Names and numbers are illustrative.

### 8.1 Context

A B2B SaaS product serves thousands of customer organisations (tenants) on shared infrastructure. A customer signs up, connects single sign-on (SSO), provisions users by SCIM, uses the product, and is billed on seats plus metered usage. Plans decide which features are on. One customer must never see another's data.

### 8.2 Architecture

```mermaid
flowchart TD
    User["Users"] --> Edge["Gateway and auth"]
    IdP["Customer IdP"] -. "SSO and SCIM" .-> Edge
    Edge --> App["Application services"]
    App --> Ent["Entitlement service"]
    Ent --> Plans[("Plans and feature flags")]
    App --> DB[("Tenant data: shared schema with tenant id")]
    App --> Ev{{"Usage events"}}
    Ev --> Meter["Metering pipeline"]
    Meter --> Bill["Billing system"]
    Bill --> PSP["Payment provider"]
    App --> Search[("Search index")]
    App --> Hook["Customer webhooks"]
    Admin["Admin and support tools"] --> App
```

### 8.3 End-to-end flow

```mermaid
sequenceDiagram
    participant A as Admin of tenant T1
    participant E as Edge and auth
    participant S as App services
    participant N as Entitlements
    participant M as Metering
    participant B as Billing
    A->>E: Sign up and configure SSO
    A->>S: Provision users through SCIM
    S->>N: Check feature for plan
    N-->>S: Allowed
    S->>M: Usage event per API call
    M->>M: Aggregate by tenant and period
    M->>B: Usage totals at period end
    B-->>A: Invoice with seats and usage
    A->>S: Upgrade plan mid-period
    S->>B: Prorated charge
```

| Step | State change | What can go wrong |
|---|---|---|
| SSO and SCIM | Users created, disabled | A removed user keeps access; group-to-role mapping wrong |
| Request | Tenant context set | Missing tenant filter returns another tenant's rows; cache key lacks tenant id |
| Entitlement | Feature on or off | Downgrade leaves paid features on; trial expiry not enforced |
| Metering | Usage counted | Duplicate or lost events; late events change a closed period |
| Billing | Invoice issued | Proration wrong; tax by region wrong |
| Offboarding | Data deleted or exported | Deleted tenant data remains in backups, search or logs |

### 8.4 Test map

| Layer | What it proves | How |
|---|---|---|
| Unit | Entitlement rules, proration, metering aggregation | Plan matrix: plan x feature x state |
| Contract | IdP, SCIM and webhook payloads | Schema and conformance tests |
| Component | Tenant isolation in every data path | Isolation sweep: every endpoint with a token from tenant T2 |
| Integration | Usage events to invoice | Containers; replay duplicate and late events |
| E2E | Signup, SSO login, upgrade, invoice | Test IdP; a few journeys only |
| Security | Authorization and secrets | Negative tests for each role; scan for missing tenant filters |
| Production | Isolation and billing health | Canary tenants; alerts on cross-tenant query patterns |

Not tested end to end: every combination of flags and plans (use pairwise selection) and the identity provider's internals.

### 8.5 A traced end-to-end test

1. Create tenants T1 and T2 with data. Call every list and get endpoint as a T1 user using T2 ids; assert 404 or 403 and no data leaks, including in search and exports.
2. Provision a user through SCIM and log in via the test IdP. Disable the user in the IdP and assert access ends within the agreed time.
3. Send 1,000 usage events: 30 are duplicates, and 10 of the 970 unique events arrive late. Assert the aggregates total 970 and the late events are handled by the late-event rule for their period.
4. Downgrade T1 and assert the premium feature is blocked, existing data is retained and the invoice shows the prorated credit.
5. Delete T1 and assert its data is gone from the database, search index and exports.

### 8.6 Lessons

- Tenant isolation is the top risk; test it **systematically** (every endpoint, every cache, every export) rather than by sample.
- Entitlements are a matrix; generate the tests from the plan table.
- Production-sized tenants reveal performance and migration problems that small test tenants hide.

### 8.7 Inside the entitlement and metering service

> The service that carries the most risk in this design, opened up one level (C4 level 3). Names are illustrative.

#### Internals

```mermaid
flowchart TD
    Req["Request with tenant context"] --> Chk["Entitlement checker"]
    Chk --> Plans[("Plans, features, limits")]
    Chk --> Cache["Entitlement cache keyed by tenant"]
    Req --> Col["Usage collector"]
    Col --> Dedup["Deduplicator by event id"]
    Dedup --> Raw[("Raw usage store")]
    Raw --> Agg["Aggregator by tenant and period"]
    Agg --> Close["Period closer"]
    Close --> Exp["Invoice export"]
    Exp --> Bill["Billing system"]
    Plans --> Chg["Plan change handler"]
    Chg --> Cache
```

#### Lifecycle of a subscription

```mermaid
stateDiagram-v2
    [*] --> Trial
    Trial --> Active : payment method added
    Trial --> Expired : trial ended
    Active --> PastDue : payment failed
    PastDue --> Active : payment recovered
    PastDue --> Suspended : grace period over
    Suspended --> Active : paid
    Active --> Cancelled : customer cancels
    Suspended --> Cancelled : customer cancels
    Cancelled --> Deleted : retention period over
    Expired --> [*]
    Deleted --> [*]
```

Each state decides which features work, which data is kept and what is billed.

#### Contracts and data ownership

| Item | Owner or interface | Test |
|---|---|---|
| Plan and feature definitions | Entitlement service (one source) | Matrix test: plan x feature x state |
| Usage events | Application services publish | Duplicate, late and out-of-order events |
| Cache | Entitlement service | A plan change shows up everywhere within the agreed time |
| Invoice lines | Billing system | Usage totals match the invoice |

#### Failure path

```mermaid
sequenceDiagram
    participant A as App
    participant M as Metering
    participant P as Period closer
    participant B as Billing
    A->>M: Usage event E1 on 30 June
    P->>M: Close June
    M->>B: June totals
    A->>M: Event E2 dated 30 June arrives on 2 July
    M->>M: Period closed so late rule applies
    M->>B: Adjustment on the next invoice
```

#### Where the tests attach

- **Entitlement checker:** generate the plan matrix as parameterized tests; one extra case per tenant-specific override.
- **Cache:** a downgrade must take effect on the next request; keys must include the tenant id.
- **Deduplicator and aggregator:** repeated and reordered events; totals equal the raw count.
- **Period closer:** events just before and after the close; the late-event rule is applied once.

## 9. Interview Questions with Answers

### Q1. How do you test multi-tenant isolation in a SaaS product?

**Answer:** I treat a cross-tenant leak as the worst defect and automate for it. From the API specification, I generate a test for every endpoint that takes a resource ID: a token from tenant B must get 403 or 404 on tenant A's resource, for reads, writes and deletes, and the response must not contain A's data. Then I go beyond the API: search indexes, cache keys, file paths, exports, background jobs, emails and webhooks, logs and analytics. Where the database enforces isolation (row-level security, schema or database per tenant), I test that layer directly. New endpoints are covered as soon as they appear in the specification.

### Q2. How do you test SSO and user provisioning (SAML, OIDC, SCIM)?

**Answer:** Authentication: valid assertions, and the invalid ones that attackers or misconfiguration produce, such as expired, replayed, tampered signature, wrong audience and clock skew. I test IdP-initiated and SP-initiated flows, attribute mapping, just-in-time creation, and the fallback login rules. Provisioning: create, update and especially **deprovisioning**, where the user loses access immediately, sessions end and owned data is handled as designed. I use a test identity provider in CI, with a real one in a few end-to-end checks.

### Q3. How do you test billing, usage metering and entitlements?

**Answer:** Entitlements are a matrix of plan by feature by usage, so I test it with a table that includes boundary values (the last seat, the first over the limit) and transitions (upgrade, downgrade, trial end, cancellation). Metering needs idempotency, correct period assignment for late events and a reconciliation: the invoice equals the metered usage times the price book. A controllable clock lets me run billing periods in seconds. After a downgrade, data and configuration are kept and new use is blocked, so an upgrade restores the state.

### Practice prompts (answer aloud)

1. A customer saw another tenant's report by email. Walk through containment, investigation and the missing test.
2. Design the tests for moving one large tenant to its own database with no downtime.
