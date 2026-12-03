# SDET Domain: Insurance

*Last updated: 2026-12-03.*

> Rating and rate versions, the policy lifecycle, claims as of the date of loss, cancellation refunds and migration. Part of the [SDET Domain Playbook](SDET_Domain_Playbook.md), which has the method for approaching an unfamiliar domain and the cross-domain comparison. Related domains: [Banking](SDET_Domain_Banking.md), [Healthcare](SDET_Domain_Healthcare.md). General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [Vocabulary](#1-vocabulary)
2. [Lifecycles](#2-lifecycles)
3. [Top risks](#3-top-risks)
4. [Test scenarios worth having](#4-test-scenarios-worth-having)
5. [Test strategy](#5-test-strategy)
6. [Example: cancellation refund, pro-rata and short-rate](#6-example-cancellation-refund-pro-rata-and-short-rate)
7. [Example: claim payment as of the date of loss](#7-example-claim-payment-as-of-the-date-of-loss)
8. [Interview Questions with Model Answers](#8-interview-questions-with-model-answers)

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

## 8. Interview Questions with Model Answers

### Q1. How do you test insurance premium calculations?

**Model answer:** As a rating engine under a controlled date. I build decision tables over the rating factors and compare against an independent reference calculation, such as a spreadsheet the actuaries trust. Rate tables are versioned, so I test quotes before and after a rate change and at renewal, and for each jurisdiction. Rounding and the order of surcharges and discounts get explicit cases. Regulated rates make a wrong premium a compliance issue, so I also add a parallel-rating regression: the same quotes on the old and new version, diffed to the cent.

### Q2. How do you test an insurance claim flow?

**Model answer:** Coverage is judged as of the date of loss, so the first tests are about dates: in force, lapsed, endorsed after the loss, reinstated with a gap. Then payment calculation: deductible, limits and sub-limits in the order the policy specifies, multiple coverages, and partial payments, with reserves updating at each step. I add fraud screening paths, duplicate detection, subrogation postings and a reopened claim. Documents and letters are checked for data, version and deadlines, and payments are reconciled to the ledger.

### Q3. How do you test long-lived policies where the behaviour depends on dates?

**Model answer:** With **time travel**: a controllable system date, so I can test endorsements, renewals, lapses and claims across policy periods in minutes. I separate three dates in every test, the policy effective date, the transaction date and the date of loss, because most defects are from mixing them up. I cover term boundaries, leap years, time zones, backdated and future-dated changes, and rate versions in force on each date. Batch jobs such as bulk renewals run on a controlled population with restart tests.

### Q4. How would you test an insurance platform migration?

**Model answer:** In-force policies and open claims carry promises, so the test is that nothing changes. I reconcile counts and key attributes (coverage, premium, dates, limits, history). I run **parallel rating** on the same quotes and compare to the cent, and run the same transactions in both systems for a period and diff the results. I rehearse the cut-over with the real runbook including rollback, test documents and letters for each form version, and reconcile premium, claims and commission totals in the general ledger. Evidence is kept for audit.

### Q5. How do you test a package platform that is mostly configuration (such as a policy or claims suite)?

**Model answer:** The risk lives in the configuration, so I test products, rate tables, forms and rules as artifacts, per jurisdiction and per version, with table-driven tests on the rating and rules layers and API-level end-to-end flows on top. UI tests are few. Configuration changes go through the same CI pipeline as code, with regression suites chosen by the area changed. I keep a jurisdiction matrix so a change to one state is checked against the others it could affect, and I track upgrade risk, since vendor upgrades can change behaviour in configured areas.
