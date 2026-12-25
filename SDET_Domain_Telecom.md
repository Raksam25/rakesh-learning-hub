# SDET Domain: Telecom

*Last updated: 2026-12-25.*

> Rating and billing, mediation and CDRs, order-to-activate, real-time charging and revenue assurance. Part of the [SDET Domain Playbook](SDET_Domain_Playbook.md), which has the method for approaching an unfamiliar domain and the cross-domain comparison. Related domains: [Banking](SDET_Domain_Banking.md). General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [Vocabulary](#1-vocabulary)
2. [Order-to-activate and usage-to-cash](#2-order-to-activate-and-usage-to-cash)
3. [Top risks](#3-top-risks)
4. [Test scenarios worth having](#4-test-scenarios-worth-having)
5. [Test strategy](#5-test-strategy)
6. [Example: table-driven rating](#6-example-table-driven-rating)
7. [Example: mediation de-duplication and late records](#7-example-mediation-de-duplication-and-late-records)
8. [Case study: post-paid mobile, from order to invoice](#8-case-study-post-paid-mobile-from-order-to-invoice)
9. [Interview Questions with Answers](#9-interview-questions-with-answers)

---

## 1. Vocabulary

| Term | Meaning |
|---|---|
| **BSS** | Business Support Systems: CRM, product catalog, order management, charging and billing, customer care. |
| **OSS** | Operations Support Systems: provisioning, network inventory, service assurance, fault and performance management. |
| **MSISDN / IMSI / ICCID** | The phone number / the subscriber identity on the SIM / the SIM card serial number. |
| **eSIM** | A downloadable SIM profile; activation and transfer flows are a test area on their own. |
| **CDR / xDR** | Call (or usage) Detail Record: one record of usage (voice, SMS, data session) used for charging. |
| **Mediation** | Collects, normalizes, de-duplicates and enriches raw network records before rating. |
| **Rating** | Pricing a usage record: tariffs, tiers, bundles, free units, roaming rates. |
| **Online charging (OCS)** | Real-time charging with credit control, used for prepaid and for quota enforcement during a session. |
| **Offline charging** | Records collected and rated later in batch, typical for postpaid. |
| **Policy (PCRF/PCF)** | Controls quality of service, throttling and fair-use limits per subscriber. |
| **Bill run / bill cycle** | The periodic job that aggregates charges into invoices. |
| **Proration** | Charging part of a period when a plan starts, ends or changes mid-cycle. |
| **MNP** | Mobile number portability: moving a number between operators, within regulated time windows. |
| **Roaming** | Using another operator's network; usage arrives as files (for example TAP) later, often days after the event. |
| **TM Forum** | The industry body behind the Open APIs, eTOM process map and SID data model. |
| **SIP / Diameter / SMPP** | Signalling for voice and IMS / charging and policy / SMS messaging. |
| **Revenue assurance** | The function that finds leakage: usage that is not billed, billed wrongly or billed twice. |

## 2. Order-to-activate and usage-to-cash

```
Order-to-activate:
  Catalog (plan + bundle) -> Order captured -> Order decomposed into technical tasks
  -> Provisioning across systems (HLR/HSS, billing, network, SIM/eSIM, CRM)
  -> Service active -> Customer notified

Usage-to-cash:
  Network event -> Mediation (collect, dedupe, enrich) -> Rating / online charging
  -> Balance or bill -> Bill run -> Invoice -> Payment -> Collections
  -> Reconciliation and revenue assurance
```

Both flows cross many systems from different vendors, so most defects are in the **hand-offs** and in **time**.

## 3. Top risks

| Risk | Why it happens |
|---|---|
| **Incorrect rating or billing** | Tiered tariffs, free units, rollover, expiry, time-of-day rates, bundles that combine, and rounding of seconds and bytes. |
| **Revenue leakage and over-billing** | Usage missing from mediation, dropped or duplicated CDRs, rated at the wrong tariff. Over-billing is a regulatory and reputation problem. |
| **Order fallout** | A multi-system order succeeds in billing but fails in the network, leaving a customer who is billed without service. |
| **Provisioning inconsistencies** | Systems disagree about a subscriber's state after partial failures or retries. |
| **Mid-cycle changes** | Plan change, add-on, suspension or SIM swap during a billing period (proration). |
| **Real-time charging under load** | Quota reservation, concurrent sessions on one balance, and what happens when the balance runs out mid-session. |
| **Late and duplicate usage** | Roaming files arrive days later; mediation sees the same record twice. |
| **Number portability and SIM swap** | Regulated time windows, and security risk from fraudulent SIM swaps. |
| **Scale** | Millions of subscribers and billions of records; bill runs must finish inside a window. |
| **Regulation** | Emergency calls must always work, data retention, lawful intercept, consumer protection, and privacy rules. |
| **Legacy and vendor lock** | Many vendor products with proprietary interfaces, and test environments that are costly to replicate. |

## 4. Test scenarios worth having

**Catalog and ordering**
- A new plan or bundle is created once in the catalog and appears correctly in the ordering channels, billing and provisioning.
- Order decomposition: every product maps to the right technical tasks and dependencies.
- **Fallout and compensation:** fail each step in turn (billing, network, SIM) and verify the order is rolled back or flagged, not left half done. Retries must be idempotent.
- Plan change, add-on, suspension, reactivation, cancellation and SIM replacement at each subscriber state.

**Rating and charging**
- Table-driven rating tests per tariff element: tiers, free units, rollover, expiry, time-of-day, destination, roaming zone, minimum charge and rounding rules (per second, per minute, per KB or MB).
- Bundles combining: a plan allowance plus an add-on plus a one-off top-up, consumed in the documented order.
- **Prepaid:** quota reservation, balance running out mid-call or mid-session, top-up during a session, concurrent sessions on the same balance, and negative balance rules.
- Policy: throttling after the fair-use limit, spend caps and bill-shock alerts at the right thresholds.

**5G charging**
- 5G uses **converged charging**: one charging function (CHF) serves prepaid and postpaid over a REST-based interface, so test both through the same path: quota grant, update, release and failure of the function mid-session.
- Several rating groups in one session, each with its own quota; records from the session and the balance agree.
- **Network slicing:** usage is charged to the right slice and tariff, and service-level promises per slice are measured.

**Mediation and records**
- Duplicate CDRs are dropped, late CDRs go to the right period, malformed records are rejected and reprocessed, and record counts reconcile between the network, mediation and rating.
- Roaming files: arrive late, out of order and for a previous cycle.

**Billing**
- Bill run on a controlled population: charges, taxes, discounts, proration, credit notes, rounding and invoice totals.
- Run the bill twice and verify idempotency, then restart a run that failed halfway.
- Mid-cycle events produce the expected prorated amounts in every case.
- Compare invoice results with an independent reference calculation or a previous release (regression by diff).

**Customer-facing**
- App and portal show balances and usage that match the charging system within the agreed delay.
- Number porting end to end, including the rejection and the cancellation paths, within regulated timelines.
- eSIM download, activation and transfer, and SIM-swap authentication checks.

**Network-facing**
- Use **network simulators and traffic generators** to create calls, sessions and messages at scale, and **test SIMs** on a lab network for end-to-end checks.
- Protocol-level checks (SIP, Diameter, SMPP) with message-level assertions for the interfaces you own.
- Emergency-call routing is never blocked by a charging or policy failure.

**Non-functional**
- Volume: production-sized CDR volumes through mediation and rating, and a bill run inside its window.
- Real-time charging: transactions per second, latency percentiles, and behaviour during failover.
- Resilience: loss of a charging node or a slow downstream system does not stop calls, and records are not lost.

## 5. Test strategy

| Layer | Approach |
|---|---|
| **Rating and billing logic** | Table-driven tests with controlled usage records and a **controllable clock**. This is where precision matters most. |
| **Interface and contract** | TM Forum Open APIs and vendor interfaces under contract tests; schema and mandatory-field checks on files and records. |
| **Order flows** | End-to-end through a test environment that includes the vendor systems, plus fault injection at each hand-off. |
| **Data** | Synthetic subscribers in named states (prepaid, postpaid, suspended, roaming, ported-in, eSIM) and a CDR generator that produces edge cases. |
| **Reconciliation** | Automated comparison of counts and amounts between network, mediation, rating, billing and the general ledger. |
| **Volume and performance** | Dedicated production-like environment for bill runs and online charging. |
| **Regression by comparison** | Run the same inputs through the old and the new release and diff the results. |

## 6. Example: table-driven rating

```java
@ParameterizedTest(name = "{0}")
@CsvSource(delimiter = '|', textBlock = """
    # case                      | allowanceMb | usedBeforeMb | sessionMb | ratePerMb | expectedCharge
    inside allowance            | 1000        | 0            | 300       | 0.02      | 0.00
    crosses allowance           | 1000        | 900          | 300       | 0.02      | 4.00
    already exhausted           | 1000        | 1000         | 300       | 0.02      | 6.00
    exact boundary              | 1000        | 700          | 300       | 0.02      | 0.00
    """)
void dataUsageIsRatedAgainstRemainingAllowance(String name, long allowance, long used, long session,
                                               BigDecimal rate, BigDecimal expected) {
    Subscriber s = subscriberWithAllowance(allowance, used);
    BigDecimal charge = rating.rateData(s, Megabytes.of(session), rate);
    assertThat(charge).isEqualByComparingTo(expected);
    assertThat(s.usedMb()).isEqualTo(used + session);
}
```

## 7. Example: mediation de-duplication and late records

```java
@Test
void duplicateAndLateRecordsAreHandled() {
    CallRecord original = cdr("A->B", "2026-12-01T09:00:00Z", 30);  // current cycle: December
    mediation.ingest(original);
    mediation.ingest(original);                                   // exact duplicate from the network element
    mediation.ingest(cdr("A->C", "2026-11-12T10:00:00Z", 60));    // arrives late, belongs to an earlier cycle

    assertThat(rating.recordsFor("A->B")).hasSize(1);             // duplicate dropped
    assertThat(rating.periodOf("A->C")).isEqualTo("2026-11");     // rated into the right period
    assertThat(mediation.rejected()).isEmpty();
    assertThat(mediation.counts().in()).isEqualTo(mediation.counts().rated() + mediation.counts().dropped());   // nothing lost
}
```

The last assertion is the **reconciliation invariant**: every record in is either rated, dropped as a duplicate, or rejected. Nothing disappears silently.

## 8. Case study: post-paid mobile, from order to invoice

> A **composite reference architecture** built from common industry patterns, not any one company's system. Names and numbers are illustrative.

### 8.1 Context

A mobile operator sells post-paid plans. A new customer orders a plan, the order is decomposed into provisioning tasks on the network, and from then on usage records flow through mediation and rating into a monthly bill. Revenue assurance compares the network's view, the billing view and the ledger. Systems come from several vendors.

### 8.2 Architecture

```mermaid
flowchart TD
    Ch["Channels: web, shops, call center"] --> CRM["CRM and order capture"]
    CRM --> OM["Order management"]
    OM --> Prov["Provisioning and activation"]
    Prov --> HLR["Network: HLR, HSS, core"]
    HLR --> Med["Mediation"]
    Med --> Rate["Rating and charging"]
    Rate --> Bill["Billing"]
    Bill --> GL[("General ledger")]
    Bill --> Inv["Invoice and payment"]
    CRM --> Cat[("Product catalog")]
    Rate --> Cat
    HLR --> RA["Revenue assurance"]
    Bill --> RA
    GL --> RA
```

### 8.3 End-to-end flow

```mermaid
sequenceDiagram
    participant C as Customer
    participant O as Order management
    participant P as Provisioning
    participant N as Network
    participant M as Mediation
    participant R as Rating
    participant B as Billing
    C->>O: Order plan with SIM
    O->>P: Activate subscriber
    P->>N: Create profile and services
    N-->>P: Active
    N->>M: Usage records
    M->>M: Deduplicate and normalize
    M->>R: Clean records
    R->>B: Rated charges
    B-->>C: Monthly invoice
```

| Step | State change | What can go wrong |
|---|---|---|
| Order | Order `Open` | Catalog version mismatch; bundle rules misapplied |
| Activate | Subscriber `Active` | Order half done: billing active but network not, or the reverse |
| Mediation | Records normalized | Duplicate or late records; unknown record formats dropped |
| Rating | Charges calculated | Wrong rate, tier or bundle allowance; roaming rates stale |
| Bill run | Invoice produced | Proration at plan change is wrong; rounding differs by one cent per line |
| Revenue assurance | Cross-system check | Network records not billed (leakage) or billed twice |

### 8.4 Test map

| Layer | What it proves | How |
|---|---|---|
| Unit | Rating tiers, proration, bundles, rounding | Table-driven rating tests with fixed inputs |
| Contract | Vendor interfaces (order, usage file formats) | Schema and golden-file checks |
| Component | Mediation de-duplication and late records | Replayed record files with repeats and gaps |
| Integration | Order-to-activate across vendor systems | Lab network or simulator; assert both sides active |
| E2E | Usage-to-cash for sample subscribers | Generate usage, run the bill cycle, compare with an independent calculator |
| Batch | Bill run is correct and repeatable | Fixed bill date; run twice; compare totals |
| Production | No leakage | Revenue-assurance counts at each hop |

Not tested end to end: every tariff combination (covered by rating tables) and vendor network internals beyond the interfaces you own.

### 8.5 A traced end-to-end test

1. Order a plan (10 GB, 100 minutes) on 10 June with a bill cycle starting on 1 June.
2. Assert provisioning created the subscriber in the network and billing with the same plan id and dates.
3. Replay a record file with 1,000 records: 20 are exact duplicates, and 5 of the 980 unique records arrive 3 days late.
4. Assert mediation passes 980 records, including the 5 late ones, and none is billed twice.
5. Run the bill cycle. Compare each charge with an independent rating calculation, including prorated first-month fee and allowance overage.
6. Assert network records = rated records = billed records, apart from documented rejects.

### 8.6 Lessons

- An independent calculator ("oracle") is the main tool for testing rating and billing.
- Half-completed orders (active in one system, not the other) are the classic order bug; test failure at each provisioning step.
- Costly vendor stacks mean few lab environments, so protect them with strong lower-level tests.

### 8.7 Inside mediation and rating

> The service that carries the most risk in this design, opened up one level (C4 level 3). Names are illustrative.

#### Internals

```mermaid
flowchart TD
    Col["File collector"] --> Parse["Parser"]
    Parse --> Valid["Validator"]
    Valid --> Dedup["Deduplication store"]
    Dedup --> Enr["Enrichment: subscriber and plan lookup"]
    Enr --> Rate["Rating engine"]
    Cat[("Rate catalog by version")] --> Rate
    Rate --> RStore[("Rated records")]
    Valid --> Rej["Reject queue"]
    Enr --> Susp["Suspense queue for unknown subscriber"]
    RStore --> Bill["Billing"]
```

#### Lifecycle of a usage record

```mermaid
stateDiagram-v2
    [*] --> Received
    Received --> Rejected : bad format
    Received --> Duplicate : seen before
    Received --> Valid : parsed and checked
    Valid --> Suspended : subscriber unknown
    Suspended --> Valid : subscriber found
    Valid --> Rated : charge calculated
    Rated --> Billed : included in a bill run
    Rated --> Adjusted : late rate correction
    Rejected --> [*]
    Duplicate --> [*]
    Billed --> [*]
```

Records arriving after a bill run has closed need an explicit rule: bill in the next cycle or adjust.

#### Contracts and data ownership

| Item | Owner or interface | Test |
|---|---|---|
| Raw records | Network element vendors (file formats) | Golden files per vendor format; malformed samples |
| Deduplication key | Mediation (record id plus source plus time) | Replay the same file twice |
| Rate catalog | Product team, versioned by effective date | Table-driven rating tests for each version |
| Rated records | Mediation and rating, consumed by billing | Count and amount reconciliation with billing |

#### Failure path

```mermaid
sequenceDiagram
    participant N as Network
    participant M as Mediation
    participant R as Rating
    participant B as Billing
    N->>M: File F1 with 1000 records
    M->>R: 1000 unique records
    R->>B: Rated records
    N->>M: File F1 sent again after a retry
    M->>M: All 1000 found in dedup store
    M-->>N: Ignored as duplicate
    N->>M: 5 records dated before the bill close
    M->>R: Late records
    R->>B: Adjustment for the next cycle
```

#### Where the tests attach

- **Deduplication:** replay whole files and individual records; the counts at each hop stay equal.
- **Rating engine:** an independent calculator as the oracle for tiers, bundles, proration and rounding.
- **Suspense queue:** subscriber created after usage arrives; assert the records are rated once the subscriber exists.
- **Bill cut-off:** records at 23:59:59 and 00:00:00 on the last day of the cycle.

## 9. Interview Questions with Answers

### Q1. How would you test a telecom billing system?

**Answer:** I separate the logic from the pipeline. The rating and billing logic gets table-driven tests with controlled usage records and a controllable clock: tiers, free units, rollover, expiry, time-of-day, roaming and rounding. Proration for mid-cycle changes gets its own cases. The pipeline is tested with synthetic subscribers in named states and a CDR generator: duplicates, late records, malformed records, and reconciliation of counts and amounts from network to mediation to rating to invoice. Bill runs are tested for idempotency, restart after a mid-run failure, and finishing inside the window at production volume. Finally I regression-test by diffing the output of the new release against the old on the same inputs.

### Q2. What is revenue assurance, and how does testing relate to it?

**Answer:** Revenue assurance finds leakage: usage that is not billed, billed at the wrong rate, or billed twice. Testing and revenue assurance share the same tools: reconciliation between layers and independent recalculation. I would build automated reconciliation checks that run both in test and in production, comparing record counts and amounts between the network, mediation, rating and billing, with alerts on any gap above a threshold. Tests that fail when a record disappears silently are the pre-production version of the same control.

### Q3. How do you test a multi-system order-to-activate flow?

**Answer:** The risk is the hand-offs. I map the order decomposition and the dependency between steps (billing, network, SIM or eSIM, CRM). Then I fail each step in turn and check the outcome: compensation or rollback, a clear fallout queue for manual repair, no billing without service and no service without billing. Retries must be idempotent. I test the state of each system after every failure, since the defect is usually that systems disagree. End to end, I use test SIMs and a lab network where possible, and contract tests on the interfaces between vendor systems.

### Q4. How do you test real-time charging, such as a prepaid balance?

**Answer:** Cases around the balance: quota reservation per session, running out mid-call or mid-session, top-up during a session, concurrent sessions on one balance, and the rule for a negative balance. Then performance: transactions per second, latency percentiles and behaviour on node failure, since this path blocks the customer's service. Correctness under concurrency is checked with an invariant: initial balance minus charged amounts equals the final balance, whatever the interleaving. Emergency calls must never be blocked by a charging failure.

### Q5. How do you get realistic test data and environments in telecom?

**Answer:** Synthetic, not copied: named subscriber profiles in each state (prepaid, postpaid, suspended, roaming, ported-in, eSIM) and a CDR generator for edge cases, so tests are reproducible and free of personal data. For the network side I use simulators and traffic generators, test SIMs on a lab network, and virtualized interfaces for vendor systems that are expensive to replicate. A controllable clock lets me run several billing cycles in minutes. Environment cost and availability are part of the strategy, so I decide which tests need the full vendor stack and keep the rest on simulators.

### Practice prompts (answer aloud)

1. Customers were billed twice for roaming data. How do you investigate, and which reconciliation check would have flagged it?
2. Design the tests for a mid-cycle move from prepaid to postpaid.
