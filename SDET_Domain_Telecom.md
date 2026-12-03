# SDET Domain: Telecom

*Last updated: 2026-12-03.*

> Rating and billing, mediation and CDRs, order-to-activate, real-time charging and revenue assurance. Part of the [SDET Domain Playbook](SDET_Domain_Playbook.md), which has the method for approaching an unfamiliar domain and the cross-domain comparison. Related domains: [Banking](SDET_Domain_Banking.md). General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [Vocabulary](#1-vocabulary)
2. [Order-to-activate and usage-to-cash](#2-order-to-activate-and-usage-to-cash)
3. [Top risks](#3-top-risks)
4. [Test scenarios worth having](#4-test-scenarios-worth-having)
5. [Test strategy](#5-test-strategy)
6. [Example: table-driven rating](#6-example-table-driven-rating)
7. [Example: mediation de-duplication and late records](#7-example-mediation-de-duplication-and-late-records)
8. [Interview Questions with Model Answers](#8-interview-questions-with-model-answers)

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
    CallRecord original = cdr("A->B", "2026-11-30T23:59:50Z", 30);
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

## 8. Interview Questions with Model Answers

### Q1. How would you test a telecom billing system?

**Model answer:** I separate the logic from the pipeline. The rating and billing logic gets table-driven tests with controlled usage records and a controllable clock: tiers, free units, rollover, expiry, time-of-day, roaming and rounding. Proration for mid-cycle changes gets its own cases. The pipeline is tested with synthetic subscribers in named states and a CDR generator: duplicates, late records, malformed records, and reconciliation of counts and amounts from network to mediation to rating to invoice. Bill runs are tested for idempotency, restart after a mid-run failure, and finishing inside the window at production volume. Finally I regression-test by diffing the output of the new release against the old on the same inputs.

### Q2. What is revenue assurance, and how does testing relate to it?

**Model answer:** Revenue assurance finds leakage: usage that is not billed, billed at the wrong rate, or billed twice. Testing and revenue assurance share the same tools: reconciliation between layers and independent recalculation. I would build automated reconciliation checks that run both in test and in production, comparing record counts and amounts between the network, mediation, rating and billing, with alerts on any gap above a threshold. Tests that fail when a record disappears silently are the pre-production version of the same control.

### Q3. How do you test a multi-system order-to-activate flow?

**Model answer:** The risk is the hand-offs. I map the order decomposition and the dependency between steps (billing, network, SIM or eSIM, CRM). Then I fail each step in turn and check the outcome: compensation or rollback, a clear fallout queue for manual repair, no billing without service and no service without billing. Retries must be idempotent. I test the state of each system after every failure, since the defect is usually that systems disagree. End to end, I use test SIMs and a lab network where possible, and contract tests on the interfaces between vendor systems.

### Q4. How do you test real-time charging, such as a prepaid balance?

**Model answer:** Cases around the balance: quota reservation per session, running out mid-call or mid-session, top-up during a session, concurrent sessions on one balance, and the rule for a negative balance. Then performance: transactions per second, latency percentiles and behaviour on node failure, since this path blocks the customer's service. Correctness under concurrency is checked with an invariant: initial balance minus charged amounts equals the final balance, whatever the interleaving. Emergency calls must never be blocked by a charging failure.

### Q5. How do you get realistic test data and environments in telecom?

**Model answer:** Synthetic, not copied: named subscriber profiles in each state (prepaid, postpaid, suspended, roaming, ported-in, eSIM) and a CDR generator for edge cases, so tests are reproducible and free of personal data. For the network side I use simulators and traffic generators, test SIMs on a lab network, and virtualized interfaces for vendor systems that are expensive to replicate. A controllable clock lets me run several billing cycles in minutes. Environment cost and availability are part of the strategy, so I decide which tests need the full vendor stack and keep the rest on simulators.
