# SDET Domain: Travel and Booking

*Last updated: 2026-12-25.*

> Supplier-dependent bookings, fares and refunds: GDS/NDC, the PNR lifecycle, supplier testing, state machines and idempotency. Part of the [SDET Domain Playbook](SDET_Domain_Playbook.md), which has the method for approaching an unfamiliar domain and the cross-domain comparison. Related domains: [Fintech and Payments](SDET_Domain_Fintech.md), [E-commerce and Retail](SDET_Domain_Ecommerce.md). General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [Vocabulary](#1-vocabulary)
2. [The booking lifecycle](#2-the-booking-lifecycle)
3. [Top risks and why they happen](#3-top-risks-and-why-they-happen)
4. [Test scenarios worth having](#4-test-scenarios-worth-having)
5. [Test strategy for supplier-heavy systems](#5-test-strategy-for-supplier-heavy-systems)
6. [Example: a booking state machine test](#6-example-a-booking-state-machine-test)
7. [Example: idempotent booking on retry](#7-example-idempotent-booking-on-retry)
8. [Case study: flight booking through a GDS and an NDC supplier](#8-case-study-flight-booking-through-a-gds-and-an-ndc-supplier)
9. [Interview Questions with Answers](#9-interview-questions-with-answers)

---

## 1. Vocabulary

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
| **Ancillary** | An extra sold with a flight: bag, seat, meal, lounge, insurance. |
| **EMD** | Electronic Miscellaneous Document: the accountable document for many ancillaries and fees, associated with a ticket (EMD-A) or standalone (EMD-S). |
| **Codeshare / interline** | One airline sells a flight another operates under its own flight number / one journey and ticket across different airlines. |

## 2. The booking lifecycle

```
Search -> Shop/Price -> Select -> Book (PNR created) -> Payment (auth)
   -> Ticket issued (capture) -> Post-sale: change / exchange / refund / void
   -> Fulfilment (check-in, travel) -> Settlement (BSP, supplier invoice, reconciliation)
```

Typical PNR/booking states: `Created -> Held -> Ticketed -> Changed -> Cancelled / Refunded / Voided`. Some cases need extra states, such as `Schedule-changed` and `Partially refunded`.

## 3. Top risks and why they happen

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

## 4. Test scenarios worth having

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
- Accessibility: in the EU, parts of passenger transport e-services (websites, apps, e-tickets) fall under the European Accessibility Act, applying since 28 June 2025; check the scope. See [accessibility testing](SDET_NonFunctional_Testing.md#3-accessibility-testing).

**Ancillaries and EMDs**
- Add a bag or seat at booking and after ticketing; the price, the EMD and the ledger entry agree.
- After an exchange, aircraft change or schedule change, the paid seat or bag is carried over, reissued or refunded, never silently lost.
- Refund the ticket only, the ancillary only, and both; each follows its own rule.

**Codeshare and interline**
- The customer sees the **operating** carrier; baggage rules, check-in and notifications name the right airline.
- The two airlines have different record locators; store and show both.
- A change or cancellation by one carrier updates the whole journey, including connections that are now too short.

**Splitting a PNR**
- One passenger of several changes or cancels: the booking splits, both records keep the right tickets, ancillaries, contacts and payment shares, and the totals still add up.
- Retry and failure halfway through a split leave no passenger in both records or in neither.

**Hotels and packages**
- Check-in and check-out in the property's time zone, cancellation deadlines, no-show fees, pay now vs pay at property, and price per night vs total with local taxes.
- Package (flight plus hotel): one part fails or is changed by the supplier; test compensation, the refund split and what consumer law requires for packages in that market.

**Money and reconciliation**
- Every ticket, refund and exchange appears once in the ledger with the right amount and currency.
- Supplier invoice or BSP settlement file reconciles to internal records; mismatches are reported, not silently dropped.

## 5. Test strategy for supplier-heavy systems

| Layer | Approach |
|---|---|
| **Contract tests** | Pact or schema checks against each supplier API. Catches shape changes before production. See [contract testing with Pact](SDET_Framework_Design.md#7-contract-testing-with-pact). |
| **Service virtualization** | Record or mock supplier responses so you can simulate errors, slowness and rare fare rules that the sandbox cannot produce. |
| **Supplier sandbox** | A small, curated set of tests only. Sandboxes are slow, flaky, rate-limited and inconsistent with production, so do not put the whole suite on them. |
| **Golden-file / replay tests** | Save real (masked) supplier responses for tricky cases (multi-segment refunds, tax breakdowns) and replay them against your pricing and refund logic. |
| **Production synthetic checks** | Search-only and booking-with-void checks, with a tiny controlled spend, to detect supplier drift. See shift-right in [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md). |
| **Load** | Search is the hot path: many searches per booking, heavy fan-out to suppliers, caching and rate limits. Load-test search and caching separately from booking. |

## 6. Example: a booking state machine test

Model the allowed transitions explicitly and test both the allowed and the forbidden ones.

```java
enum State { CREATED, HELD, TICKETED, CHANGED, FAILED, EXPIRED, CANCELLED, VOIDED, REFUNDED }

static final Map<State, Set<State>> ALLOWED = Map.of(
    State.CREATED,   Set.of(State.HELD, State.FAILED),
    State.HELD,      Set.of(State.TICKETED, State.EXPIRED, State.CANCELLED),
    State.TICKETED,  Set.of(State.CHANGED, State.VOIDED, State.REFUNDED),
    State.CHANGED,   Set.of(State.TICKETED),
    State.FAILED,    Set.of(),
    State.EXPIRED,   Set.of(),
    State.CANCELLED, Set.of(),
    State.VOIDED,    Set.of(),
    State.REFUNDED,  Set.of());

static Stream<Arguments> allStatePairs() {
    return Arrays.stream(State.values())
        .flatMap(from -> Arrays.stream(State.values()).map(to -> Arguments.of(from, to)));
}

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

## 7. Example: idempotent booking on retry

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

## 8. Case study: flight booking through a GDS and an NDC supplier

> A **composite reference architecture** built from common industry patterns, not any one company's system. Names and numbers are illustrative.

### 8.1 Context

An online travel agency sells flights from two sources: a GDS (PNR-based) and an airline NDC API (order-based). It must price live, book, take payment, issue tickets, and handle exchanges and refunds. Money moves to the customer's card, from the agency to the airline through BSP settlement, and back on refunds. Supplier calls are slow (1–5 s), rate-limited and sometimes wrong.

### 8.2 Architecture

```mermaid
flowchart TD
    Web["Web and mobile apps"] --> GW["API gateway"]
    GW --> Shop["Search and pricing service"]
    GW --> Book["Booking service"]
    GW --> Pay["Payment service"]
    Shop --> Cache[("Fare cache")]
    Shop --> GDS["GDS"]
    Shop --> NDC["Airline NDC API"]
    Book --> GDS
    Book --> NDC
    Book --> DB[("Booking DB")]
    Book --> Bus{{"Event bus"}}
    Pay --> PSP["Payment gateway"]
    Bus --> Tkt["Ticketing worker"]
    Tkt --> GDS
    Bus --> Notify["Email and notifications"]
    Bus --> Fin["Finance and BSP reconciliation"]
```

### 8.3 End-to-end flow

```mermaid
sequenceDiagram
    participant C as Customer
    participant B as Booking service
    participant S as Supplier
    participant P as Payment
    participant T as Ticketing
    participant F as Finance
    C->>B: Select priced offer
    B->>S: Re-price and create PNR
    S-->>B: PNR held with time limit
    B->>P: Authorize card
    P-->>B: Authorized
    B->>T: Issue ticket
    T->>S: Ticket request
    S-->>T: Ticket numbers
    T-->>B: Ticketed
    B->>P: Capture
    B-->>C: Confirmation
    B->>F: Booking event
    F->>F: Reconcile with BSP report later
```

| Step | State change | What can go wrong |
|---|---|---|
| Re-price | Offer to priced booking | Fare changed since search; the cached price is stale |
| Create PNR | `Created`, then `Held` | Supplier creates the PNR but the response is lost, so a retry duplicates it |
| Authorize | Payment `Authorized` | Authorization expires before ticketing finishes |
| Ticket | `Held` to `Ticketed` | Ticketing fails after the card is authorized, leaving a held PNR with a time limit running |
| Capture | Payment `Captured` | Captured for an amount that differs from the ticketed fare and taxes |
| Reconcile | Booking to `Settled` | Supplier invoice differs from the booking record (taxes, ROE, exchange fees) |

### 8.4 Test map

| Layer | What it proves | How |
|---|---|---|
| Unit | Fare and tax arithmetic, rounding, ROE, state transitions | Table-driven tests; every `(from, to)` pair of the state machine |
| Contract | Our requests and mappings match the supplier schema | Consumer-driven contracts against recorded supplier responses |
| Component | Booking service handles supplier failures | Supplier virtualization (a stub that can time out, double-respond, change price) |
| Integration | Booking, payment and events work together | Real DB and bus in containers, stubbed suppliers and PSP |
| E2E | The happy path and 3–5 critical journeys | Real UI or API against supplier sandboxes |
| Production | The system stays correct | Reconciliation job, synthetic bookings, alerts on held-PNR age |

Not tested end to end: every fare rule combination (covered at the unit level) and supplier internals.

### 8.5 A traced end-to-end test

1. Stub the supplier: price rises by 12.00 between search and book; the first create-PNR response is dropped.
2. Book with idempotency key `K1`; the client times out and retries with `K1`.
3. Assert: exactly one PNR at the supplier; the customer sees the new price and must confirm it; one authorization at the PSP.
4. Make ticketing fail once, then succeed. Assert the booking stays `Held`, then becomes `Ticketed`, and capture happens once.
5. Assert the booking event reaches finance, and the reconciliation job reports zero differences.

### 8.6 Lessons

- The expensive bugs sit **between** systems: the lost response, the stale price, the expiring authorization.
- Weak supplier sandboxes mean you must build your own supplier simulator with failure modes.
- Add a metric for "held PNRs older than the time limit"; it detects ticketing failures that no test caught.

### 8.7 Inside the booking service

> The service that carries the most risk in this design, opened up one level (C4 level 3). Names are illustrative.

#### Internals

```mermaid
flowchart TD
    API["REST API and validation"] --> Idem["Idempotency guard"]
    Idem --> Orch["Booking orchestrator"]
    Orch --> SM["Booking state machine"]
    Orch --> Sup["Supplier adapter"]
    Orch --> PayC["Payment client"]
    Sup --> GDS["GDS"]
    Sup --> NDC["Airline NDC API"]
    PayC --> PSP["Payment service"]
    SM --> Repo["Repository"]
    Repo --> DB[("Booking DB")]
    SM --> Out["Outbox"]
    Out --> Bus{{"Event bus"}}
    Timer["Time limit watcher"] --> SM
```

#### Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> Held : supplier created PNR
    Created --> Failed : supplier rejected
    Held --> Ticketed : ticket issued
    Held --> Expired : time limit passed
    Held --> Cancelled : cancelled before ticketing
    Ticketed --> Changed : exchange
    Changed --> Ticketed : new ticket issued
    Ticketed --> Voided : cancelled same day
    Ticketed --> Refunded : refund processed
    Expired --> [*]
    Cancelled --> [*]
    Failed --> [*]
    Voided --> [*]
    Refunded --> [*]
```

Any transition not drawn above must be rejected. The state machine test generates every `(from, to)` pair.

#### Contracts and data ownership

| Item | Owner or interface | Test |
|---|---|---|
| Booking record, state history | Booking service (its own DB) | Repository tests with real DB in a container |
| PNR, ticket numbers | Supplier (source of truth) | Contract tests against recorded supplier responses |
| Authorization and capture | Payment service | Consumer-driven contract on the payment API |
| `BookingTicketed`, `BookingRefunded` events | Published through the outbox | Schema test; consumer contract with finance |

#### Failure path

```mermaid
sequenceDiagram
    participant C as Client
    participant B as Booking service
    participant S as Supplier
    C->>B: Book with key K1
    B->>S: Create PNR
    S-->>B: PNR created but response lost
    B-->>C: Timeout
    C->>B: Retry with key K1
    B->>B: Idempotency guard finds K1 in progress
    B->>S: Retrieve PNR by reference
    S-->>B: Existing PNR
    B-->>C: Same booking id
```

#### Where the tests attach

- **Idempotency guard:** retry tests with a supplier stub that loses responses.
- **State machine:** exhaustive transition test plus the time limit watcher on a controllable clock.
- **Supplier adapter:** contract tests and failure injection (timeout, double response, price change).
- **Outbox:** crash between the DB write and the publish; every state change must still produce its event. An event can be sent twice, so consumers deduplicate by event id.

## 9. Interview Questions with Answers

### Q1. How would you test a booking flow that depends on several unreliable suppliers?

**Answer:** I split it by layer. Contract tests pin each supplier's API shape, so a change fails in CI and not in production. Service virtualization simulates what the sandbox cannot produce: timeouts, duplicate responses, rare fare rules and price changes between search and book. A small curated set runs against the real sandbox to catch integration drift. The risky behaviours get explicit tests: idempotent retry so a timeout never creates a second booking, compensation when one leg of a multi-leg booking fails, and the price-change path. Production synthetic checks and reconciliation against supplier invoices catch what pre-production cannot.

### Q2. What are the hardest things to test about flights and refunds?

**Answer:** The combinatorics and the money. Refunds depend on fare rules, taxes that are refundable or not, partial refunds across passengers and segments, currency conversion and timing. I build a decision table from the fare rules, add replayed real supplier responses for the tricky cases, and assert on the ledger and not only the screen. Dates and time zones need their own cases: overnight flights, the date line and DST. Then I reconcile to supplier or BSP settlement files so errors that only show up in money are caught.

### Q3. How do you test ancillaries such as bags and seats?

**Answer:** As items with their own lifecycle that depend on the flight. I test purchase at booking and after ticketing, that the price, the EMD and the ledger agree, and above all what happens when the flight changes: exchange, aircraft swap, cancellation. A paid seat must be carried over or refunded. Refunds of ticket and ancillary are tested separately and together, and the supplier stub produces failures where payment succeeds but the ancillary is not confirmed.

### Q4. What is special about testing codeshare and interline journeys?

**Answer:** More than one airline owns the journey. I check that the operating carrier is shown, that both record locators are kept, that baggage and check-in rules come from the right carrier, and that a change by either airline updates the whole itinerary, including a connection that becomes too short. Sandboxes rarely reproduce this well, so I rely on recorded real responses and virtualized suppliers, with a few curated live cases.

### Q5. A package booking confirms the flight but the hotel fails. How do you test it?

**Answer:** First I ask for the business rule: fail the whole package, or offer an alternative. Then I inject the hotel failure at each point (rejected, timeout, unknown outcome) and check that the flight is cancelled or held as the rule says, the payment is voided or partly refunded, the customer is told, and no supplier booking is left orphaned. The unknown outcome matters most: query the supplier before retrying or compensating. A reconciliation job catches anything that slips through.

### Practice prompts (answer aloud)

1. Design the test strategy for a flight exchange feature with add-collect and residual value.
2. A customer was charged once but the booking shows unpaid. Walk through how you investigate and what test would have caught it.
