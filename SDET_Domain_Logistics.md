# SDET Domain: Logistics and Supply Chain

*Last updated: 2026-12-25.*

> Inventory conservation, tracking events, EDI, route optimization, and devices and labels. Part of the [SDET Domain Playbook](SDET_Domain_Playbook.md), which has the method for approaching an unfamiliar domain and the cross-domain comparison. Related domains: [E-commerce and Retail](SDET_Domain_Ecommerce.md), [Travel and Booking](SDET_Domain_Travel.md), [Telecom](SDET_Domain_Telecom.md). General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [Vocabulary](#1-vocabulary)
2. [Flow](#2-flow)
3. [Top risks](#3-top-risks)
4. [Test scenarios worth having](#4-test-scenarios-worth-having)
5. [Test strategy](#5-test-strategy)
6. [Example: tracking events that arrive late or twice](#6-example-tracking-events-that-arrive-late-or-twice)
7. [Example: property test for a route optimizer](#7-example-property-test-for-a-route-optimizer)
8. [Case study: a parcel from label to proof of delivery](#8-case-study-a-parcel-from-label-to-proof-of-delivery)
9. [Interview Questions with Answers](#9-interview-questions-with-answers)

---

## 1. Vocabulary

| Term | Meaning |
|---|---|
| **TMS / WMS / OMS** | Transportation, Warehouse and Order Management Systems. Together with the ERP they run the supply chain. |
| **3PL / 4PL** | Third-party logistics provider / a provider that manages other providers for you. |
| **Last mile** | The final delivery leg to the customer, the costliest and the most failure-prone. |
| **ASN** | Advance shipping notice: what a supplier says is being sent, used to plan receiving. |
| **EDI** | Electronic data interchange (X12, EDIFACT): fixed-format business messages such as purchase order (850), ASN (856), invoice (810) and shipment status (214). |
| **SSCC / GS1** | Pallet and carton identifiers and the barcode standards behind them. |
| **POD** | Proof of delivery: signature, photo or scan. |
| **Wave / slotting / putaway** | Grouping orders for picking / deciding where stock is stored / moving received stock to its location. |
| **Cross-docking** | Moving goods from inbound to outbound without storing them. |
| **VRP** | Vehicle routing problem: choosing routes for a fleet under constraints (capacity, time windows, driver hours). |
| **ETA** | Estimated time of arrival, recalculated from traffic, events and history. |
| **Reverse logistics** | Returns, refurbishment and disposal. |
| **Incoterms / HS code** | Trade terms that decide who pays and carries risk / classification codes used for customs and duties. |
| **Telematics / IoT** | Vehicle and asset sensors: location, temperature, door open, shock. |

## 2. Flow

```
PO -> Supplier ASN -> Receiving -> Putaway -> Inventory
   -> Customer order -> Allocation -> Wave/pick -> Pack -> Label -> Load
   -> In transit (tracking events) -> Out for delivery -> Delivered (POD) / Exception -> Redelivery or return
```

Typical shipment statuses: `Created -> Picked up -> In transit -> Out for delivery -> Delivered`, with `Exception`, `Failed delivery`, `Returned` and `Lost` branches.

## 3. Top risks

| Risk | Why it happens |
|---|---|
| **Inventory accuracy** | The system says 10, the shelf has 7. Receiving, picking, damage, theft and timing gaps all contribute. |
| **Event ordering and loss** | Tracking events arrive late, twice, out of order or never, and the status must still make sense. |
| **EDI and partner variance** | Each trading partner interprets the standard differently: optional segments, local codes, version differences. |
| **Routing and planning quality** | Optimizers are heuristic and non-deterministic. Constraint violations (capacity, time windows, driver hours) and poor routes both hurt. |
| **Geo and time** | Address parsing, geocoding errors, time zones, geofence boundaries, daylight saving, and delivery windows. |
| **Hardware and labels** | Scanners, printers and label formats (for example ZPL), unreadable barcodes, handhelds with poor connectivity. |
| **Carrier integration** | Different APIs, rate limits, outages, and changed service codes and rates. |
| **Exceptions** | Damaged goods, failed delivery, wrong address, customs holds, missing items, and partial deliveries. |
| **Peak season** | Volume multiplies for weeks; one slow component backs up the whole building. |
| **Data volume** | Telemetry and event streams from vehicles and devices at scale. |
| **Cross-border** | Customs documents, duties, restricted goods and regulated cargo (dangerous goods, temperature control). |

## 4. Test scenarios worth having

**Inventory and warehouse**
- **Conservation:** every stock movement (receive, putaway, pick, adjust, ship) changes stock by exactly what it records; the sum across locations equals the system total.
- Concurrent picks and allocations on the last units; cycle counts and adjustments; short picks and substitutions.
- Wave planning rules: priority, cut-off times, carrier pickup windows, zone and capacity limits.

**Tracking and events**
- Event sequences with duplicates, late events, out-of-order events and gaps: the status never moves backwards because of a late event, and the history is ordered by **event time**, not arrival time.
- Exceptions (damaged, failed delivery, address problem) lead to the right customer message and next action.
- ETA behaviour when traffic, delays or a missed hand-off change the plan.

**Integrations**
- EDI: parse and generate messages per partner profile, validate mandatory and conditional segments, handle rejections (997/ack), and test **each partner's quirks** with their own sample files.
- Carrier APIs: rate shopping, label creation, cancellation, tracking webhooks, rate limits, and error mapping, behind a contract and a stub.
- Customs and trade documents: correct HS codes, values, and country rules.

**Routing and planning**
- **Property tests** on the optimizer: every stop is served exactly once, no vehicle exceeds capacity, every arrival is within its time window, driver hours are respected (see section 7).
- **Quality benchmarks:** compare against a simple baseline and against the previous version on a fixed set of real problems; the objective (distance, cost, lateness) must not get worse.
- Edge cases: unreachable stops, a vehicle breakdown, a late order inserted in a running plan (re-optimization).

**Geo and devices**
- Address validation and geocoding (abbreviations, unit numbers, non-Latin scripts, rural addresses), geofence entry and exit at the boundary, GPS drift and replayed GPS traces.
- Handheld apps: offline operation, sync conflicts after reconnecting, battery and scanner behaviour.
- Label output: barcode scans back to the expected value, format fits the printer and the carrier's specification.

**Non-functional**
- Peak-season load on order intake, wave planning and tracking ingestion; backlog and recovery behaviour.
- Cold-chain and other safety-related telemetry: alert thresholds fire in time and are not lost.

## 5. Test strategy

| Layer | Approach |
|---|---|
| **Business rules** | Table-driven tests for allocation, wave, rate and SLA rules. |
| **Event processing** | Replay recorded event streams and generate permutations (duplicates, reordering, gaps). |
| **Integration** | Contract tests and partner-specific sample files for EDI and carriers; stubs for failures and slowness. |
| **Optimization** | Property tests plus benchmark problems with a quality threshold. |
| **Simulation** | Simulate a day of orders, vehicles and warehouse activity at speed before a release or a peak. |
| **Devices and field** | A small real-device pass in a pilot site, and an emulator or replay for the rest. |
| **Production** | Monitor flow rates, event lag and exception rates, with alerting on backlogs. |

## 6. Example: tracking events that arrive late or twice

```java
@Test
void lateAndDuplicateEventsDoNotCorruptStatus() {
    tracking.ingest(event("SHP-1", "OUT_FOR_DELIVERY", "2026-11-30T09:00:00Z"));
    tracking.ingest(event("SHP-1", "IN_TRANSIT",       "2026-11-29T20:00:00Z"));   // arrives late
    tracking.ingest(event("SHP-1", "IN_TRANSIT",       "2026-11-29T20:00:00Z"));   // exact duplicate

    assertThat(shipments.status("SHP-1")).isEqualTo(Status.OUT_FOR_DELIVERY);       // no regression
    assertThat(shipments.history("SHP-1")).extracting(Event::type)
        .containsExactly(Status.IN_TRANSIT, Status.OUT_FOR_DELIVERY);                // ordered by event time, deduplicated
}
```

## 7. Example: property test for a route optimizer

```java
@RepeatedTest(200)
void routesAlwaysRespectConstraints(RepetitionInfo info) {
    Random rnd = new Random(info.getCurrentRepetition());          // seeded, so any failure is reproducible
    Problem problem = Problems.randomFeasible(rnd, /*stops*/ 40, /*vehicles*/ 5);   // built from a valid plan, so a solution exists

    Plan plan = optimizer.solve(problem);

    assertThat(plan.servedStops()).containsExactlyInAnyOrderElementsOf(problem.stops());   // each stop exactly once
    for (Route r : plan.routes()) {
        assertThat(r.totalLoad()).isLessThanOrEqualTo(r.vehicle().capacity());
        assertThat(r.arrivals()).allSatisfy(a -> assertThat(a.time()).isBetween(a.stop().windowStart(), a.stop().windowEnd()));
        assertThat(r.driveTime()).isLessThanOrEqualTo(r.driver().maxDriveTime());
    }
}
```

Route **quality** is checked separately, on the benchmark set: compare total cost across the whole set with the previous release and with a simple baseline that obeys the same constraints. A heuristic can lose to the baseline on one problem and still be better overall.

## 8. Case study: a parcel from label to proof of delivery

> A **composite reference architecture** built from common industry patterns, not any one carrier's system. Names and numbers are illustrative.

### 8.1 Context

A shipping platform lets merchants create labels with several carriers. A parcel moves through pickup, hub sorting, line-haul and last-mile delivery. Each scan produces a tracking event; events come from devices and carrier feeds and often arrive late, twice or out of order. Customers see tracking, and the merchant is billed by carrier charges.

### 8.2 Architecture

```mermaid
flowchart TD
    Mer["Merchant system or portal"] --> Ship["Shipment service"]
    Ship --> Rate["Rate and label service"]
    Rate --> Car["Carrier APIs"]
    Ship --> DB[("Shipment DB")]
    Scan["Scanners and driver apps"] --> Ing["Event ingestion"]
    Car -. "tracking feeds" .-> Ing
    Ing --> Bus{{"Event stream"}}
    Bus --> Track["Tracking projection"]
    Track --> TDB[("Current status and history")]
    Track --> Not["Customer notifications"]
    Bus --> Inv["Inventory and exceptions"]
    Ship --> Bill["Carrier invoice matching"]
```

### 8.3 End-to-end flow

```mermaid
sequenceDiagram
    participant M as Merchant
    participant S as Shipment service
    participant C as Carrier
    participant D as Driver app
    participant T as Tracking
    participant N as Notifications
    M->>S: Create shipment
    S->>C: Request label
    C-->>S: Label and tracking number
    D->>T: Picked up scan
    D->>T: Hub arrival scan
    D->>T: Out for delivery scan
    D->>T: Delivered with signature
    T->>N: Status changes
    N-->>M: Delivered notification
    C->>S: Invoice lines
    S->>S: Match to shipments
```

| Step | State change | What can go wrong |
|---|---|---|
| Label | Shipment `Created` | Wrong rate or service level; address fails validation at the carrier |
| Scan | Status updates | Events arrive late, twice or out of order, so the status moves backward |
| Exception | `Delay` or `Failed delivery` | Exception not raised; customer not told |
| Delivered | `Delivered` | Proof of delivery missing; delivered event arrives before out-for-delivery |
| Invoice | Charges matched | Carrier bills for weight or zone different from the label |

### 8.4 Test map

| Layer | What it proves | How |
|---|---|---|
| Unit | Rates, zones, duties, delivery windows | Table-driven, including time zones and cut-offs |
| Contract | Carrier label and tracking formats | Recorded payloads; schema checks |
| Component | Tracking projection with bad event order | Property test: any ordering of valid events gives a valid final state |
| Integration | Label to event ingest to notification | Containers; carrier simulator |
| E2E | One journey per carrier | Sandbox carrier or simulator; label rendering checked separately |
| Device | Scanner and label printing | Real devices on a small matrix; barcode readability |
| Production | Parcels flow | Alert on parcels with no event for N hours |

Not tested end to end: every carrier service and lane (contracts and recorded feeds cover them) and physical handling, which needs a pilot site.

### 8.5 A traced end-to-end test

1. Create a shipment with the carrier simulator; assert the label, tracking number and rate.
2. Send events in this order: `Delivered`, `Picked up`, `Out for delivery`, `Picked up` again (a duplicate).
3. Assert the tracking history is sorted by event time, duplicates are ignored, and the current status is `Delivered`.
4. Send a "failed delivery" event dated **before** delivered and assert it does not overwrite the final status.
5. Assert exactly one "delivered" notification went out.
6. Import a carrier invoice with a weight difference; assert the matching flags it.

### 8.6 Lessons

- Order by **event time**, not arrival time, and deduplicate by event id.
- Time zones and cut-offs create the most delivery-window bugs.
- A "no event for N hours" monitor finds stuck parcels better than any test.

### 8.7 Inside the tracking projection service

> The service that carries the most risk in this design, opened up one level (C4 level 3). Names are illustrative.

#### Internals

```mermaid
flowchart TD
    Ing["Ingestion API and feed adapters"] --> Norm["Normalizer"]
    Norm --> Dedup["Deduplicator by event id"]
    Dedup --> ES[("Append-only event store")]
    ES --> Proj["Projector"]
    Proj --> View[("Current status and history view")]
    Proj --> Exc["Exception detector"]
    Exc --> Notif["Notification publisher"]
    View --> QApi["Tracking query API"]
    Watch["No-event watcher"] --> View
    Watch --> Exc
```

#### Lifecycle of a shipment

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> PickedUp : pickup scan
    PickedUp --> InTransit : hub scan
    InTransit --> OutForDelivery : last mile scan
    OutForDelivery --> Delivered : proof of delivery
    OutForDelivery --> Exception : failed delivery
    Exception --> OutForDelivery : redelivery planned
    Exception --> Returned : return to sender
    Delivered --> [*]
    Returned --> [*]
```

The projector computes the status from all events sorted by event time. It never trusts the arrival order.

#### Contracts and data ownership

| Item | Owner or interface | Test |
|---|---|---|
| Raw events | Carriers and device apps | Recorded feeds; schema checks per carrier |
| Event ids | Source system (deduplication key) | Same event twice gives one history entry |
| Current status | The projection (derived, rebuildable) | Rebuild from the event store equals the live view |
| Customer notifications | Notification publisher | Exactly one message per real status change |

#### Failure path

```mermaid
sequenceDiagram
    participant D as Driver app
    participant T as Tracking
    participant N as Notifier
    D->>T: Delivered at 14:02
    T->>N: Notify delivered
    D->>T: Out for delivery at 09:10 arrives late
    T->>T: Sorted by event time so status stays Delivered
    D->>T: Delivered at 14:02 resent
    T->>T: Duplicate event id ignored
```

#### Where the tests attach

- **Projector:** property test: any permutation and duplication of a valid event set gives the same final view.
- **Rebuild:** wipe the view, replay the store, compare with the previous view.
- **Notifier:** a replay of old events must not send old notifications again.
- **No-event watcher:** a parcel silent for N hours raises one exception, not one per run.

## 9. Interview Questions with Answers

### Q1. How would you test a route optimization engine?

**Answer:** Optimizers are heuristic and often non-deterministic, so exact expected output is the wrong oracle. I test properties that must always hold: each stop is served once, no vehicle exceeds capacity, arrivals fall within time windows and driver hours are respected. I run those over hundreds of seeded random problems, so a failure is reproducible. Separately, I check quality with benchmark problems from real data, requiring that cost, distance or lateness is no worse than a simple baseline and the previous release. Edge cases include unreachable stops, a vehicle breaking down, and a late order inserted into a running plan.

### Q2. How do you test tracking and event-driven shipment status?

**Answer:** The events are unreliable by nature: late, duplicate, out of order or missing. I replay recorded streams and generate permutations of them. The invariants are that a late event never moves the status backwards, the history is ordered by event time and not by arrival, duplicates have no effect, and gaps produce a visible "stale" state and not a wrong one. I also test the customer-facing consequences, such as the message sent on an exception and the ETA recalculation, and monitor event lag in production.

### Q3. How do you test EDI integrations with trading partners?

**Answer:** The standard is not the contract, the partner's implementation is. I keep a profile and sample files per partner, validate mandatory and conditional segments, and test both directions: inbound parse and mapping, and outbound generation. I cover the rejection path (acknowledgements and error handling), version differences and local code values. A mapping change runs against every partner's samples in CI, so one partner's fix doesn't break another's. I would add monitoring for unacknowledged or rejected messages in production.

### Practice prompts (answer aloud)

1. Tracking shows a parcel delivered, then out for delivery. Explain the cause and the test.
2. A carrier changes its label format with two weeks' notice. What do you test?
