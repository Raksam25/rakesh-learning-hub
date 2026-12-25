# SDET Domain: Insurance

*Last updated: 2026-12-25.*

> Rating and rate versions, the policy lifecycle, claims as of the date of loss, cancellation refunds and migration. Part of the [SDET Domain Playbook](SDET_Domain_Playbook.md), which has the method for approaching an unfamiliar domain and the cross-domain comparison. Related domains: [Banking](SDET_Domain_Banking.md), [Healthcare](SDET_Domain_Healthcare.md). General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [Vocabulary](#1-vocabulary)
2. [Lifecycles](#2-lifecycles)
3. [Top risks](#3-top-risks)
4. [Test scenarios worth having](#4-test-scenarios-worth-having)
5. [Test strategy](#5-test-strategy)
6. [Example: cancellation refund, pro-rata and short-rate](#6-example-cancellation-refund-pro-rata-and-short-rate)
7. [Example: claim payment as of the date of loss](#7-example-claim-payment-as-of-the-date-of-loss)
8. [Case study: a motor policy from quote to claim payment](#8-case-study-a-motor-policy-from-quote-to-claim-payment)
9. [Interview Questions with Answers](#9-interview-questions-with-answers)

---

## 1. Vocabulary

| Term | Meaning |
|---|---|
| **Premium** | The price of the policy. **Earned** premium is the part of the period already passed; **unearned** is the rest. |
| **Deductible / excess** | The amount the insured bears before the insurer pays. |
| **Limit / sub-limit** | The maximum the insurer pays for a loss or a category of loss. |
| **Coverage / exclusion** | What is protected, and what is explicitly not. |
| **Endorsement / rider** | A mid-term change to a policy (add a driver, raise a limit, add a cover). |
| **Underwriting** | Deciding whether to accept a risk and on what terms, with rules, referrals and manual review. |
| **Rating** | Calculating the premium from risk factors using rate tables, which are **versioned** and regulated. |
| **Bind / issue** | Bind: coverage starts. Issue: the policy documents are produced. |
| **Pro-rata / short-rate** | Cancellation refund methods: time-proportional, or time-proportional minus a penalty. Rules vary by jurisdiction and policy. |
| **FNOL** | First notice of loss: the start of a claim. |
| **Reserve** | The amount the insurer sets aside for an open claim. |
| **Subrogation** | The insurer recovering a payout from a responsible third party. |
| **Reinsurance / bordereaux** | Risk transfer to another insurer, and the periodic reports sent to the reinsurer. |
| **ACORD** | Industry data and messaging standards for insurance. |
| **Policy admin / claims platform** | Core systems, often vendor packages (Guidewire and Duck Creek are common) with heavy configuration. |
| **STP** | Straight-through processing: a quote, policy change or claim handled with no manual step. |

## 2. Lifecycles

```
Policy:  Quote -> Underwrite (rules / referral) -> Bind -> Issue (documents) -> In force
         -> Endorsements (mid-term changes) -> Renewal (new term, new rates)
         -> Cancellation (insured or insurer) -> Reinstatement or Lapse

Claim:   FNOL -> Triage -> Coverage verification (as of date of loss) -> Investigation / fraud screening
         -> Reserve -> Adjudication -> Payment(s) -> Subrogation / recovery -> Close (may reopen)
```

Both lifecycles can last **years**, and the rules that apply depend on **dates**: the policy effective date, the transaction date and the date of loss.

## 3. Top risks

| Risk | Why it happens |
|---|---|
| **Wrong premium** | Wrong rate-table version, a missing rating factor, rounding, or a surcharge or discount applied in the wrong order. Regulated rates make this a compliance issue. |
| **Date logic** | Effective date vs transaction date, backdated endorsements, term boundaries, time zones, and leap years. |
| **Coverage decisions** | A loss paid that was not covered, or denied when it was. Coverage must be judged **as of the date of loss**. |
| **Mid-term changes** | Endorsements need recalculation of premium and coverage for part of the term, sometimes retroactively. |
| **Cancellation and refund** | Pro-rata vs short-rate, minimum earned premium, taxes and fees, and refund timing. |
| **Claim payment calculation** | Order of deductible, limits, sub-limits, co-insurance and multiple coverages on one loss. |
| **Jurisdiction rules** | Different states or countries have different rules, forms, taxes and timelines. A matrix, not a single case. |
| **Documents and letters** | Policy documents, notices and claim letters with wrong data or the wrong version. |
| **Rules engine drift** | Underwriting rules edited by business users without regression testing. |
| **Third-party data** | Credit, vehicle, property, telematics and fraud data providers with outages and format changes. |
| **Migration** | Moving in-force policies and open claims to a new platform without changing coverage or premium. |
| **Fraud and leakage** | Duplicate payments, inflated claims and unbilled exposures. |

## 4. Test scenarios worth having

**Rating**
- Decision tables over rating factors (age, location, coverage, limit, deductible, claims history), with expected premiums from an **independent reference** calculation.
- **Rate versioning:** a quote with an effective date before a rate change uses the old rates, after it uses the new rates, and a renewal uses the renewal-date rates.
- Jurisdiction matrix: the same risk in each state or country, with its own taxes, fees and rules.

**Underwriting**
- Rules: accept, refer and decline paths, boundary values, overrides and approval by role.
- Third-party data stubs: a provider timeout or a mismatch, with the documented fallback behaviour.

**Policy transactions**
- New business, endorsement, renewal, cancellation, reinstatement and re-write, each producing the right premium, documents and accounting entries.
- Mid-term change: premium changes in proportion to the remaining term; backdated and future-dated endorsements.
- Cancellation: pro-rata vs short-rate, minimum earned premium, effective date versus request date, refund amount and taxes (see section 6).
- Bulk renewal: a batch run on a controlled population, with rate change and notices, and a restart after failure.

**Claims**
- Coverage as of the date of loss: policy in force, lapsed, endorsed after the loss, reinstated with a gap.
- Payment calculation: deductible, limit and sub-limit order, multiple coverages, partial payments, and the reserve updating on each step (see section 7).
- Fraud screening paths, duplicate detection, subrogation and recovery postings, and a reopened claim.

**Life and health cover** (where the product differs from property and motor)
- Life: waiting and contestability periods, beneficiary changes and shares that total 100 percent, premium grace period and lapse, surrender value, and a claim with missing or disputed documents.
- Health: pre-authorization, pre-existing condition rules, co-pay, co-insurance, deductible and out-of-pocket accumulators across many claims, and coordination between two insurers.
- Accumulators under concurrency and reversal: a reprocessed or voided claim restores the right totals.

**Documents and communication**
- Generated policy documents and letters contain the right data, the right form version for the jurisdiction and date, and render correctly (text and layout).
- Notices happen within regulated deadlines.

**Accounting and reporting**
- Written, earned and unearned premium, commissions and taxes reconcile between the policy system and the general ledger.
- Bordereaux and regulatory reports reconcile to the policy and claim data.

**Migration and regression**
- **Parallel rating:** feed the same quotes into the old and new platforms and diff premiums, to the cent.
- Compare in-force policies and open claims before and after migration: coverage, premium, dates, limits and history.

**Non-functional**
- Peak quoting load, such as end-of-month or a marketing campaign, and aggregator traffic.
- Batch windows for renewals and billing.
- Privacy and access controls on claimant and medical data.

## 5. Test strategy

| Layer | Approach |
|---|---|
| **Rating and rules** | Table-driven tests on the rating and rules engines, with versioned tables and a controllable clock. The cheapest place to find the costliest defects. |
| **Configuration testing** | Package platforms are configured more than coded, so test the configuration: products, forms, rules and rate tables, per jurisdiction and per version. |
| **Transaction flows** | End-to-end through policy admin, billing, documents and the ledger, driven by APIs where possible. |
| **Time travel** | Move the system date to test endorsements, renewals, lapses and claims across policy periods without waiting. |
| **Contract and stubs** | Third-party data providers, payment and document services behind contracts and stubs. |
| **Comparison** | Parallel runs and golden files to protect against change in rates and rules. |
| **Reconciliation** | Premium, claims and commission totals between systems. |

## 6. Example: cancellation refund, pro-rata and short-rate

```java
@ParameterizedTest(name = "{0}")
@CsvSource(delimiter = '|', textBlock = """
    # case                          | premium | termDays | daysInForce | method     | expectedRefund
    insurer cancels after 73 days   | 1200.00 | 365      | 73          | PRO_RATA   | 960.00
    insured cancels after 73 days   | 1200.00 | 365      | 73          | SHORT_RATE | 864.00
    insurer cancels after 146 days  | 1200.00 | 365      | 146         | PRO_RATA   | 720.00
    insured cancels after 146 days  | 1200.00 | 365      | 146         | SHORT_RATE | 648.00
    cancelled on day one (flat)     | 1200.00 | 365      | 0           | PRO_RATA   | 1200.00
    """)
void cancellationRefundFollowsMethod(String name, BigDecimal premium, int termDays, int daysInForce,
                                     String method, BigDecimal expected) {
    BigDecimal refund = refunds.calculate(premium, termDays, daysInForce, RefundMethod.valueOf(method));
    assertThat(refund.setScale(2, RoundingMode.HALF_UP)).isEqualByComparingTo(expected);
}
```

The short-rate figures assume a 10 percent penalty on the unearned premium. The real penalty or table is set by the policy and the jurisdiction, so take the expected values from the product rules.

## 7. Example: claim payment as of the date of loss

```java
@ParameterizedTest(name = "{0}")
@CsvSource(delimiter = '|', textBlock = """
    # case                           | lossAmount | deductible | limit   | policyStatusOnLoss | expectedPayment
    normal claim                     | 3000.00    | 500.00     | 8000.00 | IN_FORCE           | 2500.00
    loss below deductible            | 400.00     | 500.00     | 8000.00 | IN_FORCE           | 0.00
    capped by limit                  | 10000.00   | 500.00     | 8000.00 | IN_FORCE           | 8000.00
    policy lapsed on date of loss    | 3000.00    | 500.00     | 8000.00 | LAPSED             | 0.00
    reinstated, loss in the gap      | 3000.00    | 500.00     | 8000.00 | LAPSED_IN_GAP      | 0.00
    """)
void paymentFollowsCoverageOnDateOfLoss(String name, BigDecimal loss, BigDecimal deductible, BigDecimal limit,
                                        String status, BigDecimal expected) {
    Claim claim = claims.fnol(policyWithStatusOnLoss(status, deductible, limit), loss);
    assertThat(adjudicator.payable(claim)).isEqualByComparingTo(expected);
}
```

Whether the limit applies before or after the deductible is **policy specific**. Get it written down, and test each variant the product supports.

## 8. Case study: a motor policy from quote to claim payment

> A **composite reference architecture** built from common industry patterns, not any one insurer's system. Names and numbers are illustrative.

### 8.1 Context

An insurer sells motor policies through its website and brokers. The quote is priced by a rating engine using versioned rate tables; the policy is bound and documents are produced. Mid-term changes (a new car, an address) create endorsements with additional or return premium. When a loss happens, the claim is assessed **as of the date of loss**, using the policy version and rates in force on that date.

### 8.2 Architecture

```mermaid
flowchart TD
    Web["Customer site"] --> Q["Quote service"]
    Brk["Broker portal"] --> Q
    Q --> Rate["Rating engine"]
    Rate --> RT[("Rate tables by version")]
    Q --> Data["External data: vehicle, credit, claims history"]
    Q --> Pol["Policy admin system"]
    Pol --> PDB[("Policy versions by effective date")]
    Pol --> Doc["Document generation"]
    Pol --> Bill["Billing and payments"]
    Pol --> Clm["Claims system"]
    Clm --> PDB
    Clm --> Pay["Claim payments"]
    Bill --> GL[("General ledger")]
    Pay --> GL
    Pol --> Rein["Reinsurance and reporting"]
```

### 8.3 End-to-end flow

```mermaid
sequenceDiagram
    participant C as Customer
    participant Q as Quote service
    participant R as Rating engine
    participant P as Policy admin
    participant B as Billing
    participant L as Claims
    C->>Q: Request quote
    Q->>R: Rate with current table version
    R-->>Q: Premium
    C->>P: Bind policy from 1 March
    P->>B: Create invoice
    C->>P: Mid-term change on 1 July
    P->>B: Additional premium
    C->>L: Report loss dated 20 June
    L->>P: Get policy version as of 20 June
    P-->>L: Version in force
    L->>L: Assess cover and excess
    L-->>C: Claim payment
```

| Step | State change | What can go wrong |
|---|---|---|
| Quote | Quote `Priced` | Wrong rate table version; a discount applied twice |
| Bind | Policy `In force` | Effective date or time zone wrong; documents show the wrong terms |
| Endorse | New policy version | Premium difference uses the wrong day count; version overlaps or leaves a gap |
| Claim | Claim `Open` | System uses today's policy instead of the version at the date of loss |
| Cancel | Policy `Cancelled` | Refund uses pro-rata where short-rate applies |
| Migrate | Legacy to new system | Old policies lose history or effective dates |

### 8.4 Test map

| Layer | What it proves | How |
|---|---|---|
| Unit | Premium calculation, pro-rata, short-rate, taxes | Decision tables per rate version |
| Contract | Data providers and document service | Stubs with recorded responses |
| Component | Policy versioning and date logic | Tests with effective dates before, on and after a change |
| Integration | Quote to bind to billing to ledger | Containers; seeded rate tables |
| E2E | A few journeys: new business, endorsement, claim, cancellation | Configured package platform; keep long-lived data under control |
| Batch | Renewals and document runs | Renew a representative sample; compare with expected premiums |
| Production | Ledger agrees | Premium and claims vs ledger reconciliation |

Not tested end to end: every rating combination (covered at the engine) and unchanged vendor platform behaviour; test your configuration.

### 8.5 A traced end-to-end test

1. Load rate table v1 (effective 1 Jan) and v2 (effective 1 June).
2. Quote and bind a policy from 1 March. Assert the premium uses v1.
3. Endorse on 1 July (new vehicle). Assert two policy versions exist with no gap and no overlap, and the additional premium is pro-rata from 1 July. This product re-rates a mid-term change with the table in force on the endorsement date (v2); many products keep the term's original table (v1), so write the rule down and test the one yours uses.
4. Open a claim with a loss date of 20 June. Assert the claim uses the **first** policy version and its excess.
5. Cancel on 1 September; assert the refund method matches the cancellation reason, and the ledger totals match billing.

### 8.6 Lessons

- Three dates matter and are often confused: effective date, transaction date and date of loss. Name them in every test.
- Test around boundaries: the day before, the day of and the day after a change.
- Migration tests compare old and new systems' outputs for the same policies.

### 8.7 Inside the policy administration service

> The service that carries the most risk in this design, opened up one level (C4 level 3). Names are illustrative.

#### Internals

```mermaid
flowchart TD
    API["Policy API"] --> Bind["Bind and issue"]
    API --> End["Endorsement handler"]
    API --> Can["Cancellation handler"]
    Bind --> VM["Version manager"]
    End --> VM
    Can --> VM
    VM --> PDB[("Policy versions by effective date")]
    End --> RateC["Rating client"]
    Bind --> RateC
    RateC --> Rate["Rating engine"]
    VM --> Bill["Billing client"]
    VM --> Doc["Document trigger"]
    VM --> Out["Outbox"]
    Out --> Bus{{"Event bus"}}
    Claims["Claims system"] --> Q["As-of query: version at a date"]
    Q --> PDB
```

#### Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Quoted
    Quoted --> Bound : customer accepts
    Bound --> InForce : effective date reached
    InForce --> InForce : endorsement creates a new version
    InForce --> Cancelled : cancellation processed
    InForce --> Lapsed : premium unpaid
    InForce --> Renewed : renewal accepted
    InForce --> Expired : term ended without renewal
    Lapsed --> InForce : reinstated
    Cancelled --> [*]
    Expired --> [*]
    Renewed --> [*]
```

Every change creates a new version with an effective date and a transaction date. Versions never overlap and never leave a gap.

#### Contracts and data ownership

| Item | Owner or interface | Test |
|---|---|---|
| Policy versions | Policy admin (append-only) | No gaps or overlaps for any sequence of changes |
| Rate tables | Rating engine, versioned | Premium for each version with fixed inputs |
| As-of query | Policy admin API for claims | Query at the day before, the day of and the day after a change |
| Premium and refund amounts | Billing | Same amount in policy, billing and ledger |

#### Failure path

```mermaid
sequenceDiagram
    participant U as Underwriter
    participant P as Policy admin
    participant C as Claims
    U->>P: Backdated endorsement effective 1 June
    P->>P: Insert new version and close the previous one
    P->>C: PolicyVersionChanged event
    C->>C: Re-assess open claims with a loss date after 1 June
    C-->>U: Review task for changed excess
```

#### Where the tests attach

- **Version manager:** property test over random sequences of bind, endorse, cancel and reinstate; the version chain stays valid.
- **As-of query:** dates around every version boundary, in more than one time zone.
- **Backdated change:** assert existing claims are flagged, not silently recalculated.
- **Cancellation:** pro-rata and short-rate refunds match an independent calculator.

## 9. Interview Questions with Answers

### Q1. How do you test insurance premium calculations?

**Answer:** As a rating engine under a controlled date. I build decision tables over the rating factors and compare against an independent reference calculation, such as a spreadsheet the actuaries trust. Rate tables are versioned, so I test quotes before and after a rate change and at renewal, and for each jurisdiction. Rounding and the order of surcharges and discounts get explicit cases. Regulated rates make a wrong premium a compliance issue, so I also add a parallel-rating regression: the same quotes on the old and new version, diffed to the cent.

### Q2. How do you test an insurance claim flow?

**Answer:** Coverage is judged as of the date of loss, so the first tests are about dates: in force, lapsed, endorsed after the loss, reinstated with a gap. Then payment calculation: deductible, limits and sub-limits in the order the policy specifies, multiple coverages, and partial payments, with reserves updating at each step. I add fraud screening paths, duplicate detection, subrogation postings and a reopened claim. Documents and letters are checked for data, version and deadlines, and payments are reconciled to the ledger.

### Q3. How do you test long-lived policies where the behaviour depends on dates?

**Answer:** With **time travel**: a controllable system date, so I can test endorsements, renewals, lapses and claims across policy periods in minutes. I separate three dates in every test, the policy effective date, the transaction date and the date of loss, because most defects are from mixing them up. I cover term boundaries, leap years, time zones, backdated and future-dated changes, and rate versions in force on each date. Batch jobs such as bulk renewals run on a controlled population with restart tests.

### Q4. How would you test an insurance platform migration?

**Answer:** In-force policies and open claims carry promises, so the test is that nothing changes. I reconcile counts and key attributes (coverage, premium, dates, limits, history). I run **parallel rating** on the same quotes and compare to the cent, and run the same transactions in both systems for a period and diff the results. I rehearse the cut-over with the real runbook including rollback, test documents and letters for each form version, and reconcile premium, claims and commission totals in the general ledger. Evidence is kept for audit.

### Q5. How do you test a package platform that is mostly configuration (such as a policy or claims suite)?

**Answer:** The risk lives in the configuration, so I test products, rate tables, forms and rules as artifacts, per jurisdiction and per version, with table-driven tests on the rating and rules layers and API-level end-to-end flows on top. UI tests are few. Configuration changes go through the same CI pipeline as code, with regression suites chosen by the area changed. I keep a jurisdiction matrix so a change to one state is checked against the others it could affect, and I track upgrade risk, since vendor upgrades can change behaviour in configured areas.

### Practice prompts (answer aloud)

1. A rate change went live a day early. Which tests should have caught it, and how do you find affected policies?
2. Design the tests for reinstating a lapsed policy with a claim in the gap.
