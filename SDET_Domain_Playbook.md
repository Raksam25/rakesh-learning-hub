# SDET Domain Playbook: Travel, Fintech, Banking, E-commerce, Telecom, Healthcare and Insurance

*Last updated: 2026-12-03.*

> Lead SDET / Test Architect / Principal Test Engineer interviews often ask "how would you test X in our domain?". The testing skills are the same; the **risks, vocabulary and failure modes** are domain-specific. This playbook covers seven domains: **travel and booking**, **fintech and payments**, **banking**, **e-commerce and retail**, **telecom**, **healthcare** and **insurance**. Each section has the vocabulary, the lifecycle, the top risks, concrete test scenarios and model answers. General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [How to Approach an Unfamiliar Domain](#1-how-to-approach-an-unfamiliar-domain)
2. [Travel and Booking](#2-travel-and-booking)
3. [Fintech and Payments](#3-fintech-and-payments)
4. [Banking](#4-banking)
5. [E-commerce and Retail](#5-e-commerce-and-retail)
6. [Telecom](#6-telecom)
7. [Healthcare](#7-healthcare)
8. [Insurance](#8-insurance)
9. [Cross-Domain Themes](#9-cross-domain-themes)
10. [Domain Interview Questions with Model Answers](#10-domain-interview-questions-with-model-answers)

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

## 5. E-commerce and Retail

### 5.1 Vocabulary

| Term | Meaning |
|---|---|
| **PIM** | Product Information Management: the master source of product data, attributes and media. |
| **SKU** | Stock keeping unit: the sellable variant (size, colour) of a product. |
| **OMS** | Order Management System: owns the order lifecycle, splits, routing and status. |
| **WMS** | Warehouse Management System: picking, packing, stock locations. |
| **ATP** | Available to promise: stock that can still be sold (on hand minus reserved, plus inbound where allowed). |
| **Reservation** | Stock held for a cart or order. **Soft**: expires after a time. **Hard**: held until fulfilment or release. |
| **Promotion / coupon** | A price rule: percent off, amount off, BOGO, bundle, free shipping, with eligibility and stacking rules. |
| **Tax inclusive / exclusive** | Whether displayed prices contain VAT or sales tax. Destination-based tax depends on the delivery address. |
| **Split shipment** | One order shipped in several parcels, from several warehouses or sellers. |
| **RMA** | Return merchandise authorization: the return and refund process. |
| **Marketplace** | A platform with third-party sellers: split orders, split payments, seller payouts and commissions. |
| **Waiting room** | A queue that admits users gradually during a traffic spike. |

### 5.2 Order lifecycle

```
Browse/Search -> Cart -> Checkout (address, shipping, tax, promo, payment)
  -> Order placed -> Payment authorized/captured -> Stock reserved -> Routed to warehouse/seller
  -> Picked -> Packed -> Shipped (tracking) -> Delivered
  -> Return requested -> Received -> Refunded / Exchanged
```

Typical states: `Placed -> Paid -> Allocated -> Partially shipped -> Shipped -> Delivered`, with `Cancelled`, `Returned` and `Partially refunded` branches.

### 5.3 Top risks

| Risk | Why it happens |
|---|---|
| **Overselling** | Two buyers take the last unit, a stock sync is late, or reservations never expire. |
| **Wrong price at checkout** | Price caches, promotion rules applied in the wrong order, rounding differences between cart, order and invoice. |
| **Promotion bugs** | Stacking, exclusions, minimum spend, expired codes, a coupon used twice, and negative totals. Marketing logic changes weekly. |
| **Tax and shipping errors** | Destination-based tax, tax-inclusive vs exclusive display, free-shipping thresholds, and region exclusions. |
| **Payment and order divergence** | Payment taken but the order was not created (or the reverse) after a timeout. |
| **Partial fulfilment** | Some items shipped, some cancelled; partial refunds must match the items, taxes and promotions they carried. |
| **Search and discovery** | Wrong ranking, missing synonyms, empty results, broken filters and facets, stale indexes after catalog changes. |
| **Peak load** | Flash sales, Black Friday, a viral product. Caches, the database and third-party calls (payment, tax, shipping) all fail at once. |
| **Bots and abuse** | Scalpers, card testing, coupon scraping, account takeover. |
| **Catalog data quality** | Missing images, wrong attributes, price or currency errors from the PIM or a supplier feed. |
| **Marketplace complexity** | Seller-specific shipping and returns, split payments and payout reconciliation. |

### 5.4 Test scenarios worth having

**Cart and pricing**
- Cart totals recalculate on every change: quantity, variant, coupon added or removed, address change (tax and shipping), currency change.
- The price shown on the product page, the cart, the order confirmation and the invoice are identical, or a defined price-change message is shown.
- Promotion decision table (see 5.6): stacking, exclusions, minimum spend, per-customer limits, date windows and time zones.
- Rounding: per-line vs per-order tax produces the documented total and refunds reverse the same amounts.

**Inventory**
- Last-item race: N concurrent buyers, exactly one succeeds, nobody is charged for an item that can't ship.
- Reservation expiry: an abandoned cart or a failed payment releases the stock.
- Multi-warehouse allocation, backorders and pre-orders, and stock sync delays between the OMS, WMS and storefront.

**Checkout and payment**
- Idempotent order creation: a double click or a retry after a timeout creates one order and one charge (see [section 3.7](#37-example-idempotency-and-webhook-tests)).
- Payment fails after the stock is reserved: stock is released. Payment succeeds but order creation fails: the system reconciles and does not lose the order.
- Guest checkout, saved cards, wallets, buy-now-pay-later, gift cards and store credit applied in the documented order.

**Fulfilment and returns**
- Split shipments: the right items, tracking numbers and customer messages for each parcel.
- Cancellation at each stage (before pick, after pack, after ship) behaves as designed.
- Return and refund: full, partial, a single item from a multi-item order, with promotion and tax reversed proportionally, and a refund to the original payment method.

**Search and discovery**
- Relevance: a fixed set of queries with expected top results (a **golden query set**), synonyms, typos, plurals, zero-result handling and facet counts.
- Index freshness: a new product, a price change or an out-of-stock item shows up within the agreed time.
- Sort and filter combinations and pagination (no duplicates or gaps across pages).

**Non-functional**
- Load: realistic mix (browse heavy, few checkouts), cache hit ratios, a flash-sale spike with a waiting room, graceful degradation when tax, shipping or recommendation services are slow (checkout still works, optional widgets drop out).
- Security: coupon and gift-card brute force, price tampering in the request, access to other customers' orders, card testing against the payment form, bot protection.
- Accessibility and mobile: checkout works with a keyboard and a screen reader, and on slow mobile networks.

### 5.5 Test strategy

| Layer | Approach |
|---|---|
| **Pricing and promotion engine** | Unit and table-driven tests as pure functions. This is where most defects live, and where it is cheapest to test. |
| **API** | Cart, checkout and order APIs with controlled stock and promotion fixtures. Cover idempotency and concurrency here. |
| **Contract** | Between storefront, cart, OMS, payment, tax and shipping services. See contract testing in [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md). |
| **UI end to end** | A few critical journeys only: search to purchase, guest and logged in, a return. Keep them stable and fast. |
| **Search** | Golden query set, run on every relevance or index change. |
| **Load** | Separate profiles for browse, search and checkout. Rehearse peak events well before they happen. |
| **Production** | Synthetic checkout with a test product that is excluded from reporting, and real-time monitoring of conversion, error rate and payment success during campaigns. |

### 5.6 Example: promotion stacking as a decision table

```java
@ParameterizedTest(name = "{0}")
@CsvSource(delimiter = '|', textBlock = """
    # case                            | subtotal | coupons               | expectedTotal
    10pct only                        | 100.00   | SAVE10                | 90.00
    5 off only                        | 100.00   | FIVEOFF               | 95.00
    both, percent first (policy)      | 100.00   | SAVE10,FIVEOFF        | 85.00
    free shipping + percent           | 100.00   | FREESHIP,SAVE10       | 90.00
    below minimum spend               | 20.00    | SAVE10_MIN50          | 20.00
    exclusive code blocks others      | 100.00   | VIP50,SAVE10          | 50.00
    discount cannot go below zero     | 3.00     | FIVEOFF               | 0.00
    """)
void promotionRulesFollowPolicy(String name, BigDecimal subtotal, String coupons, BigDecimal expected) {
    Cart cart = cartWith(subtotal);
    for (String code : coupons.split(",")) { cart.apply(code); }
    assertThat(cart.total()).isEqualByComparingTo(expected);
}
```

The order of application (percent before amount, or the reverse) is a business rule that must be written down; the test makes it executable.

### 5.7 Example: the last-item race

```java
@Test
void lastItemCanOnlyBeSoldOnce() throws Exception {
    stock.set("SKU-1", 1);
    int buyers = 20;
    var pool = Executors.newFixedThreadPool(buyers);
    var start = new CountDownLatch(1);

    List<Future<Boolean>> results = new ArrayList<>();
    for (int i = 0; i < buyers; i++) {
        results.add(pool.submit(() -> { start.await(); return checkout("SKU-1").succeeded(); }));
    }
    start.countDown();                                    // release everyone at once

    long sold = 0;
    for (var f : results) { if (f.get(10, TimeUnit.SECONDS)) sold++; }

    assertThat(sold).isEqualTo(1);
    assertThat(stock.available("SKU-1")).isEqualTo(0);    // never negative
    assertThat(orders.countFor("SKU-1")).isEqualTo(1);
}
```

---

## 6. Telecom

### 6.1 Vocabulary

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

### 6.2 Order-to-activate and usage-to-cash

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

### 6.3 Top risks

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

### 6.4 Test scenarios worth having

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

### 6.5 Test strategy

| Layer | Approach |
|---|---|
| **Rating and billing logic** | Table-driven tests with controlled usage records and a **controllable clock**. This is where precision matters most. |
| **Interface and contract** | TM Forum Open APIs and vendor interfaces under contract tests; schema and mandatory-field checks on files and records. |
| **Order flows** | End-to-end through a test environment that includes the vendor systems, plus fault injection at each hand-off. |
| **Data** | Synthetic subscribers in named states (prepaid, postpaid, suspended, roaming, ported-in, eSIM) and a CDR generator that produces edge cases. |
| **Reconciliation** | Automated comparison of counts and amounts between network, mediation, rating, billing and the general ledger. |
| **Volume and performance** | Dedicated production-like environment for bill runs and online charging. |
| **Regression by comparison** | Run the same inputs through the old and the new release and diff the results. |

### 6.6 Example: table-driven rating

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

### 6.7 Example: mediation de-duplication and late records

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

---

## 7. Healthcare

### 7.1 Vocabulary

| Term | Meaning |
|---|---|
| **EHR / EMR** | Electronic health (medical) record system holding a patient's clinical history. |
| **PHI** | Protected health information: any health data that identifies a person. The core of HIPAA (US). Health data is "special category" data under GDPR (EU). |
| **HIPAA** | US law with a Privacy Rule, a Security Rule and breach-notification duties. Vendors handling PHI sign a business associate agreement (BAA). |
| **HL7 v2** | Older, widely deployed pipe-delimited messages: ADT (admit/discharge/transfer), ORM (orders), ORU (results). |
| **FHIR** | Modern REST/JSON standard with resources such as Patient, Encounter, Observation and MedicationRequest. SMART on FHIR adds OAuth-based app launch. |
| **DICOM** | The standard for medical imaging data and its transfer. |
| **Terminologies** | Coded vocabularies: ICD-10 (diagnoses), SNOMED CT (clinical terms), LOINC (lab tests), RxNorm (drugs), CPT (procedures). |
| **MPI** | Master patient index: links records that belong to the same person across systems. |
| **Interface engine** | Middleware that routes and transforms messages between systems (for example Mirth/NextGen Connect). |
| **SaMD** | Software as a medical device: software whose purpose is itself medical, and regulated as a device. |
| **GxP / CSV** | Good practice rules (clinical, manufacturing, lab) and computer system validation: documented proof that a system does what it should (IQ, OQ, PQ). |
| **21 CFR Part 11** | FDA rules for electronic records and signatures: audit trails, access control, signature integrity. |
| **IEC 62304 / ISO 14971** | Medical-device software lifecycle standard / risk management for medical devices. |
| **Break-the-glass** | Emergency access to a record the user would not normally see, allowed but heavily audited. |

### 7.2 Typical flows

```
Registration/ADT: Patient registered -> MPI match/merge -> Encounter opened -> ADT messages to downstream systems
Orders and results: Clinician order -> Lab/Radiology -> Result (ORU / FHIR Observation) -> EHR -> Clinician alert if critical
Medication: Prescribe -> Clinical decision support (allergy, interaction, dose checks) -> Pharmacy -> Administration record
Billing: Encounter + codes (ICD-10/CPT) -> Claim -> Payer adjudication -> Remittance
```

### 7.3 Top risks

| Risk | Why it happens |
|---|---|
| **Patient safety** | Wrong patient, wrong dose, wrong unit, a missed critical result or a missed allergy. These outrank every other risk. |
| **Patient matching** | Duplicate or merged records: two people combined, or one person split in two, from spelling, dates of birth, names and addresses. |
| **Privacy breach** | Over-broad access, unmasked test data, PHI in logs or screenshots, or data sent to the wrong system. |
| **Interoperability variance** | Two systems both say "HL7 v2" or "FHIR" but use different fields, optional elements and local codes. |
| **Terminology mapping** | A local code mapped to the wrong standard code; a unit or reference range mismatch. |
| **Clinical rules** | Interaction and dose-checking rules that fire too often (alert fatigue) or not at all. |
| **Availability** | Downtime of clinical systems has patient impact; failover and "downtime procedures" must work. |
| **Auditability** | Regulated records need who, what, when and why, and records must not be silently altered. |
| **Device and lab integration** | Instruments and monitors send data in vendor formats, with timing and unit quirks. |
| **Migration** | Moving decades of records between EHRs without losing meaning (history, attachments, problem lists). |

### 7.4 Test scenarios worth having

**Patient identity**
- Exact, near and ambiguous matches: spelling variants, swapped first and last names, missing date of birth, twins, a shared address. Ambiguous cases go to review, not auto-merge.
- Merge and unmerge: downstream systems receive the right ADT messages and nothing is lost or attached to the wrong person.

**Clinical data**
- Results with units and reference ranges, including unit conversion (for example mg/dL to mmol/L), and **critical value** alerts that reach the right clinician within the agreed time.
- Order-to-result round trip: the result attaches to the correct patient, order and encounter, even when messages arrive late or out of order.
- Medication checks: allergy, interaction, duplicate therapy and dose limits by age and weight, with the severity levels the clinical team defined.

**Interoperability**
- HL7 v2 and FHIR messages validated against the profile, the required fields and the code sets, **including malformed and unexpected messages** that real senders produce.
- Round trip through the interface engine with transformation rules, and behaviour on rejected or duplicate messages (acknowledgements and retries).
- FHIR APIs: resource validation against profiles, search parameters, paging, versioning, and OAuth scopes (SMART on FHIR).

**Privacy and access**
- Role-based access: a nurse, a billing clerk and a researcher each see only what policy allows ("minimum necessary").
- Consent: data marked as restricted is hidden or blocked wherever it is shown or shared.
- Break-the-glass is allowed, reason-prompted and audited, and a review report lists it.
- Every access and change is in the audit trail with user, time and action; the trail cannot be edited.

**Regulated validation**
- A requirements-to-tests **traceability matrix**, with test evidence (inputs, outputs, who ran it, when, and approval) kept in a form an auditor can read.
- Change control: a risk-based decision on how much to re-test after each change.

**Non-functional**
- Availability and failover rehearsals, performance at clinic start-of-day peaks, and offline or downtime procedures.
- Security: encryption in transit and at rest, session timeouts and penetration tests.

### 7.5 Test data and environments

- Use **synthetic patients** (generators such as Synthea produce realistic records) or properly **de-identified** data. De-identification must meet the rule you operate under (in the US, HIPAA Safe Harbor or Expert Determination). Do not copy production data to test.
- Keep named scenario patients: twins, a patient with many allergies, a pediatric dose case, a deceased patient, a restricted-consent patient.
- Use an interface engine or a mock to simulate the lab, pharmacy, radiology and device systems, and send **bad** messages on purpose.
- Keep test records visibly marked so they cannot be confused with real patients.

### 7.6 Example: lab units and critical values

```java
@ParameterizedTest(name = "{0}")
@CsvSource(delimiter = '|', textBlock = """
    # case                    | test        | value | unit   | expectedFlag
    potassium normal          | POTASSIUM   | 4.2   | mmol/L | NORMAL
    potassium critical high   | POTASSIUM   | 6.8   | mmol/L | CRITICAL_HIGH
    glucose normal in mg/dL   | GLUCOSE     | 90    | mg/dL  | NORMAL
    glucose same in mmol/L    | GLUCOSE     | 5.0   | mmol/L | NORMAL
    glucose critical low      | GLUCOSE     | 38    | mg/dL  | CRITICAL_LOW
    """)
void resultFlagDoesNotDependOnTheUnitUsed(String name, String test, BigDecimal value, String unit, String expectedFlag) {
    Observation obs = Observation.of(test, value, unit);
    assertThat(flagger.flag(obs).name()).isEqualTo(expectedFlag);
}

@Test
void unitConversionRoundTrips() {
    BigDecimal mgdl = Units.convert(new BigDecimal("5.5"), "mmol/L", "mg/dL", "GLUCOSE");   // factor about 18.016
    assertThat(mgdl).isCloseTo(new BigDecimal("99.1"), within(new BigDecimal("0.1")));
}
```

The reference ranges and critical limits above are illustrative. The clinical team owns the real values, and the test data should come from them.

### 7.7 Example: access control, break-the-glass and audit

```java
@Test
void restrictedRecordRequiresBreakTheGlassAndIsAudited() {
    Patient p = patients.createRestricted();

    assertThat(api.as("nurse-unrelated-unit").getPatient(p.id())).hasStatus(403);

    Response r = api.as("nurse-unrelated-unit").breakTheGlass(p.id(), "Emergency admission, unconscious patient");
    assertThat(r).hasStatus(200);

    AuditEntry entry = audit.latestFor(p.id());
    assertThat(entry.user()).isEqualTo("nurse-unrelated-unit");
    assertThat(entry.action()).isEqualTo("BREAK_THE_GLASS_READ");
    assertThat(entry.reason()).contains("Emergency admission");
    assertThat(audit.tryModify(entry.id())).isEqualTo(Result.DENIED);      // the trail is append-only
    assertThat(reports.breakTheGlassReview()).anyMatch(e -> e.patientId().equals(p.id()));
}
```

---

## 8. Insurance

### 8.1 Vocabulary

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

### 8.2 Lifecycles

```
Policy:  Quote -> Underwrite (rules / referral) -> Bind -> Issue (documents) -> In force
         -> Endorsements (mid-term changes) -> Renewal (new term, new rates)
         -> Cancellation (insured or insurer) -> Reinstatement or Lapse

Claim:   FNOL -> Triage -> Coverage verification (as of date of loss) -> Investigation / fraud screening
         -> Reserve -> Adjudication -> Payment(s) -> Subrogation / recovery -> Close (may reopen)
```

Both lifecycles can last **years**, and the rules that apply depend on **dates**: the policy effective date, the transaction date and the date of loss.

### 8.3 Top risks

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

### 8.4 Test scenarios worth having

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
- Cancellation: pro-rata vs short-rate, minimum earned premium, effective date versus request date, refund amount and taxes (see 8.6).
- Bulk renewal: a batch run on a controlled population, with rate change and notices, and a restart after failure.

**Claims**
- Coverage as of the date of loss: policy in force, lapsed, endorsed after the loss, reinstated with a gap.
- Payment calculation: deductible, limit and sub-limit order, multiple coverages, partial payments, and the reserve updating on each step (see 8.7).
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

### 8.5 Test strategy

| Layer | Approach |
|---|---|
| **Rating and rules** | Table-driven tests on the rating and rules engines, with versioned tables and a controllable clock. The cheapest place to find the costliest defects. |
| **Configuration testing** | Package platforms are configured more than coded, so test the configuration: products, forms, rules and rate tables, per jurisdiction and per version. |
| **Transaction flows** | End-to-end through policy admin, billing, documents and the ledger, driven by APIs where possible. |
| **Time travel** | Move the system date to test endorsements, renewals, lapses and claims across policy periods without waiting. |
| **Contract and stubs** | Third-party data providers, payment and document services behind contracts and stubs. |
| **Comparison** | Parallel runs and golden files to protect against change in rates and rules. |
| **Reconciliation** | Premium, claims and commission totals between systems. |

### 8.6 Example: cancellation refund, pro-rata and short-rate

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

### 8.7 Example: claim payment as of the date of loss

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

---

## 9. Cross-Domain Themes

| Theme | Travel | Fintech | Banking | E-commerce | Telecom | Healthcare | Insurance |
|---|---|---|---|---|---|---|---|
| **Money correctness** | Fares, taxes, ROE, refunds | Minor units, rounding, FX, fees | Balances, interest, fees, value dates | Promotions, tax, partial refunds | Rating, proration, bundles, rounding of usage | Claims, coding and remittance amounts | Premium, rating, refunds, claim payment order |
| **Idempotency** | Duplicate PNR on retry | Duplicate charge on retry | Duplicate posting on batch rerun | Duplicate order on double click | Duplicate CDR, duplicate provisioning | Duplicate messages, duplicate orders | Duplicate payment, duplicate transaction |
| **State machines** | Booking, ticket, refund | Payment, dispute | Account, payment, loan | Order, shipment, return | Order, subscriber, service | Encounter, order, claim | Policy, endorsement, claim |
| **Third-party systems** | GDS, airlines, hotels | PSPs, acquirers, schemes | Rails, mainframe, credit bureaus | Payment, tax, shipping, sellers | Vendor BSS/OSS, network elements | Labs, pharmacy, devices, payers | Data providers, reinsurers, brokers |
| **Async and eventual consistency** | Supplier callbacks, schedule changes | Webhooks | Batch, file exchange | Stock sync, carrier tracking | Mediation, late roaming files | HL7 messages, results arriving late | Batch renewals, document generation |
| **Time** | Time zones, TTL, DST | Auth expiry, settlement timing | Cut-offs, calendars, accrual | Promotion windows, reservation expiry | Bill cycles, proration, late usage | Result timestamps, time zones, downtime | Effective date vs transaction date vs date of loss |
| **Compliance** | Passenger data, consumer refund rules | PCI-DSS, PSD2/SCA | KYC/AML, audit, SOX-style controls | Consumer law, tax, privacy | Emergency calls, retention, porting, privacy | HIPAA/GDPR, GxP, Part 11, device standards | Rate filings, solvency, consumer rules per jurisdiction |
| **Reconciliation** | Supplier invoices, BSP | PSP settlement reports | Nostro/vostro, statements, ledger vs core | Payment vs order vs shipment, seller payouts | Network vs mediation vs billing vs ledger | Orders vs results vs claims | Premium and claims vs ledger, bordereaux |
| **Test environment pain** | Weak sandboxes | Sandbox lacks failure modes | Scarce shared environments | Production-like catalog and traffic | Costly vendor stack, lab network | Vendor EHR sandboxes, no real PHI | Configured package platforms, long-lived data |
| **Peak load** | Search spikes, holiday sales | Sales events, month end | Salary day, month end, EOD window | Flash sales, Black Friday | Bill runs, events, network incidents | Clinic start of day, outage recovery | Renewal batches, campaigns, aggregators |

**What transfers directly:** your travel experience with idempotency, reconciliation, refunds, supplier unreliability and state machines is the same skill set fintech and banking ask for. Use travel examples when answering fintech or banking questions and name the parallel explicitly. E-commerce is the closest relative of travel (carts, inventory, promotions, partial refunds), and telecom is the closest relative of banking (rating and billing over time, batch, reconciliation). Insurance shares the dated, long-lived contract logic of banking, and healthcare shares its audit and privacy obligations; healthcare is the one domain where the top risk is physical safety.

---

## 10. Domain Interview Questions with Model Answers

### 10.1 How would you test a booking flow that depends on several unreliable suppliers?
**Model answer:** I split it by layer. Contract tests pin each supplier's API shape, so a change fails in CI and not in production. Service virtualization simulates what the sandbox cannot produce: timeouts, duplicate responses, rare fare rules and price changes between search and book. A small curated set runs against the real sandbox to catch integration drift. The risky behaviours get explicit tests: idempotent retry so a timeout never creates a second booking, compensation when one leg of a multi-leg booking fails, and the price-change path. Production synthetic checks and reconciliation against supplier invoices catch what pre-production cannot.

### 10.2 What are the hardest things to test about flights and refunds?
**Model answer:** The combinatorics and the money. Refunds depend on fare rules, taxes that are refundable or not, partial refunds across passengers and segments, currency conversion and timing. I build a decision table from the fare rules, add replayed real supplier responses for the tricky cases, and assert on the ledger and not only the screen. Dates and time zones need their own cases: overnight flights, the date line and DST. Then I reconcile to supplier or BSP settlement files so errors that only show up in money are caught.

### 10.3 How do you make sure a customer is never charged twice?
**Model answer:** Idempotency end to end. The client sends an idempotency key; the server stores the key with the request fingerprint and the result, returns the stored result for a repeat, and rejects the same key with a different body. I test the cases that cause real double charges: double click, client retry after a timeout, a webhook delivered twice, and a retry racing the original. After an unknown outcome the system must query the PSP for the truth before retrying. A reconciliation job is the safety net, and I would alert on any duplicate in it.

### 10.4 How do you test webhooks?
**Model answer:** I treat them as at-least-once, unordered and possibly forged. Tests cover duplicates, out-of-order events (a refund before the capture), delayed delivery, unknown payment IDs, and invalid signatures, which must be rejected. The invariant is that the final state follows the lifecycle model and not the arrival order, and that the ledger has exactly one entry per real event. I use a mock PSP to send these on demand, since the sandbox can't.

### 10.5 Why not use `double` for money, and what do you use?
**Model answer:** Binary floating point cannot represent most decimal fractions exactly, so errors creep into sums and comparisons. I store money as integers in minor units, or as `BigDecimal` with an explicit scale and rounding mode, plus the currency. Currencies have different exponents (JPY 0, USD 2, KWD 3), so scale comes from the currency. I test the rounding rule the business documents (often half-even or half-up), allocation that never loses a cent, and that totals equal the sum of the parts.

### 10.6 How do you test a system you cannot call in production, such as a payment gateway?
**Model answer:** A test pyramid for the integration. Contract tests and a virtualized PSP cover the logic and failure modes: timeouts, declines, duplicate and reordered webhooks. The vendor sandbox covers a few happy-path and 3DS flows, knowing it differs from production in timing and rare errors. In production I run a tightly controlled synthetic transaction with a small amount and an immediate void or refund where the policy allows, plus monitoring on success rate, latency and decline reasons.

### 10.7 What does test strategy look like for a core banking migration?
**Model answer:** The risk is silent data change, so the strategy is comparison. First, reconcile counts, balances and key attributes between old and new for the migrated population. Second, run both systems in parallel on the same inputs and diff the outputs daily, including interest and fees. Third, rehearse the cut-over end to end with the actual runbook, including rollback. Fourth, rely on a controllable clock to test month end, year end and leap days without waiting. Evidence for each step is kept for audit.

### 10.8 How do you test batch and end-of-day processing?
**Model answer:** I treat the batch as a product. Cases: normal run, empty input, malformed record, failure halfway and **restart without double posting** (idempotent by design), dependencies between jobs, and volume inside the processing window. I check results with invariants, for example that total debits equal total credits and that a rerun produces no new postings. The clock is controllable so I can run several business days in minutes, including weekends and holidays.

### 10.9 How do you test interest and fee calculations?
**Model answer:** I start from the documented formula and write table-driven tests per day-count convention (Actual/360, Actual/365, 30/360), covering leap years, month ends and rate changes mid-period. I compare against an independent reference calculation, such as a separate implementation or a spreadsheet the business trusts. Rounding gets its own tests since a one-cent difference per account becomes a real amount over millions of accounts.

### 10.10 What compliance concerns affect how you test?
**Model answer:** Three groups. Data: customer and card data must not reach test environments unmasked, and PAN or CVV must never appear in logs or fixtures. Control: maker-checker, access control and audit trails are testable features, and I test that they work. Evidence: regulated domains need traceable results, so requirement to test to result is kept in a form an auditor can read. Screening (KYC/AML, sanctions) needs tests for hits, near matches and clean names, since a missed hit is a legal problem.

### 10.11 How would you test promotions and coupons?
**Model answer:** As a pricing engine, not as UI. I get the business to write down the rules that are usually implicit: eligibility, minimum spend, per-customer limits, stacking, exclusions and the **order of application** (percent before or after amount-off). Then I turn them into a decision table and run it as table-driven tests on the engine, so there are hundreds of cases at unit speed. API tests check that cart, order confirmation and invoice show the same total. Edge cases: expired or not-yet-active codes in the right time zone, a coupon reused concurrently, the total never going below zero, and refunds that reverse the discount proportionally.

### 10.12 How do you prevent and test for overselling?
**Model answer:** Overselling is a concurrency and consistency problem. The design needs an atomic reservation (a conditional update or a reservation service), expiry for abandoned carts, and release when payment fails. I test the last-item race with many concurrent buyers released at once and assert that exactly one succeeds and stock never goes negative. I also test reservation expiry, stock-sync delay between the storefront, OMS and warehouse, and multi-warehouse allocation. Monitoring of oversold orders in production is the backstop.

### 10.13 How would you prepare an e-commerce site for Black Friday?
**Model answer:** Start from the business forecast and turn it into load profiles: browse-heavy, search-heavy and a smaller checkout spike. Load-test each, with realistic cache behaviour, and find the first bottleneck, which is usually a database, a cache stampede or a slow third party (tax, payment, shipping). Verify degradation: checkout must keep working when recommendations or reviews are slow. Add a waiting room, rate limits and bot protection. Run a game day with failure injection (a payment provider slowing down, a node lost), freeze risky changes, and agree on monitoring dashboards, alert thresholds and a rollback plan with the people on call.

### 10.14 How do you test search relevance?
**Model answer:** With a **golden query set**: real queries from analytics, each with expected results or at least expected top positions, covering synonyms, typos, plurals, brand and model searches, and zero-result cases. I run it on every index, ranking or synonym change and track a metric such as precision at N, so regressions show up as numbers. Freshness is tested separately: a new product, a price change and an out-of-stock item must appear in the agreed time. Facets, sorting and pagination get functional tests (no duplicates or gaps between pages).

### 10.15 A customer was refunded the wrong amount on a partially returned order. How do you test to prevent it?
**Model answer:** The refund must reverse exactly what was charged for the returned items: item price, the share of any order-level discount, tax and shipping rules. I build a decision table over multi-item orders with item-level and order-level promotions, tax-inclusive and exclusive prices, partial and multiple returns, and assert on the ledger entries and not only on the screen. Rounding is checked so that the refunds across all partial returns add up to the original charge and never exceed it.

### 10.16 How would you test a telecom billing system?
**Model answer:** I separate the logic from the pipeline. The rating and billing logic gets table-driven tests with controlled usage records and a controllable clock: tiers, free units, rollover, expiry, time-of-day, roaming and rounding. Proration for mid-cycle changes gets its own cases. The pipeline is tested with synthetic subscribers in named states and a CDR generator: duplicates, late records, malformed records, and reconciliation of counts and amounts from network to mediation to rating to invoice. Bill runs are tested for idempotency, restart after a mid-run failure, and finishing inside the window at production volume. Finally I regression-test by diffing the output of the new release against the old on the same inputs.

### 10.17 What is revenue assurance, and how does testing relate to it?
**Model answer:** Revenue assurance finds leakage: usage that is not billed, billed at the wrong rate, or billed twice. Testing and revenue assurance share the same tools: reconciliation between layers and independent recalculation. I would build automated reconciliation checks that run both in test and in production, comparing record counts and amounts between the network, mediation, rating and billing, with alerts on any gap above a threshold. Tests that fail when a record disappears silently are the pre-production version of the same control.

### 10.18 How do you test a multi-system order-to-activate flow?
**Model answer:** The risk is the hand-offs. I map the order decomposition and the dependency between steps (billing, network, SIM or eSIM, CRM). Then I fail each step in turn and check the outcome: compensation or rollback, a clear fallout queue for manual repair, no billing without service and no service without billing. Retries must be idempotent. I test the state of each system after every failure, since the defect is usually that systems disagree. End to end, I use test SIMs and a lab network where possible, and contract tests on the interfaces between vendor systems.

### 10.19 How do you test real-time charging, such as a prepaid balance?
**Model answer:** Cases around the balance: quota reservation per session, running out mid-call or mid-session, top-up during a session, concurrent sessions on one balance, and the rule for a negative balance. Then performance: transactions per second, latency percentiles and behaviour on node failure, since this path blocks the customer's service. Correctness under concurrency is checked with an invariant: initial balance minus charged amounts equals the final balance, whatever the interleaving. Emergency calls must never be blocked by a charging failure.

### 10.20 How do you get realistic test data and environments in telecom?
**Model answer:** Synthetic, not copied: named subscriber profiles in each state (prepaid, postpaid, suspended, roaming, ported-in, eSIM) and a CDR generator for edge cases, so tests are reproducible and free of personal data. For the network side I use simulators and traffic generators, test SIMs on a lab network, and virtualized interfaces for vendor systems that are expensive to replicate. A controllable clock lets me run several billing cycles in minutes. Environment cost and availability are part of the strategy, so I decide which tests need the full vendor stack and keep the rest on simulators.

### 10.21 How would you test a patient-matching (MPI) feature?
**Model answer:** Wrong matches are patient-safety defects in both directions: merging two people, or splitting one. I build a labelled set of pairs with known ground truth: spelling variants, swapped names, missing dates of birth, twins, shared addresses, transliteration and typos. I measure false merges and false splits, and require ambiguous cases to go to human review and not auto-merge. I test merge and unmerge too: downstream systems get the right messages and no data stays attached to the wrong person. Test data is synthetic.

### 10.22 How do you test HL7 or FHIR integrations?
**Model answer:** At the message level and the behaviour level. I validate messages against the profile and the required code sets, and I send what real senders actually produce: optional fields missing, local codes, duplicate or out-of-order messages, and malformed segments. Through the interface engine I check transformations, acknowledgements, retries and dead-letter handling. For FHIR APIs I validate resources against profiles, test search, paging and versioning, and check OAuth scopes. The key point is that "supports HL7" or "supports FHIR" does not mean two systems interoperate, so each connection needs its own tests.

### 10.23 What changes when you test software in a regulated clinical environment (GxP, Part 11, medical device)?
**Model answer:** Testing produces evidence. I tie each requirement to tests through a traceability matrix, keep results an auditor can read (inputs, outputs, who ran it, when, approval), and follow change control with a risk-based decision about how much to re-test. Features like audit trails, access control and electronic signatures are requirements, and I test them as such. For device software, the lifecycle (IEC 62304) and risk management (ISO 14971) drive how deep testing goes: higher patient risk means more rigour. I would still automate, but the automation has to be validated and its output kept as records.

### 10.24 How do you test privacy and access control in a healthcare system?
**Model answer:** I test the policy, not just the login. Role-based cases show that a nurse, a billing clerk and a researcher see only what they should (minimum necessary). Consent and restricted records are hidden everywhere they could appear: search, exports, APIs and reports. Break-the-glass is allowed but needs a reason, and it is audited and reviewed. The audit trail is append-only and complete. I also check logs, error messages, screenshots and test data for PHI, and use synthetic or properly de-identified data.

### 10.25 How would you test clinical decision support, such as drug interaction alerts?
**Model answer:** The clinical team owns the rules, so I ask for them in a form I can turn into a decision table, with severity levels. I test positive and negative cases, age and weight dose limits, allergy and duplicate therapy, and the boundaries of each threshold. I also test **alert fatigue**: how many alerts fire for a normal prescription set, since an over-firing rule gets ignored. Rule changes need regression, because a small edit can silence an important alert. I would involve a clinician in reviewing the test cases and the results.

### 10.26 How do you test insurance premium calculations?
**Model answer:** As a rating engine under a controlled date. I build decision tables over the rating factors and compare against an independent reference calculation, such as a spreadsheet the actuaries trust. Rate tables are versioned, so I test quotes before and after a rate change and at renewal, and for each jurisdiction. Rounding and the order of surcharges and discounts get explicit cases. Regulated rates make a wrong premium a compliance issue, so I also add a parallel-rating regression: the same quotes on the old and new version, diffed to the cent.

### 10.27 How do you test an insurance claim flow?
**Model answer:** Coverage is judged as of the date of loss, so the first tests are about dates: in force, lapsed, endorsed after the loss, reinstated with a gap. Then payment calculation: deductible, limits and sub-limits in the order the policy specifies, multiple coverages, and partial payments, with reserves updating at each step. I add fraud screening paths, duplicate detection, subrogation postings and a reopened claim. Documents and letters are checked for data, version and deadlines, and payments are reconciled to the ledger.

### 10.28 How do you test long-lived policies where the behaviour depends on dates?
**Model answer:** With **time travel**: a controllable system date, so I can test endorsements, renewals, lapses and claims across policy periods in minutes. I separate three dates in every test, the policy effective date, the transaction date and the date of loss, because most defects are from mixing them up. I cover term boundaries, leap years, time zones, backdated and future-dated changes, and rate versions in force on each date. Batch jobs such as bulk renewals run on a controlled population with restart tests.

### 10.29 How would you test an insurance platform migration?
**Model answer:** In-force policies and open claims carry promises, so the test is that nothing changes. I reconcile counts and key attributes (coverage, premium, dates, limits, history). I run **parallel rating** on the same quotes and compare to the cent, and run the same transactions in both systems for a period and diff the results. I rehearse the cut-over with the real runbook including rollback, test documents and letters for each form version, and reconcile premium, claims and commission totals in the general ledger. Evidence is kept for audit.

### 10.30 How do you test a package platform that is mostly configuration (such as a policy or claims suite)?
**Model answer:** The risk lives in the configuration, so I test products, rate tables, forms and rules as artifacts, per jurisdiction and per version, with table-driven tests on the rating and rules layers and API-level end-to-end flows on top. UI tests are few. Configuration changes go through the same CI pipeline as code, with regression suites chosen by the area changed. I keep a jurisdiction matrix so a change to one state is checked against the others it could affect, and I track upgrade risk, since vendor upgrades can change behaviour in configured areas.

### 10.31 What is the same, and what differs, between testing travel, fintech and banking?
**Model answer:** The shared core is money correctness, idempotency, state machines, third-party integration, reconciliation and time. What differs is the dominant risk. Travel: unreliable suppliers and complex pricing rules. Fintech: duplicate or lost money movements in an asynchronous world, and security standards like PCI. Banking: correctness over time (interest, cut-offs, batch), legacy integration, audit and regulation. So the tooling is similar, but the emphasis shifts: virtualization and contract testing for travel, idempotency and webhook handling for fintech, clock control, batch and reconciliation for banking.

### 10.32 You join a company in a domain you don't know. What do you do in the first 30 days?
**Model answer:** See [section 1](#1-how-to-approach-an-unfamiliar-domain). In short: learn the glossary, draw the lifecycle as a state machine, find where money and compliance risk sit, map integrations and what their sandboxes miss, collect the incident history from support and finance, then turn that into a ranked risk list and a strategy. I share the draft with domain experts early and let them correct it, since that also builds trust.

---

### Practice prompts (answer aloud)
1. Design the test strategy for a flight exchange feature with add-collect and residual value.
2. A customer was charged once but the booking shows unpaid. Walk through how you investigate and what test would have caught it.
3. Design the invariants you would check after a nightly batch on a ledger.
4. How would you load-test salary day for a retail bank, and what would you measure?
5. Propose a reconciliation job and its alerting for PSP settlement files.
6. Pick one domain and list its five most expensive past-incident types, then the tests that would prevent each.
