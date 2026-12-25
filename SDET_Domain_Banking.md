# SDET Domain: Banking

*Last updated: 2026-12-25.*

> Ledgers and time: conservation invariants, interest and day-count, batch and end-of-day, ISO 20022, KYC/AML and migration. Part of the [SDET Domain Playbook](SDET_Domain_Playbook.md), which has the method for approaching an unfamiliar domain and the cross-domain comparison. Related domains: [Fintech and Payments](SDET_Domain_Fintech.md), [Insurance](SDET_Domain_Insurance.md). General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [Vocabulary](#1-vocabulary)
2. [Characteristics that change how you test](#2-characteristics-that-change-how-you-test)
3. [Top risks](#3-top-risks)
4. [Test scenarios worth having](#4-test-scenarios-worth-having)
5. [Test data and environments](#5-test-data-and-environments)
6. [Example: the conservation invariant](#6-example-the-conservation-invariant)
7. [Example: time-dependent interest with a controllable clock](#7-example-time-dependent-interest-with-a-controllable-clock)
8. [Case study: an instant payment, the core ledger and end-of-day batch](#8-case-study-an-instant-payment-the-core-ledger-and-end-of-day-batch)
9. [Interview Questions with Answers](#9-interview-questions-with-answers)

---

## 1. Vocabulary

| Term | Meaning |
|---|---|
| **Core banking** | The system of record for accounts, balances, transactions and products (often decades old, sometimes mainframe). |
| **Account types** | Current/checking, savings, loan, credit line, fixed deposit. Each has its own rules. |
| **Posting** | Writing a transaction to the ledger. Pending vs posted (booked) matters for available balance. |
| **Value date vs booking date** | When funds count for interest and availability vs when the entry was recorded. |
| **EOD / batch** | End-of-day processing: interest accrual, fees, statements, limit resets, file exports. |
| **Payment rails** | ACH, SEPA, Faster Payments, RTGS, SWIFT, card networks. Each has its own cut-offs and formats. |
| **ISO 20022** | The XML message standard for payments (`pain.001` initiation, `pacs.008` interbank credit transfer, `camt.053` statement). |
| **SWIFT MT103** | The legacy customer credit transfer message. Cross-border payments on Swift moved to ISO 20022 (`pacs.008`) when coexistence ended in November 2025; MT103 remains in older systems and history. |
| **Verification of Payee** | Checking that the payee's name matches the account before a transfer is sent; required for euro-area payment providers since 9 October 2025 under the EU Instant Payments Regulation. |
| **DORA** | The EU Digital Operational Resilience Act, applying to financial firms since 17 January 2025. |
| **KYC / AML** | Know Your Customer and Anti-Money Laundering: identity verification, transaction monitoring, sanctions screening. |
| **Maker-checker** | Dual control: one user prepares, another approves. |
| **Day-count convention** | How interest accrues: Actual/360, Actual/365, 30/360. |
| **Open banking** | Regulated APIs (PSD2 in Europe) that let licensed third parties access accounts with consent. |

## 2. Characteristics that change how you test

1. **Correctness over speed.** A wrong balance is an incident and often a regulatory event.
2. **Time is an input.** Interest, fees, limits and cut-offs depend on the date. Tests need a **controllable clock** and **business calendars** (weekends and bank holidays by country).
3. **Batch processing.** Many results are produced overnight. Test the batch, its restartability, ordering and what happens when it fails halfway.
4. **Legacy and integration.** Mainframes, file transfers, message queues and fixed-width files. Contract and file-format tests matter more than UI tests.
5. **Audit and traceability.** Every change needs evidence: who, what, when and why. Test results and requirement traceability are part of the deliverable.
6. **Regulation.** KYC/AML, sanctions, data protection, SOX-style controls, operational resilience.
7. **Data sensitivity.** Real customer data must not reach test environments without masking.

## 3. Top risks

| Risk | Example |
|---|---|
| **Incorrect balance or posting** | A transfer debits the payer but the credit fails; the ledger no longer balances. |
| **Interest and fee errors** | Wrong day-count, leap year, rate change mid-period, rounding accumulating over millions of accounts. |
| **Cut-off and calendar errors** | A payment submitted at 17:01 or on a holiday gets the wrong value date. |
| **Batch failures** | A job aborts at record 600,000 of a million; rerunning double-posts. |
| **Concurrency** | Two debits at once overdraw an account, or lost updates on a balance. |
| **Limits and overdraft rules** | Daily limits, per-transaction limits, overdraft fees and the order in which debits are applied. |
| **AML/sanctions screening** | Missed hits (false negatives) are a legal problem; excessive false positives block customers. |
| **Migration** | Moving accounts to a new core system loses or changes data. |
| **Message format defects** | ISO 20022 field truncation, character-set problems, mandatory-field rules that vary by scheme. |

## 4. Test scenarios worth having

**Transactions**
- Transfer between accounts: success, insufficient funds, closed or blocked account, wrong currency, over limit, duplicate submission.
- Atomicity: a failure after the debit leaves either both legs applied or neither (no money created or lost).
- **Conservation check:** after any test run, the sum of all balances plus the sum of fees and suspense accounts is unchanged. This one invariant catches many defects.
- Concurrency: parallel debits on one account never overdraw beyond policy; the balance after N parallel operations equals the expected value.

**Time-dependent**
- Interest accrual across a leap year, month end and a rate change mid-period; each day-count convention.
- Payment submitted before and after the cut-off; on a weekend and on a bank holiday in each relevant country.
- Standing orders and scheduled payments crossing a non-business day.
- Use a **time-travel** facility (controllable system date) rather than waiting.

**Batch**
- Normal run, an empty input, a malformed record, a failure in the middle, a restart (must be idempotent), and ordering dependencies between jobs.
- Volume: the batch finishes inside its window with production-sized data.

**Messages and files**
- ISO 20022 / MT messages validate against the schema **and** the scheme's business rules; field lengths, character sets and mandatory fields.
- Inbound statement files (`camt.053`) are parsed and posted correctly; unknown or duplicated entries are flagged.

**Compliance**
- KYC: document and identity check outcomes route to the right workflow; incomplete KYC blocks the risky action.
- Sanctions screening: known list hits, near matches (spelling variants, transliteration) and clean names.
- Maker-checker: the same user cannot both create and approve; approval is logged.
- Audit trail: every sensitive change records the user, the old and new values and the time.

**Payee check and resilience** (EU rules; confirm what applies to your bank)
- **Verification of Payee:** match, close match, no match and check unavailable each show the right message; the payer's choice to continue is recorded; company names, joint accounts, accents and abbreviations.
- **Operational resilience (DORA):** rehearse restore and failover against the recovery targets, lose a critical third-party provider, check that incidents are detected, classified and reported on time, and keep the evidence.
- **Accessibility:** consumer banking services fall under the European Accessibility Act (applies since 28 June 2025; check transition periods). See [accessibility testing](SDET_NonFunctional_Testing.md#3-accessibility-testing).

**Migration**
- Reconcile record counts, balances and key attributes between old and new systems for the migrated population.
- **Parallel run:** feed the same transactions to both systems and compare results daily.

## 5. Test data and environments

- **Mask or synthesize** customer data; keep referential integrity and realistic distributions (balances, ages, products).
- Keep **named scenario accounts** (overdrawn, dormant, joint, multi-currency, blocked) so tests are reproducible.
- Environments are often **shared and scarce**; booking, reset and data refresh are part of the test strategy.
- **Service virtualization** for payment rails, credit bureaus and sanctions providers.
- A **controllable clock** per test environment or per test, and loadable business calendars.

## 6. Example: the conservation invariant

```java
@Test
void transferConservesMoney() {
    BigDecimal before = ledger.totalOfAllAccounts();          // customer + fee + suspense accounts
    BigDecimal fromBefore = balance(from);
    BigDecimal toBefore = balance(to);

    transfer(from, to, new BigDecimal("250.00"));

    assertThat(balance(from)).isEqualByComparingTo(fromBefore.subtract(new BigDecimal("250.00")));
    assertThat(balance(to)).isEqualByComparingTo(toBefore.add(new BigDecimal("250.00")));
    assertThat(ledger.totalOfAllAccounts()).isEqualByComparingTo(before);   // nothing created or lost
}
```

## 7. Example: time-dependent interest with a controllable clock

```java
@ParameterizedTest
@CsvSource({
    // convention, start,        end,          principal, rate,  expectedInterest
    "ACT_360,      2024-02-01,  2024-03-01,   10000.00,  0.05,  40.28",   // leap-year February, 29 days
    "ACT_365,      2024-02-01,  2024-03-01,   10000.00,  0.05,  39.73",
    "THIRTY_360,   2024-02-01,  2024-03-01,   10000.00,  0.05,  41.67"    // 30 days by convention
})
void interestFollowsDayCountConvention(String convention, LocalDate start, LocalDate end,
                                       BigDecimal principal, BigDecimal rate, BigDecimal expected) {
    BigDecimal interest = interestCalculator.accrue(DayCount.valueOf(convention), start, end, principal, rate);
    assertThat(interest.setScale(2, RoundingMode.HALF_EVEN)).isEqualByComparingTo(expected);
}
```

Verify the expected values against the product's documented formula; the point is that each convention gets its own test cases, including leap years.

## 8. Case study: an instant payment, the core ledger and end-of-day batch

> A **composite reference architecture** built from common industry patterns, not any one company's system. Names and numbers are illustrative.

### 8.1 Context

A retail bank lets customers send instant payments from a mobile app. The payment passes fraud and sanctions checks, is posted on the core banking ledger, and is sent to the clearing system. Overnight, an end-of-day (EOD) batch accrues interest, charges fees, rolls the business date and produces statements and a regulatory file. The core is an older system with a message interface; the channels are modern.

### 8.2 Architecture

```mermaid
flowchart TD
    Mob["Mobile app"] --> GW["API gateway"]
    GW --> PS["Payment service"]
    PS --> Fraud["Fraud and sanctions screening"]
    PS --> Core["Core banking system"]
    Core --> GL[("Ledger and accounts")]
    PS --> Rail["Payment rail adapter"]
    Rail --> Clr["Clearing system"]
    Clr -. "status and returns" .-> Rail
    Core --> EOD["EOD batch scheduler"]
    EOD --> Stmt["Statements"]
    EOD --> Reg["Regulatory reporting"]
    Core --> Recon["Reconciliation with clearing and nostro"]
    Clr --> Recon
```

### 8.3 End-to-end flow

```mermaid
sequenceDiagram
    participant M as Mobile app
    participant P as Payment service
    participant F as Screening
    participant C as Core ledger
    participant R as Clearing rail
    participant E as EOD batch
    M->>P: Send 250.00 to account B
    P->>F: Screen payer and payee
    F-->>P: Clear
    P->>C: Reserve and debit payer
    C-->>P: Posted
    P->>R: Send pacs.008 message
    R-->>P: Accepted
    P-->>M: Success
    E->>C: Accrue interest and roll business date
    E->>R: Reconcile settled totals
```

| Step | State change | What can go wrong |
|---|---|---|
| Screen | Payment held or cleared | Sanctions list stale; false positives block good payments |
| Debit | Balance reduced | Double debit on retry; overdraft rule or limit ignored |
| Send to rail | `Sent` to `Accepted` or `Rejected` | Debit posted but rail rejects; money must be reversed exactly once |
| EOD | Business date rolls | Transaction posted at 23:59:59 lands on the wrong date; a rerun posts interest twice |
| Reconcile | Ledger vs clearing vs nostro | Breaks from timing, returns or fees; unexplained differences |

### 8.4 Test map

| Layer | What it proves | How |
|---|---|---|
| Unit | Interest, day-count, rounding, fee rules | Table-driven with fixed dates, including leap years |
| Contract | ISO 20022 message mapping | Schema validation and golden files for each message type |
| Component | Payment service handles rail failures | Rail simulator: reject, timeout, late return |
| Integration | Payment service plus core | Core test region with seeded accounts |
| E2E | Customer journeys across channel, core and rail | Scarce shared environment; keep it to a small, stable suite |
| Batch | EOD is correct and rerunnable | Controllable clock; run the batch twice and compare |
| Production | Books balance | Daily reconciliation and the conservation check below |

Not tested end to end: rail and clearing behaviour that only the scheme's own certification can show, and every product and date combination (covered at the rule level).

### 8.5 A traced end-to-end test

1. Seed accounts A (1000.00) and B (0.00). Record the total of all balances plus the suspense account.
2. Send 250.00 from A to B; make the rail reject it after the debit.
3. Assert A is back to 1000.00 exactly once, a reversal entry exists, and the customer sees a failed payment.
4. Send 250.00 again successfully. Set the clock to 23:59:59 and run EOD twice.
5. Assert interest is posted once, the business date moved once, and the **sum of all balances is unchanged** apart from interest and fees.

### 8.6 Lessons

- The conservation invariant ("money is neither created nor destroyed") catches most ledger bugs.
- Make the clock and the business date controllable, or batch tests cannot be written.
- Scarce core environments push you to test rules at the unit level and keep end-to-end tests few.

### 8.7 Inside the payment service

> The service that carries the most risk in this design, opened up one level (C4 level 3). Names are illustrative.

#### Internals

```mermaid
flowchart TD
    API["Payment API"] --> Val["Validation and limits"]
    Val --> Idem["Idempotency guard"]
    Idem --> Orch["Payment orchestrator"]
    Orch --> Scr["Screening client"]
    Orch --> CoreA["Core adapter"]
    Orch --> RailA["Rail adapter"]
    Orch --> Rev["Reversal handler"]
    CoreA --> Core["Core banking system"]
    RailA --> Rail["Clearing system"]
    Orch --> SM["Payment state machine"]
    SM --> DB[("Payment DB")]
    SM --> Out["Outbox"]
    Out --> Bus{{"Event stream"}}
```

#### Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Received
    Received --> Screened : screening clear
    Received --> Blocked : screening hit
    Screened --> Debited : core posted debit
    Debited --> Sent : rail accepted message
    Sent --> Settled : clearing confirmed
    Sent --> Rejected : rail rejected
    Rejected --> Reversed : debit reversed
    Settled --> Returned : return received
    Returned --> Reversed : debit reversed
    Reversed --> [*]
    Settled --> [*]
    Blocked --> [*]
```

`Rejected` must always lead to exactly one `Reversed`. Two reversals refund the customer twice.

#### Contracts and data ownership

| Item | Owner or interface | Test |
|---|---|---|
| Balances and ledger entries | Core banking system | Conservation check: totals before and after |
| Payment status and history | Payment service | State machine and idempotency tests |
| ISO 20022 messages | Rail adapter maps to and from them | Golden files per message type; schema validation |
| Sanctions lists | Screening provider | Stale list and timeout behavior |

#### Failure path

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant C as Core
    participant R as Rail
    participant V as Reversal handler
    O->>C: Debit payer 250.00
    C-->>O: Posted
    O->>R: Send payment message
    R-->>O: Rejected
    O->>V: Reverse debit with key K1
    V->>C: Credit payer 250.00
    V->>C: Same reversal retried after a timeout
    C-->>V: Already applied for K1
```

#### Where the tests attach

- **Core adapter:** fake core that times out after posting; the retry must not double-debit.
- **Reversal handler:** idempotent by payment id; assert one credit even when invoked twice.
- **Rail adapter:** reject, timeout and late-return scenarios from a rail simulator.
- **Orchestrator:** crash after each step; on restart the payment resumes or reverses, never hangs in `Debited`.

## 9. Interview Questions with Answers

### Q1. What does test strategy look like for a core banking migration?

**Answer:** The risk is silent data change, so the strategy is comparison. First, reconcile counts, balances and key attributes between old and new for the migrated population. Second, run both systems in parallel on the same inputs and diff the outputs daily, including interest and fees. Third, rehearse the cut-over end to end with the actual runbook, including rollback. Fourth, rely on a controllable clock to test month end, year end and leap days without waiting. Evidence for each step is kept for audit.

### Q2. How do you test batch and end-of-day processing?

**Answer:** I treat the batch as a product. Cases: normal run, empty input, malformed record, failure halfway and **restart without double posting** (idempotent by design), dependencies between jobs, and volume inside the processing window. I check results with invariants, for example that total debits equal total credits and that a rerun produces no new postings. The clock is controllable so I can run several business days in minutes, including weekends and holidays.

### Q3. How do you test interest and fee calculations?

**Answer:** I start from the documented formula and write table-driven tests per day-count convention (Actual/360, Actual/365, 30/360), covering leap years, month ends and rate changes mid-period. I compare against an independent reference calculation, such as a separate implementation or a spreadsheet the business trusts. Rounding gets its own tests since a one-cent difference per account becomes a real amount over millions of accounts.

### Q4. What compliance concerns affect how you test?

**Answer:** Three groups. Data: customer and card data must not reach test environments unmasked, and PAN or CVV must never appear in logs or fixtures. Control: maker-checker, access control and audit trails are testable features, and I test that they work. Evidence: regulated domains need traceable results, so requirement to test to result is kept in a form an auditor can read. Screening (KYC/AML, sanctions) needs tests for hits, near matches and clean names, since a missed hit is a legal problem.

### Practice prompts (answer aloud)

1. Design the invariants you would check after a nightly batch on a ledger.
2. How would you load-test salary day for a retail bank, and what would you measure?
