# SDET Domain: Fintech and Payments

*Last updated: 2026-12-03.*

> Payments: authorization and capture, idempotency, webhooks, money correctness, PCI and reconciliation. Part of the [SDET Domain Playbook](SDET_Domain_Playbook.md), which has the method for approaching an unfamiliar domain and the cross-domain comparison. Related domains: [Travel and Booking](SDET_Domain_Travel.md), [Banking](SDET_Domain_Banking.md). General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [Vocabulary](#1-vocabulary)
2. [Payment lifecycle](#2-payment-lifecycle)
3. [Top risks](#3-top-risks)
4. [Test scenarios worth having](#4-test-scenarios-worth-having)
5. [Test data and environments](#5-test-data-and-environments)
6. [Example: money correctness](#6-example-money-correctness)
7. [Example: idempotency and webhook tests](#7-example-idempotency-and-webhook-tests)
8. [Interview Questions with Model Answers](#8-interview-questions-with-model-answers)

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
    BigDecimal price = new BigDecimal("19.995");
    BigDecimal rounded = price.setScale(2, RoundingMode.HALF_EVEN);   // banker's rounding, matches the documented rule
    assertThat(rounded).isEqualByComparingTo("20.00");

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

## 8. Interview Questions with Model Answers

### Q1. How do you make sure a customer is never charged twice?

**Model answer:** Idempotency end to end. The client sends an idempotency key; the server stores the key with the request fingerprint and the result, returns the stored result for a repeat, and rejects the same key with a different body. I test the cases that cause real double charges: double click, client retry after a timeout, a webhook delivered twice, and a retry racing the original. After an unknown outcome the system must query the PSP for the truth before retrying. A reconciliation job is the safety net, and I would alert on any duplicate in it.

### Q2. How do you test webhooks?

**Model answer:** I treat them as at-least-once, unordered and possibly forged. Tests cover duplicates, out-of-order events (a refund before the capture), delayed delivery, unknown payment IDs, and invalid signatures, which must be rejected. The invariant is that the final state follows the lifecycle model and not the arrival order, and that the ledger has exactly one entry per real event. I use a mock PSP to send these on demand, since the sandbox can't.

### Q3. Why not use `double` for money, and what do you use?

**Model answer:** Binary floating point cannot represent most decimal fractions exactly, so errors creep into sums and comparisons. I store money as integers in minor units, or as `BigDecimal` with an explicit scale and rounding mode, plus the currency. Currencies have different exponents (JPY 0, USD 2, KWD 3), so scale comes from the currency. I test the rounding rule the business documents (often half-even or half-up), allocation that never loses a cent, and that totals equal the sum of the parts.

### Q4. How do you test a system you cannot call in production, such as a payment gateway?

**Model answer:** A test pyramid for the integration. Contract tests and a virtualized PSP cover the logic and failure modes: timeouts, declines, duplicate and reordered webhooks. The vendor sandbox covers a few happy-path and 3DS flows, knowing it differs from production in timing and rare errors. In production I run a tightly controlled synthetic transaction with a small amount and an immediate void or refund where the policy allows, plus monitoring on success rate, latency and decline reasons.

### Practice prompts (answer aloud)

1. Propose a reconciliation job and its alerting for PSP settlement files.
