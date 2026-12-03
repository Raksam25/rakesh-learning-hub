# SDET Domain Playbook: Travel, Fintech and Banking

*Last updated: 2026-12-03.*

> Lead SDET / Test Architect / Principal Test Engineer interviews often ask "how would you test X in our domain?". The testing skills are the same; the **risks, vocabulary and failure modes** are domain-specific. This playbook covers three domains: **travel and booking**, **fintech and payments**, and **banking**. Each section has the vocabulary, the lifecycle, the top risks, concrete test scenarios and model answers. General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [How to Approach an Unfamiliar Domain](#1-how-to-approach-an-unfamiliar-domain)
2. [Travel and Booking](#2-travel-and-booking)
3. [Fintech and Payments](#3-fintech-and-payments)
4. [Banking](#4-banking)
5. [Cross-Domain Themes](#5-cross-domain-themes)
6. [Domain Interview Questions with Model Answers](#6-domain-interview-questions-with-model-answers)

---

## 1. How to Approach an Unfamiliar Domain

This is a common Principal-level question. A good answer is a **method**, not trivia.

1. **Learn the glossary first.** Ask for the 20 terms people use daily. Wrong vocabulary produces wrong tests.
2. **Draw the lifecycle as a state machine.** Every domain has long-lived entities (booking, payment, loan, claim). List the states, the allowed transitions and the events that trigger them. Most bugs are illegal or missing transitions.
3. **Find where the money and the law are.** Money movement, tax, refunds, personal data and regulated steps carry the highest risk. Test those first and deepest.
4. **Map the integrations.** List every external party (suppliers, banks, gateways, regulators), what each one's sandbox does **differently** from production, and which failures you must simulate.
5. **Ask the experts for the "scars".** Ask support, finance and operations which incidents hurt most. Those are your regression tests.
6. **Turn risks into a test strategy.** Rank by impact times likelihood, choose the cheapest layer that catches each risk, and name what you will not test.

> **One-line version:** *glossary, state machine, money and compliance risks, integrations, past incidents, then strategy.*

---

## 2. Travel and Booking

### 2.1 Vocabulary

| Term | Meaning |
|---|---|
| **GDS** | Global Distribution System (Sabre, Amadeus, Travelport). Aggregates airline, hotel and car inventory behind one API. |
| **NDC** | IATA's XML/API standard for airlines to sell directly, with richer offers than GDS fares. |
| **PNR** | Passenger Name Record: the booking, identified by a 6-character record locator. Holds passengers, segments, contacts, remarks and ticketing info. |
| **Segment** | One flight leg of an itinerary. An itinerary is one or more segments. |
| **Fare basis / RBD** | The fare code and the booking class (reservation booking designator, e.g. Y, M, K) that drive price and rules. |
| **Fare rules** | Conditions on a fare: change and cancel penalties, minimum and maximum stay, advance purchase, refundability. |
| **Ticket number** | 13 digits: 3-digit airline code plus 10 digits. A PNR can hold several tickets. |
| **TTL** | Ticket time limit: the deadline to issue a ticket before the airline auto-cancels the booking. |
| **Void / refund / exchange** | Void: cancel a ticket within the same-day window, normally at no cost. Refund: money back minus penalties. Exchange (reissue): change the itinerary, with add-collect or residual value. |
| **ADM / ACM** | Agency Debit/Credit Memo: airline's after-the-fact charge or credit to an agency. |
| **BSP** | Billing and Settlement Plan: the IATA mechanism for settling airline ticket sales with agencies. |
| **YQ / YR** | Carrier-imposed surcharges, taxed and refunded differently from base fare. |
| **ROE** | Rate of exchange used to convert fares and taxes between currencies. |
| **Rate plan** (hotels) | A priced offer with its own cancellation policy, meal plan and payment model (pay now vs pay at property). |

### 2.2 The booking lifecycle

```
Search -> Shop/Price -> Select -> Book (PNR created) -> Payment (auth)
   -> Ticket issued (capture) -> Post-sale: change / exchange / refund / void
   -> Fulfilment (check-in, travel) -> Settlement (BSP, supplier invoice, reconciliation)
```

Typical PNR/booking states: `Created -> Held -> Ticketed -> Changed -> Cancelled / Refunded / Voided`. Some cases need extra states, such as `Schedule-changed` and `Partially refunded`.

### 2.3 Top risks and why they happen

| Risk | Why it happens |
|---|---|
| **Price changes between search and book** | Fares are dynamic and cached; the price shown at search can differ at booking. The system needs a defined price-change path. |
| **Availability caching** | Cached inventory is stale; the seat can be gone by booking time (a "sell failure"). |
| **Race conditions and double booking** | Two users book the last seat, or a retry creates a second PNR. |
| **Multi-step bookings with partial failure** | Flight booked, hotel failed, payment taken. Needs compensation and no orphaned PNRs. |
| **Time zones and dates** | Airport-local times, overnight flights, the date line, DST, and "arrives the next day" logic. |
| **Currency and rounding** | Fare in one currency, charge in another, taxes rounded per line vs per total, ROE timing. |
| **Refund and exchange rules** | Penalties, residual value, taxes refundable or not, partial refunds on multi-passenger or multi-segment tickets. |
| **Supplier behaviour** | Slow responses, timeouts, different error codes, undocumented rules, sandbox data that differs from production. |
| **Involuntary changes** | The airline cancels or retimes a flight; the booking must be re-accommodated or refunded without a penalty. |
| **Passenger data** | Names must match the passport; name-change rules; infant and child pricing; special characters and long names. |

### 2.4 Test scenarios worth having

**Search and pricing**
- Same route, different dates, passenger mixes (1 adult, 2 adults + 1 child + 1 infant) and cabins.
- Price at search vs price at book: unchanged, increased (above and below tolerance), decreased, unavailable.
- Multi-currency: the display currency differs from the supplier and the payment currency; verify ROE and rounding.
- Fare rules shown to the customer match the supplier's rules.

**Booking**
- Happy path, plus every supplier error (sell failure, timeout, duplicate booking warning, invalid passenger data).
- **Idempotent retry:** a timeout after the supplier created the PNR must not create a second one.
- Held booking and TTL expiry: auto-cancel at the right time, in the right time zone.
- Concurrency: two sessions on the last seat.

**Payment and ticketing**
- Authorize, then ticket; ticketing fails after auth: the authorization must be voided and the PNR released or flagged.
- Payment succeeds and ticketing times out: the system must reconcile (ticket exists or not) and not charge twice.

**Post-sale**
- Void in the window and just after it (must become a refund path).
- Refund: full, partial, no-show, non-refundable fare with refundable taxes, YQ handling, multi-passenger with one passenger refunded.
- Exchange: same price, add-collect, residual value, change of date only vs change of route, fare rule penalty applied.
- Schedule change: segment retimed or cancelled; customer notification and free change or refund.

**Money and reconciliation**
- Every ticket, refund and exchange appears once in the ledger with the right amount and currency.
- Supplier invoice or BSP settlement file reconciles to internal records; mismatches are reported, not silently dropped.

### 2.5 Test strategy for supplier-heavy systems

| Layer | Approach |
|---|---|
| **Contract tests** | Pact or schema checks against each supplier API. Catches shape changes before production. See [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md) and the contract-testing section in [SDET_Automation_Reference.md](SDET_Automation_Reference.md). |
| **Service virtualization** | Record or mock supplier responses so you can simulate errors, slowness and rare fare rules that the sandbox cannot produce. |
| **Supplier sandbox** | A small, curated set of tests only. Sandboxes are slow, flaky, rate-limited and inconsistent with production, so do not put the whole suite on them. |
| **Golden-file / replay tests** | Save real (masked) supplier responses for tricky cases (multi-segment refunds, tax breakdowns) and replay them against your pricing and refund logic. |
| **Production synthetic checks** | Search-only and booking-with-void checks, with a tiny controlled spend, to detect supplier drift. See shift-right in [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md). |
| **Load** | Search is the hot path: many searches per booking, heavy fan-out to suppliers, caching and rate limits. Load-test search and caching separately from booking. |

### 2.6 Example: a booking state machine test

Model the allowed transitions explicitly and test both the allowed and the forbidden ones.

```java
enum State { CREATED, HELD, TICKETED, CANCELLED, REFUNDED, VOIDED }

static final Map<State, Set<State>> ALLOWED = Map.of(
    State.CREATED,   Set.of(State.HELD, State.CANCELLED),
    State.HELD,      Set.of(State.TICKETED, State.CANCELLED),
    State.TICKETED,  Set.of(State.VOIDED, State.REFUNDED),
    State.CANCELLED, Set.of(),
    State.REFUNDED,  Set.of(),
    State.VOIDED,    Set.of());

@ParameterizedTest
@MethodSource("allStatePairs")
void transitionsFollowTheModel(State from, State to) {
    Booking b = bookingInState(from);
    boolean allowed = ALLOWED.get(from).contains(to);
    if (allowed) {
        assertDoesNotThrow(() -> b.transitionTo(to));
    } else {
        assertThrows(IllegalStateException.class, () -> b.transitionTo(to));
    }
}
```

Generating every (from, to) pair catches missing guards that hand-picked cases miss.

### 2.7 Example: idempotent booking on retry

```java
@Test
void retryAfterTimeoutDoesNotCreateSecondBooking() {
    String key = UUID.randomUUID().toString();
    supplier.failNextResponseAfterCreating();          // supplier created the PNR, response lost

    Response first = book(key);                        // client sees a timeout / 5xx
    Response retry = book(key);                        // same idempotency key

    assertThat(retry.statusCode()).isEqualTo(200);
    assertThat(supplier.pnrCount()).isEqualTo(1);      // exactly one booking at the supplier
    assertThat(retry.path("bookingId")).isEqualTo(lookupBookingId(key));
}
```

---

## 3. Fintech and Payments

### 3.1 Vocabulary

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

### 3.2 Payment lifecycle

```
Created -> Requires action (3DS) -> Authorized -> Captured (full / partial)
        -> Refunded (full / partial) / Voided / Failed / Disputed (chargeback)
        -> Settled -> Reconciled
```

Each arrow can fail, time out, or arrive twice. The tests are about what the **system believes** versus what the **PSP and bank believe**.

### 3.3 Top risks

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

### 3.4 Test scenarios worth having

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
- Amounts as integers in minor units, per-currency exponents, conversion between currencies, rounding mode (see 3.6).
- Taxes and fees: line-level vs total-level rounding produce the same documented result.
- Totals always equal the sum of parts in the ledger (every debit has a matching credit).

**Security and compliance**
- Logs, traces, error pages and test fixtures contain no PAN or CVV.
- Card data entry goes through the PSP's hosted fields or iframe, so card numbers never touch your servers.
- Access control: who can refund, who can see full payment details.

**Reconciliation**
- A daily job compares internal payments with the PSP settlement report and classifies differences: missing, extra, amount mismatch, status mismatch.

### 3.5 Test data and environments

- Use the PSP's **test cards and sandbox** for behaviour (declines, 3DS, disputes). They are fast and free but do not match production in timing, fees or rare errors.
- **Never use real card data in tests.** Use PSP test numbers or generated tokens.
- Use a **mock PSP** (virtualized) for failure injection: timeouts, 500s, duplicate or reordered webhooks. The sandbox cannot produce these on demand.
- Keep a small **production smoke test** with a controlled low-value transaction and an immediate refund or void where policy allows.

### 3.6 Example: money correctness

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

### 3.7 Example: idempotency and webhook tests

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

---

## 4. Banking

### 4.1 Vocabulary

| Term | Meaning |
|---|---|
| **Core banking** | The system of record for accounts, balances, transactions and products (often decades old, sometimes mainframe). |
| **Account types** | Current/checking, savings, loan, credit line, fixed deposit. Each has its own rules. |
| **Posting** | Writing a transaction to the ledger. Pending vs posted (booked) matters for available balance. |
| **Value date vs booking date** | When funds count for interest and availability vs when the entry was recorded. |
| **EOD / batch** | End-of-day processing: interest accrual, fees, statements, limit resets, file exports. |
| **Payment rails** | ACH, SEPA, Faster Payments, RTGS, SWIFT, card networks. Each has its own cut-offs and formats. |
| **ISO 20022** | The XML message standard for payments (`pain.001` initiation, `pacs.008` interbank credit transfer, `camt.053` statement). |
| **SWIFT MT103** | The legacy single customer credit transfer message, being replaced by ISO 20022. |
| **KYC / AML** | Know Your Customer and Anti-Money Laundering: identity verification, transaction monitoring, sanctions screening. |
| **Maker-checker** | Dual control: one user prepares, another approves. |
| **Day-count convention** | How interest accrues: Actual/360, Actual/365, 30/360. |
| **Open banking** | Regulated APIs (PSD2 in Europe) that let licensed third parties access accounts with consent. |

### 4.2 Characteristics that change how you test

1. **Correctness over speed.** A wrong balance is an incident and often a regulatory event.
2. **Time is an input.** Interest, fees, limits and cut-offs depend on the date. Tests need a **controllable clock** and **business calendars** (weekends and bank holidays by country).
3. **Batch processing.** Many results are produced overnight. Test the batch, its restartability, ordering and what happens when it fails halfway.
4. **Legacy and integration.** Mainframes, file transfers, message queues and fixed-width files. Contract and file-format tests matter more than UI tests.
5. **Audit and traceability.** Every change needs evidence: who, what, when and why. Test results and requirement traceability are part of the deliverable.
6. **Regulation.** KYC/AML, sanctions, data protection, SOX-style controls, operational resilience.
7. **Data sensitivity.** Real customer data must not reach test environments without masking.

### 4.3 Top risks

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

### 4.4 Test scenarios worth having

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

**Migration**
- Reconcile record counts, balances and key attributes between old and new systems for the migrated population.
- **Parallel run:** feed the same transactions to both systems and compare results daily.

### 4.5 Test data and environments

- **Mask or synthesize** customer data; keep referential integrity and realistic distributions (balances, ages, products).
- Keep **named scenario accounts** (overdrawn, dormant, joint, multi-currency, blocked) so tests are reproducible.
- Environments are often **shared and scarce**; booking, reset and data refresh are part of the test strategy.
- **Service virtualization** for payment rails, credit bureaus and sanctions providers.
- A **controllable clock** per test environment or per test, and loadable business calendars.

### 4.6 Example: the conservation invariant

```java
@Test
void transferConservesMoney() {
    BigDecimal before = ledger.totalOfAllAccounts();          // customer + fee + suspense accounts

    transfer(from, to, new BigDecimal("250.00"));

    assertThat(balance(from)).isEqualByComparingTo(fromBefore.subtract(new BigDecimal("250.00")));
    assertThat(balance(to)).isEqualByComparingTo(toBefore.add(new BigDecimal("250.00")));
    assertThat(ledger.totalOfAllAccounts()).isEqualByComparingTo(before);   // nothing created or lost
}
```

### 4.7 Example: time-dependent interest with a controllable clock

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

---

## 5. Cross-Domain Themes

| Theme | Travel | Fintech | Banking |
|---|---|---|---|
| **Money correctness** | Fares, taxes, ROE, refunds | Minor units, rounding, FX, fees | Balances, interest, fees, value dates |
| **Idempotency** | Duplicate PNR on retry | Duplicate charge on retry | Duplicate posting on batch rerun |
| **State machines** | Booking, ticket, refund | Payment, dispute | Account, payment, loan |
| **Third-party systems** | GDS, airlines, hotels | PSPs, acquirers, schemes | Rails, mainframe, credit bureaus |
| **Async and eventual consistency** | Supplier callbacks, schedule changes | Webhooks | Batch, file exchange |
| **Time** | Time zones, TTL, DST | Auth expiry, settlement timing | Cut-offs, calendars, accrual |
| **Compliance** | Passenger data, consumer refund rules | PCI-DSS, PSD2/SCA | KYC/AML, audit, SOX-style controls |
| **Reconciliation** | Supplier invoices, BSP | PSP settlement reports | Nostro/vostro, statements, ledger vs core |
| **Test environment pain** | Weak sandboxes | Sandbox lacks failure modes | Scarce shared environments |
| **Peak load** | Search spikes, holiday sales | Sales events, month end | Salary day, month end, EOD window |

**What transfers directly:** your travel experience with idempotency, reconciliation, refunds, supplier unreliability and state machines is the same skill set fintech and banking ask for. Use travel examples when answering fintech or banking questions and name the parallel explicitly.

---

## 6. Domain Interview Questions with Model Answers

### 6.1 How would you test a booking flow that depends on several unreliable suppliers?
**Model answer:** I split it by layer. Contract tests pin each supplier's API shape, so a change fails in CI and not in production. Service virtualization simulates what the sandbox cannot produce: timeouts, duplicate responses, rare fare rules and price changes between search and book. A small curated set runs against the real sandbox to catch integration drift. The risky behaviours get explicit tests: idempotent retry so a timeout never creates a second booking, compensation when one leg of a multi-leg booking fails, and the price-change path. Production synthetic checks and reconciliation against supplier invoices catch what pre-production cannot.

### 6.2 What are the hardest things to test about flights and refunds?
**Model answer:** The combinatorics and the money. Refunds depend on fare rules, taxes that are refundable or not, partial refunds across passengers and segments, currency conversion and timing. I build a decision table from the fare rules, add replayed real supplier responses for the tricky cases, and assert on the ledger and not only the screen. Dates and time zones need their own cases: overnight flights, the date line and DST. Then I reconcile to supplier or BSP settlement files so errors that only show up in money are caught.

### 6.3 How do you make sure a customer is never charged twice?
**Model answer:** Idempotency end to end. The client sends an idempotency key; the server stores the key with the request fingerprint and the result, returns the stored result for a repeat, and rejects the same key with a different body. I test the cases that cause real double charges: double click, client retry after a timeout, a webhook delivered twice, and a retry racing the original. After an unknown outcome the system must query the PSP for the truth before retrying. A reconciliation job is the safety net, and I would alert on any duplicate in it.

### 6.4 How do you test webhooks?
**Model answer:** I treat them as at-least-once, unordered and possibly forged. Tests cover duplicates, out-of-order events (a refund before the capture), delayed delivery, unknown payment IDs, and invalid signatures, which must be rejected. The invariant is that the final state follows the lifecycle model and not the arrival order, and that the ledger has exactly one entry per real event. I use a mock PSP to send these on demand, since the sandbox can't.

### 6.5 Why not use `double` for money, and what do you use?
**Model answer:** Binary floating point cannot represent most decimal fractions exactly, so errors creep into sums and comparisons. I store money as integers in minor units, or as `BigDecimal` with an explicit scale and rounding mode, plus the currency. Currencies have different exponents (JPY 0, USD 2, KWD 3), so scale comes from the currency. I test the rounding rule the business documents (often half-even or half-up), allocation that never loses a cent, and that totals equal the sum of the parts.

### 6.6 How do you test a system you cannot call in production, such as a payment gateway?
**Model answer:** A test pyramid for the integration. Contract tests and a virtualized PSP cover the logic and failure modes: timeouts, declines, duplicate and reordered webhooks. The vendor sandbox covers a few happy-path and 3DS flows, knowing it differs from production in timing and rare errors. In production I run a tightly controlled synthetic transaction with a small amount and an immediate void or refund where the policy allows, plus monitoring on success rate, latency and decline reasons.

### 6.7 What does test strategy look like for a core banking migration?
**Model answer:** The risk is silent data change, so the strategy is comparison. First, reconcile counts, balances and key attributes between old and new for the migrated population. Second, run both systems in parallel on the same inputs and diff the outputs daily, including interest and fees. Third, rehearse the cut-over end to end with the actual runbook, including rollback. Fourth, rely on a controllable clock to test month end, year end and leap days without waiting. Evidence for each step is kept for audit.

### 6.8 How do you test batch and end-of-day processing?
**Model answer:** I treat the batch as a product. Cases: normal run, empty input, malformed record, failure halfway and **restart without double posting** (idempotent by design), dependencies between jobs, and volume inside the processing window. I check results with invariants, for example that total debits equal total credits and that a rerun produces no new postings. The clock is controllable so I can run several business days in minutes, including weekends and holidays.

### 6.9 How do you test interest and fee calculations?
**Model answer:** I start from the documented formula and write table-driven tests per day-count convention (Actual/360, Actual/365, 30/360), covering leap years, month ends and rate changes mid-period. I compare against an independent reference calculation, such as a separate implementation or a spreadsheet the business trusts. Rounding gets its own tests since a one-cent difference per account becomes a real amount over millions of accounts.

### 6.10 What compliance concerns affect how you test?
**Model answer:** Three groups. Data: customer and card data must not reach test environments unmasked, and PAN or CVV must never appear in logs or fixtures. Control: maker-checker, access control and audit trails are testable features, and I test that they work. Evidence: regulated domains need traceable results, so requirement to test to result is kept in a form an auditor can read. Screening (KYC/AML, sanctions) needs tests for hits, near matches and clean names, since a missed hit is a legal problem.

### 6.11 What is the same, and what differs, between testing travel, fintech and banking?
**Model answer:** The shared core is money correctness, idempotency, state machines, third-party integration, reconciliation and time. What differs is the dominant risk. Travel: unreliable suppliers and complex pricing rules. Fintech: duplicate or lost money movements in an asynchronous world, and security standards like PCI. Banking: correctness over time (interest, cut-offs, batch), legacy integration, audit and regulation. So the tooling is similar, but the emphasis shifts: virtualization and contract testing for travel, idempotency and webhook handling for fintech, clock control, batch and reconciliation for banking.

### 6.12 You join a company in a domain you don't know. What do you do in the first 30 days?
**Model answer:** See [section 1](#1-how-to-approach-an-unfamiliar-domain). In short: learn the glossary, draw the lifecycle as a state machine, find where money and compliance risk sit, map integrations and what their sandboxes miss, collect the incident history from support and finance, then turn that into a ranked risk list and a strategy. I share the draft with domain experts early and let them correct it, since that also builds trust.

---

### Practice prompts (answer aloud)
1. Design the test strategy for a flight exchange feature with add-collect and residual value.
2. A customer was charged once but the booking shows unpaid. Walk through how you investigate and what test would have caught it.
3. Design the invariants you would check after a nightly batch on a ledger.
4. How would you load-test salary day for a retail bank, and what would you measure?
5. Propose a reconciliation job and its alerting for PSP settlement files.
6. Pick one domain and list its five most expensive past-incident types, then the tests that would prevent each.
