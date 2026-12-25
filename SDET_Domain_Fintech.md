# SDET Domain: Fintech and Payments

*Last updated: 2026-12-25.*

> Payments: authorization and capture, idempotency, webhooks, money correctness, PCI and reconciliation. Part of the [SDET Domain Playbook](SDET_Domain_Playbook.md), which has the method for approaching an unfamiliar domain and the cross-domain comparison. Related domains: [Travel and Booking](SDET_Domain_Travel.md), [Banking](SDET_Domain_Banking.md). General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [Vocabulary](#1-vocabulary)
2. [Payment lifecycle](#2-payment-lifecycle)
3. [Top risks](#3-top-risks)
4. [Test scenarios worth having](#4-test-scenarios-worth-having)
5. [Test data and environments](#5-test-data-and-environments)
6. [Example: money correctness](#6-example-money-correctness)
7. [Example: idempotency and webhook tests](#7-example-idempotency-and-webhook-tests)
8. [Case study: card payments through a PSP, with webhooks and a ledger](#8-case-study-card-payments-through-a-psp-with-webhooks-and-a-ledger)
9. [Interview Questions with Answers](#9-interview-questions-with-answers)

---

## 1. Vocabulary

| Term | Meaning |
|---|---|
| **Authorization (auth)** | Reserve funds on a card. No money moves yet. Holds expire (days, varies by card and scheme). |
| **Capture** | Collect the authorized funds. Can be full or partial; may be delayed. |
| **Void** | Cancel an authorization before capture. |
| **Refund** | Return money after capture; can be partial and multiple. |
| **Chargeback** | The cardholder disputes through their bank; funds are pulled back and a representment process follows. |
| **Acquirer / issuer / scheme** | Acquirer: merchant's bank. Issuer: cardholder's bank. Scheme: Visa, Mastercard and so on. |
| **PSP / gateway** | The payment service provider or gateway the merchant integrates with. |
| **3-D Secure (3DS2)** | Cardholder authentication step, required for Strong Customer Authentication under PSD2 in Europe. |
| **SCA** | Strong Customer Authentication: two of knowledge, possession and inherence. |
| **PCI-DSS** | The card-industry security standard. Never store CVV; minimize and tokenize PAN storage. |
| **Token** | A surrogate for the card number, safe to store. |
| **Idempotency key** | A client-supplied unique key so a retried request produces one effect. |
| **Webhook** | An asynchronous callback from the PSP about payment events. |
| **Settlement** | The actual transfer of funds from the scheme or acquirer to the merchant, typically batched and delayed. |
| **Reconciliation** | Matching internal records to PSP and bank statements. |
| **Ledger** | The system of record for money movements, normally double-entry. |
| **Minor units** | The smallest currency unit (cents). Amounts are stored as integers, never floats. |

## 2. Payment lifecycle

```
Created -> Requires action (3DS) -> Authorized -> Captured (full / partial)
        -> Refunded (full / partial) / Voided / Failed / Disputed (chargeback)
        -> Settled -> Reconciled
```

Each arrow can fail, time out, or arrive twice. The tests are about what the **system believes** versus what the **PSP and bank believe**.

## 3. Top risks

| Risk | Why it matters |
|---|---|
| **Double charge** | Retries, double clicks and webhook replays without idempotency. The most damaging bug. |
| **Money mismatch** | Float arithmetic, wrong rounding mode, wrong currency exponent (JPY has 0 decimals, KWD has 3). |
| **Lost or out-of-order webhooks** | Webhooks are at-least-once and not ordered. A `refunded` event can arrive before `captured`. |
| **State divergence** | Your DB says paid; the PSP says failed (or the reverse) after a timeout. |
| **Auth expiry and partial capture** | Capturing after the hold lapsed, capturing more than authorized, or splitting shipments. |
| **3DS and SCA flows** | Frictionless vs challenge vs failed authentication; abandoned challenges; browser redirects. |
| **Security and PCI** | PAN or CVV in logs, test data, screenshots, or error messages. |
| **Fraud rules** | False positives block good customers; false negatives let fraud through. |
| **Reconciliation drift** | Fees, FX and timing differences make books and the bank disagree. |
| **Regulation** | PSD2, strong authentication, refund-timeline rules and local scheme rules. |

## 4. Test scenarios worth having

**Core flows**
- Authorize and capture (full, partial, multiple partials), authorize and void, capture then refund (full, partial, multiple).
- Declines by reason: insufficient funds, expired card, suspected fraud, invalid CVV. The user message and the retry options are correct for each.
- 3DS: frictionless success, challenge success, challenge failure, challenge timeout, user closes the tab.

**Wallets and bank payments**
- **Wallets** (Apple Pay, Google Pay): they pay with tokens rather than the card number. Test on real devices, merchant or domain verification, a removed or replaced card, and refunds back to the wallet.
- **Bank debits** (for example SEPA Direct Debit): success is not final. The debit can fail or be returned days later, so test that goods, ledger and customer messages cope with a reversal.
- **Redirect and bank-transfer methods:** the customer may never return. The result must come from the webhook or a status query, not the browser redirect. Test pending, expired and paid-after-timeout.
- **Disputes:** won, lost and unanswered before the deadline; the fee and the ledger entries for each.

**Reliability**
- **Idempotency:** same key twice produces one charge; same key with a different body is rejected; a different key is treated as a new payment.
- Timeout after the PSP accepted the charge: system reconciles by querying the PSP, not by blindly retrying.
- Webhooks: duplicate, out of order, delayed by hours, with an invalid signature (must be rejected), for an unknown payment.
- Concurrent capture and refund on the same payment.

**Money correctness**
- Amounts as integers in minor units, per-currency exponents, conversion between currencies, rounding mode (see section 6).
- Taxes and fees: line-level vs total-level rounding produce the same documented result.
- Totals always equal the sum of parts in the ledger (every debit has a matching credit).

**Security and compliance**
- Logs, traces, error pages and test fixtures contain no PAN or CVV.
- Card data entry goes through the PSP's hosted fields or iframe, so card numbers never touch your servers.
- Access control: who can refund, who can see full payment details.

**Reconciliation**
- A daily job compares internal payments with the PSP settlement report and classifies differences: missing, extra, amount mismatch, status mismatch.

## 5. Test data and environments

- Use the PSP's **test cards and sandbox** for behaviour (declines, 3DS, disputes). They are fast and free but do not match production in timing, fees or rare errors.
- **Never use real card data in tests.** Use PSP test numbers or generated tokens.
- Use a **mock PSP** (virtualized) for failure injection: timeouts, 500s, duplicate or reordered webhooks. The sandbox cannot produce these on demand.
- Keep a small **production smoke test** with a controlled low-value transaction and an immediate refund or void where policy allows.

## 6. Example: money correctness

```java
@Test
void roundingIsDeterministicAndTotalsMatch() {
    // Never use double for money.
    BigDecimal price = new BigDecimal("19.985");                      // HALF_EVEN gives 19.98, HALF_UP 19.99
    BigDecimal rounded = price.setScale(2, RoundingMode.HALF_EVEN);   // banker's rounding, matches the documented rule
    assertThat(rounded).isEqualByComparingTo("19.98");

    // Split a total across items without losing a cent
    List<Long> parts = Money.allocate(1000L, 3);                      // minor units: 334, 333, 333
    assertThat(parts.stream().mapToLong(Long::longValue).sum()).isEqualTo(1000L);
}

@ParameterizedTest
@CsvSource({ "JPY,1000,1000", "USD,1000,10.00", "KWD,1000,1.000" })
void minorUnitsRespectCurrencyExponent(String currency, long minor, String display) {
    assertThat(Money.format(currency, minor)).isEqualTo(display);
}
```

`HALF_EVEN` versus `HALF_UP` can differ by a cent across thousands of lines. The rule the business and the PSP use is what you assert.

## 7. Example: idempotency and webhook tests

```java
@Test
void sameIdempotencyKeyChargesOnce() {
    String key = UUID.randomUUID().toString();
    Response a = given().header("Idempotency-Key", key).body(charge(5000, "EUR")).post("/payments");
    Response b = given().header("Idempotency-Key", key).body(charge(5000, "EUR")).post("/payments");

    assertThat(b.path("paymentId")).isEqualTo(a.path("paymentId"));
    assertThat(psp.chargesFor(key)).hasSize(1);
}

@Test
void sameKeyDifferentBodyIsRejected() {
    String key = UUID.randomUUID().toString();
    given().header("Idempotency-Key", key).body(charge(5000, "EUR")).post("/payments");
    given().header("Idempotency-Key", key).body(charge(7000, "EUR")).post("/payments")
        .then().statusCode(422);
}

@Test
void webhookReplayAndReorderAreHarmless() {
    String id = createAuthorizedPayment();
    psp.sendWebhook("payment.refunded", id);   // arrives first
    psp.sendWebhook("payment.captured", id);   // arrives late
    psp.sendWebhook("payment.captured", id);   // duplicate

    assertThat(paymentStatus(id)).isEqualTo("REFUNDED");   // final state follows the model, not arrival order
    assertThat(ledger.entriesFor(id)).hasSize(2);          // one capture, one refund
}
```

## 8. Case study: card payments through a PSP, with webhooks and a ledger

> A **composite reference architecture** built from common industry patterns, not any one company's system. Names and numbers are illustrative.

### 8.1 Context

A merchant platform accepts card payments through a payment service provider (PSP). It must authorize, capture, refund, keep an internal double-entry ledger, pay out to merchants and reconcile against the PSP's settlement report. The PSP confirms results asynchronously by webhook, and webhooks can arrive late, twice or out of order.

### 8.2 Architecture

```mermaid
flowchart TD
    App["Checkout app"] --> API["Payments API"]
    API --> Idem[("Idempotency store")]
    API --> Orch["Payment orchestrator"]
    Orch --> PSP["PSP"]
    PSP -. "webhook" .-> Hook["Webhook receiver"]
    Hook --> Bus{{"Event bus"}}
    Orch --> Bus
    Bus --> Ledger["Ledger service"]
    Ledger --> LDB[("Ledger DB")]
    Bus --> Notif["Merchant notifications"]
    PSP -- "daily settlement file" --> Rec["Reconciliation job"]
    LDB --> Rec
    Rec --> Pay["Merchant payouts"]
```

### 8.3 End-to-end flow

```mermaid
sequenceDiagram
    participant A as Checkout
    participant P as Payments API
    participant S as PSP
    participant H as Webhook receiver
    participant L as Ledger
    participant R as Reconciliation
    A->>P: Pay 100.00 with key K1
    P->>S: Authorize with key K1
    S-->>P: Pending
    S-->>H: Webhook authorized
    H->>P: Mark authorized
    A->>P: Capture
    P->>S: Capture
    S-->>H: Webhook captured
    H->>L: Post debit and credit entries
    R->>S: Fetch settlement file
    R->>L: Compare by PSP reference
```

| Step | State change | What can go wrong |
|---|---|---|
| Authorize | `Created` to `Pending` | Timeout after the PSP accepted the request; retry charges twice without a key |
| Webhook | `Pending` to `Authorized` | Duplicate, out-of-order or forged webhook; capture webhook arrives before authorize |
| Capture | `Authorized` to `Captured` | Partial capture, or capture after authorization expiry |
| Ledger post | Entries written | Debits and credits do not sum to zero; rounding in minor units; posting twice |
| Settlement | `Captured` to `Settled` | PSP fees differ from the expected fee; missing or extra transactions |

### 8.4 Test map

| Layer | What it proves | How |
|---|---|---|
| Unit | Money in minor units, fee and FX rounding, state machine | Property tests: entries always sum to zero |
| Contract | PSP request and webhook schemas | Recorded payloads and schema checks |
| Component | Idempotency and webhook handling | PSP stub that delays, repeats, reorders and signs webhooks |
| Integration | API, orchestrator, bus and ledger agree | Containers; assert ledger entries per payment |
| E2E | Pay, capture, refund, payout for a few journeys | PSP sandbox plus a reconciliation run |
| Production | Money matches | Daily reconciliation; alert on any unmatched item; webhook lag metric |

Not tested end to end: card network behavior and PSP internals (sandboxes cannot reproduce them).

### 8.5 A traced end-to-end test

1. Send `pay 100.00` with key `K1`; the PSP stub accepts it but drops the response.
2. Retry with `K1`. Assert one PSP charge and the same payment id.
3. Deliver the `captured` webhook **before** `authorized`, then deliver it twice. Assert the final state is `Captured` and the ledger has one set of entries.
4. Assert the ledger sums to zero and the entry amount equals 10000 minor units.
5. Feed a settlement file with one extra and one missing transaction. Assert the reconciliation report lists exactly those two.

### 8.6 Lessons

- Idempotency keys and a webhook inbox (store, deduplicate, then process) prevent most duplicate-money incidents.
- Reconciliation is the final safety net, so test it as a first-class feature, not an afterthought.
- Never use real card data in tests; use the PSP's test cards and tokens.

### 8.7 Inside the payment orchestrator and webhook receiver

> The service that carries the most risk in this design, opened up one level (C4 level 3). Names are illustrative.

#### Internals

```mermaid
flowchart TD
    API["Payments API"] --> Idem["Idempotency guard"]
    Idem --> Orch["Payment orchestrator"]
    Orch --> SM["Payment state machine"]
    Orch --> PSPC["PSP client"]
    PSPC --> PSP["PSP"]
    PSP -. "webhook" .-> Sig["Signature check"]
    Sig --> Inbox[("Webhook inbox")]
    Inbox --> Proc["Event processor"]
    Proc --> SM
    SM --> Repo[("Payment DB")]
    SM --> Out["Outbox"]
    Out --> Bus{{"Event bus"}}
```

#### Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> Pending : sent to PSP
    Pending --> Authorized : webhook authorized
    Pending --> Failed : webhook declined
    Pending --> RequiresAction : 3DS challenge needed
    RequiresAction --> Authorized : webhook authorized
    RequiresAction --> Failed : challenge failed or abandoned
    Authorized --> Captured : capture confirmed
    Authorized --> Voided : authorization cancelled
    Authorized --> Expired : authorization timed out
    Captured --> PartiallyRefunded : partial refund
    Captured --> Refunded : full refund
    PartiallyRefunded --> Refunded : remaining refunded
    Captured --> Disputed : chargeback opened
    Disputed --> Captured : dispute won
    Disputed --> ChargedBack : dispute lost
    ChargedBack --> [*]
```

A late or repeated webhook may arrive for a state we already passed. The processor must never move the status backward. It ignores a repeat, but a late event that has not been applied yet (a capture arriving after the refund) must still be recorded in the ledger.

#### Contracts and data ownership

| Item | Owner or interface | Test |
|---|---|---|
| Payment record, idempotency keys | Orchestrator (its own DB) | Same key returns the same result, different body returns an error |
| Card data | PSP only (the platform keeps tokens) | Scan logs and DB for card numbers |
| Webhook payloads | PSP defines, receiver validates | Recorded payloads; forged signature rejected |
| `PaymentCaptured`, `PaymentRefunded` | Published through the outbox | Ledger consumer contract |

#### Failure path

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant P as PSP
    participant H as Webhook receiver
    O->>P: Capture with key K1
    P-->>H: Webhook captured
    H->>H: Store in inbox then process
    H->>O: State becomes Captured
    P-->>H: Same webhook again
    H->>H: Inbox sees duplicate id and skips
    P-->>O: Capture response arrives late
    O->>O: Already Captured so no second charge
```

#### Where the tests attach

- **Idempotency guard:** same key twice, same key with a different body, two parallel requests with one key.
- **Inbox:** deliver duplicate, out-of-order and forged webhooks; the final state and ledger entries must be the same.
- **State machine:** every `(from, to)` pair, including disputes.
- **Outbox:** crash after the DB write and before publish; the event must still go out. An outbox can send it twice, so consumers must deduplicate by event id.

## 9. Interview Questions with Answers

### Q1. How do you make sure a customer is never charged twice?

**Answer:** Idempotency end to end. The client sends an idempotency key; the server stores the key with the request fingerprint and the result, returns the stored result for a repeat, and rejects the same key with a different body. I test the cases that cause real double charges: double click, client retry after a timeout, a webhook delivered twice, and a retry racing the original. After an unknown outcome the system must query the PSP for the truth before retrying. A reconciliation job is the safety net, and I would alert on any duplicate in it.

### Q2. How do you test webhooks?

**Answer:** I treat them as at-least-once, unordered and possibly forged. Tests cover duplicates, out-of-order events (a refund before the capture), delayed delivery, unknown payment IDs, and invalid signatures, which must be rejected. The invariant is that the final state follows the lifecycle model and not the arrival order, and that the ledger has exactly one entry per real event. I use a mock PSP to send these on demand, since the sandbox can't.

### Q3. Why not use `double` for money, and what do you use?

**Answer:** Binary floating point cannot represent most decimal fractions exactly, so errors creep into sums and comparisons. I store money as integers in minor units, or as `BigDecimal` with an explicit scale and rounding mode, plus the currency. Currencies have different exponents (JPY 0, USD 2, KWD 3), so scale comes from the currency. I test the rounding rule the business documents (often half-even or half-up), allocation that never loses a cent, and that totals equal the sum of the parts.

### Q4. How do you test a system you cannot call in production, such as a payment gateway?

**Answer:** A test pyramid for the integration. Contract tests and a virtualized PSP cover the logic and failure modes: timeouts, declines, duplicate and reordered webhooks. The vendor sandbox covers a few happy-path and 3DS flows, knowing it differs from production in timing and rare errors. In production I run a tightly controlled synthetic transaction with a small amount and an immediate void or refund where the policy allows, plus monitoring on success rate, latency and decline reasons.

### Practice prompts (answer aloud)

1. Propose a reconciliation job and its alerting for PSP settlement files.
