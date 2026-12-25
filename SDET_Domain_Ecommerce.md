# SDET Domain: E-commerce and Retail

*Last updated: 2026-12-25.*

> Carts, promotions, inventory and overselling, checkout, returns, search and peak load. Part of the [SDET Domain Playbook](SDET_Domain_Playbook.md), which has the method for approaching an unfamiliar domain and the cross-domain comparison. Related domains: [Travel and Booking](SDET_Domain_Travel.md), [Fintech and Payments](SDET_Domain_Fintech.md). General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [Vocabulary](#1-vocabulary)
2. [Order lifecycle](#2-order-lifecycle)
3. [Top risks](#3-top-risks)
4. [Test scenarios worth having](#4-test-scenarios-worth-having)
5. [Test strategy](#5-test-strategy)
6. [Example: promotion stacking as a decision table](#6-example-promotion-stacking-as-a-decision-table)
7. [Example: the last-item race](#7-example-the-last-item-race)
8. [Case study: checkout, inventory and order fulfilment](#8-case-study-checkout-inventory-and-order-fulfilment)
9. [Interview Questions with Answers](#9-interview-questions-with-answers)

---

## 1. Vocabulary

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

## 2. Order lifecycle

```
Browse/Search -> Cart -> Checkout (address, shipping, tax, promo) -> Stock reserved
  -> Payment authorized/captured -> Order placed -> Routed to warehouse/seller
  -> Picked -> Packed -> Shipped (tracking) -> Delivered
  -> Return requested -> Received -> Refunded / Exchanged
```

Typical states: `Placed -> Paid -> Allocated -> Partially shipped -> Shipped -> Delivered`, with `Cancelled`, `Returned` and `Partially refunded` branches.

## 3. Top risks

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

## 4. Test scenarios worth having

**Cart and pricing**
- Cart totals recalculate on every change: quantity, variant, coupon added or removed, address change (tax and shipping), currency change.
- The price shown on the product page, the cart, the order confirmation and the invoice are identical, or a defined price-change message is shown.
- Promotion decision table (see section 6): stacking, exclusions, minimum spend, per-customer limits, date windows and time zones.
- Rounding: per-line vs per-order tax produces the documented total and refunds reverse the same amounts.

**Inventory**
- Last-item race: N concurrent buyers, exactly one succeeds, nobody is charged for an item that can't ship.
- Reservation expiry: an abandoned cart or a failed payment releases the stock.
- Multi-warehouse allocation, backorders and pre-orders, and stock sync delays between the OMS, WMS and storefront.

**Checkout and payment**
- Idempotent order creation: a double click or a retry after a timeout creates one order and one charge (see [Fintech and Payments, section 7](SDET_Domain_Fintech.md#7-example-idempotency-and-webhook-tests)).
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
- Accessibility and mobile: checkout works with a keyboard and a screen reader, and on slow mobile networks. In the EU, consumer e-commerce falls under the European Accessibility Act (applies since 28 June 2025; check scope and transition periods). See [accessibility testing](SDET_NonFunctional_Testing.md#3-accessibility-testing).

## 5. Test strategy

| Layer | Approach |
|---|---|
| **Pricing and promotion engine** | Unit and table-driven tests as pure functions. This is where most defects live, and where it is cheapest to test. |
| **API** | Cart, checkout and order APIs with controlled stock and promotion fixtures. Cover idempotency and concurrency here. |
| **Contract** | Between storefront, cart, OMS, payment, tax and shipping services. See [contract testing with Pact](SDET_Framework_Design.md#7-contract-testing-with-pact). |
| **UI end to end** | A few critical journeys only: search to purchase, guest and logged in, a return. Keep them stable and fast. |
| **Search** | Golden query set, run on every relevance or index change. |
| **Load** | Separate profiles for browse, search and checkout. Rehearse peak events well before they happen. |
| **Production** | Synthetic checkout with a test product that is excluded from reporting, and real-time monitoring of conversion, error rate and payment success during campaigns. |

## 6. Example: promotion stacking as a decision table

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

## 7. Example: the last-item race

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

## 8. Case study: checkout, inventory and order fulfilment

> A **composite reference architecture** built from common industry patterns, not any one company's system. Names and numbers are illustrative.

### 8.1 Context

An online retailer sells its own stock and marketplace sellers' stock. Peak days (a flash sale) bring 20 times normal traffic. The checkout must apply promotions, reserve stock, take payment and hand the order to a warehouse, with returns and partial refunds afterwards. Stock lives in several places: the warehouse system, the store systems and seller feeds.

### 8.2 Architecture

```mermaid
flowchart TD
    Shop["Storefront and app"] --> BFF["Backend for frontend"]
    BFF --> Cart["Cart service"]
    BFF --> Promo["Promotion engine"]
    BFF --> Inv["Inventory service"]
    BFF --> Chk["Checkout and order service"]
    Cart --> Redis[("Cart cache")]
    Inv --> IDB[("Stock and reservations")]
    Chk --> Pay["Payment service"]
    Chk --> Tax["Tax service"]
    Chk --> Bus{{"Event bus"}}
    Bus --> OMS["Order management"]
    OMS --> WMS["Warehouse system"]
    WMS --> Ship["Carrier and tracking"]
    Bus --> Ret["Returns and refunds"]
    Sellers["Seller feeds"] --> Inv
```

### 8.3 End-to-end flow

```mermaid
sequenceDiagram
    participant U as Shopper
    participant C as Checkout
    participant I as Inventory
    participant Pr as Promotions
    participant Pa as Payment
    participant O as Order management
    participant W as Warehouse
    U->>C: Place order
    C->>Pr: Price with promotions and tax
    C->>I: Reserve items with expiry
    I-->>C: Reserved
    C->>Pa: Authorize and capture
    Pa-->>C: Paid
    C->>O: Create order event
    O->>W: Release for picking
    W-->>O: Shipped with tracking
    O-->>U: Shipment email
```

| Step | State change | What can go wrong |
|---|---|---|
| Price | Cart to priced order | Promotions stack wrongly; tax or rounding differs from the cart total |
| Reserve | Stock reserved | Two buyers get the last item; reservation never expires and blocks stock |
| Pay | Order `Paid` | Payment succeeds, but the order is never created (or the reverse) |
| Release | `Paid` to `Released` | Order event lost or duplicated; the warehouse ships twice |
| Return | `Delivered` to `Returned` | Refund ignores the promotion share, so a partial refund is wrong |

### 8.4 Test map

| Layer | What it proves | How |
|---|---|---|
| Unit | Promotion rules and stacking, tax, rounding | Decision tables with every combination of rules |
| Contract | Service and warehouse messages | Consumer-driven contracts |
| Component | Inventory reservation under concurrency | Threaded tests; last-item race |
| Integration | Checkout, payment and order creation | Containers; fail the order step after payment |
| E2E | 3–4 purchase journeys through the UI | Browser tests with seeded catalog and test payment |
| Performance | Flash-sale behavior | Load test with the real catalog and a hot item |
| Production | Stock and orders agree | Reconciliation of stock vs warehouse; oversell alert |

Not tested end to end: every promotion and tax combination (covered by decision tables) and third-party internals such as the payment provider and carriers.

### 8.5 A traced end-to-end test

1. Seed item A (60.00, stock 1), item B (60.00, plenty of stock) and a "10 percent off over 100" promotion.
2. Two shoppers, each with A and B in the cart, check out at the same moment.
3. Assert exactly one order succeeds; the other gets a clear "out of stock" and is **not charged**.
4. For the winner, assert order total, tax and discount equal the priced cart (108.00 before tax).
5. With fresh data, fail the payment step after the reserve. Assert the reservation is released and A's stock returns to 1.
6. Return one of the winner's two items. Assert the refund follows the written policy: does dropping below 100 remove the discount from the item that is kept?

### 8.6 Lessons

- The cart total must equal the order total; test the price at every hop.
- Reservations need an expiry and a release path, and both need tests.
- Peak load exposes the hot-item problem; test with skewed, not uniform, traffic.

### 8.7 Inside the inventory and reservation service

> The service that carries the most risk in this design, opened up one level (C4 level 3). Names are illustrative.

#### Internals

```mermaid
flowchart TD
    API["Inventory API"] --> Res["Reservation logic"]
    Res --> Stock[("Stock table with atomic update")]
    Res --> Resv[("Reservation table")]
    Exp["Expiry job"] --> Resv
    Exp --> Stock
    Feed["Seller and warehouse feed importer"] --> Recon["Stock reconciler"]
    Recon --> Stock
    Res --> Out["Outbox"]
    Exp --> Out
    Out --> Bus{{"Event bus"}}
    Cache["Availability cache"] --> API
    Bus --> Cache
```

#### Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Reserved
    Reserved --> Confirmed : payment succeeded
    Reserved --> Released : checkout cancelled
    Reserved --> Expired : hold time elapsed
    Confirmed --> Shipped : picked and dispatched
    Confirmed --> Released : order cancelled before pick
    Expired --> [*]
    Released --> [*]
    Shipped --> [*]
```

Confirmation after expiry is the classic race: the item may already be reserved by someone else.

#### Contracts and data ownership

| Item | Owner or interface | Test |
|---|---|---|
| Available quantity | Inventory service (one writer) | Concurrency test on the atomic update |
| Physical stock | Warehouse system (source of truth) | Reconciliation test with differences injected |
| Reservation expiry time | Inventory service | Clock-controlled expiry tests |
| `StockReserved`, `StockReleased` | Published through the outbox | Consumer contract with checkout and search |

#### Failure path

```mermaid
sequenceDiagram
    participant A as Buyer A
    participant B as Buyer B
    participant I as Inventory
    participant X as Expiry job
    A->>I: Reserve last item
    I-->>A: Reserved for 10 minutes
    B->>I: Reserve last item
    I-->>B: Out of stock
    X->>I: Hold elapsed, release A
    B->>I: Reserve last item
    I-->>B: Reserved
    A->>I: Confirm after payment
    I-->>A: Rejected because reservation expired
```

#### Where the tests attach

- **Atomic update:** 100 parallel reservations for stock of 1; exactly one wins.
- **Expiry job:** advance the clock past the hold and assert the stock returns; run the job twice and assert it releases once.
- **Confirm after expiry:** the customer is refunded or the order is re-checked, never silently oversold.
- **Reconciler:** inject a warehouse difference and assert the alert and the correction.

## 9. Interview Questions with Answers

### Q1. How would you test promotions and coupons?

**Answer:** As a pricing engine, not as UI. I get the business to write down the rules that are usually implicit: eligibility, minimum spend, per-customer limits, stacking, exclusions and the **order of application** (percent before or after amount-off). Then I turn them into a decision table and run it as table-driven tests on the engine, so there are hundreds of cases at unit speed. API tests check that cart, order confirmation and invoice show the same total. Edge cases: expired or not-yet-active codes in the right time zone, a coupon reused concurrently, the total never going below zero, and refunds that reverse the discount proportionally.

### Q2. How do you prevent and test for overselling?

**Answer:** Overselling is a concurrency and consistency problem. The design needs an atomic reservation (a conditional update or a reservation service), expiry for abandoned carts, and release when payment fails. I test the last-item race with many concurrent buyers released at once and assert that exactly one succeeds and stock never goes negative. I also test reservation expiry, stock-sync delay between the storefront, OMS and warehouse, and multi-warehouse allocation. Monitoring of oversold orders in production is the backstop.

### Q3. How would you prepare an e-commerce site for Black Friday?

**Answer:** Start from the business forecast and turn it into load profiles: browse-heavy, search-heavy and a smaller checkout spike. Load-test each, with realistic cache behaviour, and find the first bottleneck, which is usually a database, a cache stampede or a slow third party (tax, payment, shipping). Verify degradation: checkout must keep working when recommendations or reviews are slow. Add a waiting room, rate limits and bot protection. Run a game day with failure injection (a payment provider slowing down, a node lost), freeze risky changes, and agree on monitoring dashboards, alert thresholds and a rollback plan with the people on call.

### Q4. How do you test search relevance?

**Answer:** With a **golden query set**: real queries from analytics, each with expected results or at least expected top positions, covering synonyms, typos, plurals, brand and model searches, and zero-result cases. I run it on every index, ranking or synonym change and track a metric such as precision at N, so regressions show up as numbers. Freshness is tested separately: a new product, a price change and an out-of-stock item must appear in the agreed time. Facets, sorting and pagination get functional tests (no duplicates or gaps between pages).

### Q5. A customer was refunded the wrong amount on a partially returned order. How do you test to prevent it?

**Answer:** The refund must reverse exactly what was charged for the returned items: item price, the share of any order-level discount, tax and shipping rules. I build a decision table over multi-item orders with item-level and order-level promotions, tax-inclusive and exclusive prices, partial and multiple returns, and assert on the ledger entries and not only on the screen. Rounding is checked so that the refunds across all partial returns add up to the original charge and never exceed it.

### Practice prompts (answer aloud)

1. A flash sale oversold 300 units. Walk through the investigation and the test that would have caught it.
2. Design the test approach for adding stackable gift cards to checkout.
