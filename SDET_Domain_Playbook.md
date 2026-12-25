# SDET Domain Playbook

*Last updated: 2026-12-25.*

> Lead SDET / Test Architect / Principal Test Engineer interviews often ask "how would you test X in our domain?". The testing skills are the same; the **risks, vocabulary and failure modes** are domain-specific. This page holds the method for approaching any domain, the index of the domain guides (one file each) and the cross-domain comparison. General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [How to Approach an Unfamiliar Domain](#1-how-to-approach-an-unfamiliar-domain)
2. [Domain Guides](#2-domain-guides)
3. [Cross-Domain Themes](#3-cross-domain-themes)
4. [Choosing a Technique](#4-choosing-a-technique)
5. [General Interview Questions](#5-general-interview-questions)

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

## 2. Domain Guides

Each guide has the same shape: vocabulary, the lifecycle, top risks, test scenarios, test strategy, worked examples, a **case study** (a composite reference architecture with Mermaid diagrams at system level, an end-to-end flow, a test map, a traced end-to-end test, and a deep-dive into the riskiest service with its internals, lifecycle, contracts and failure path) and model interview answers.

| Domain | Guide | What it covers |
|---|---|---|
| **Travel and Booking** | [`SDET_Domain_Travel.md`](SDET_Domain_Travel.md) | Supplier-dependent bookings, fares and refunds: GDS/NDC, the PNR lifecycle, supplier testing, state machines and idempotency. |
| **Fintech and Payments** | [`SDET_Domain_Fintech.md`](SDET_Domain_Fintech.md) | Payments: authorization and capture, idempotency, webhooks, money correctness, PCI and reconciliation. |
| **Banking** | [`SDET_Domain_Banking.md`](SDET_Domain_Banking.md) | Ledgers and time: conservation invariants, interest and day-count, batch and end-of-day, ISO 20022, KYC/AML and migration. |
| **E-commerce and Retail** | [`SDET_Domain_Ecommerce.md`](SDET_Domain_Ecommerce.md) | Carts, promotions, inventory and overselling, checkout, returns, search and peak load. |
| **Telecom** | [`SDET_Domain_Telecom.md`](SDET_Domain_Telecom.md) | Rating and billing, mediation and CDRs, order-to-activate, real-time charging and revenue assurance. |
| **Healthcare** | [`SDET_Domain_Healthcare.md`](SDET_Domain_Healthcare.md) | Patient safety, HL7/FHIR, patient matching, privacy and audit, and regulated validation. |
| **Insurance** | [`SDET_Domain_Insurance.md`](SDET_Domain_Insurance.md) | Rating and rate versions, the policy lifecycle, claims as of the date of loss, cancellation refunds and migration. |
| **Logistics and Supply Chain** | [`SDET_Domain_Logistics.md`](SDET_Domain_Logistics.md) | Inventory conservation, tracking events, EDI, route optimization, and devices and labels. |
| **SaaS and Enterprise B2B** | [`SDET_Domain_SaaS.md`](SDET_Domain_SaaS.md) | Tenant isolation, SSO and SCIM, entitlements and metering, migrations and the data lifecycle. |
| **Gaming and Media** | [`SDET_Domain_Gaming_Media.md`](SDET_Domain_Gaming_Media.md) | Netcode and anti-cheat, virtual economy, in-app purchases, matchmaking, device performance, and streaming QoE and DRM. |
| **Government and Public Sector** | [`SDET_Domain_Government.md`](SDET_Domain_Government.md) | Eligibility rules with effective dates, accessibility, citizen identity, legacy batch, deadline peaks and audit. |
| **Automotive, IoT and Embedded** | [`SDET_Domain_Automotive_IoT.md`](SDET_Domain_Automotive_IoT.md) | MIL/SIL/HIL levels, safety evidence, over-the-air updates, unreliable connectivity, fleet simulation and device security. |

**Where to start:** travel, then fintech and payments, then banking (the most reusable skills: idempotency, reconciliation, money correctness, state machines and time). E-commerce and telecom come next; the rest depend on the roles you target.

### How to read the case-study diagrams

| Level | Diagram | Question it answers |
|---|---|---|
| System (section 8.2) | Flowchart of services and external parties | What are the parts, and who talks to whom? |
| Flow (section 8.3) | Sequence diagram of one journey | In what order do things happen, and what changes at each step? |
| Service (section 8.7) | Internals flowchart, state diagram, failure sequence | Where inside the riskiest service do the tests attach? |

## 3. Cross-Domain Themes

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

### Additional domains

| Theme | Logistics | SaaS / B2B | Gaming and media | Government | Automotive and IoT |
|---|---|---|---|---|---|
| **Money correctness** | Rates, duties, invoices, carrier charges | Metering, proration, plan prices | IAP, virtual currency, ad revenue | Benefit amounts, overpayments, tax | Usage billing, charging sessions, subscriptions |
| **Idempotency** | Duplicate events, duplicate EDI messages | Duplicate usage events, webhook retries | Duplicate purchase credit, duplicate reward claim | Payment on a batch rerun, duplicate applications | Duplicate messages and commands |
| **State machines** | Shipment, order, return | Tenant, subscription, user | Match, session, purchase, playback | Application, case, appeal | Device lifecycle, update state, ECU modes |
| **Third-party systems** | Carriers, customs, trading partners | IdPs, integrations, payment providers | Platform stores, CDN, DRM, ad servers | Other agencies, legacy mainframes | Supplier ECUs, cloud IoT platform, mobile networks |
| **Async and eventual consistency** | Tracking events, inventory sync | Usage pipelines, search indexing | Telemetry, cloud saves, leaderboards | Overnight batch, data-matching replies | Offline buffering, device shadow sync |
| **Time** | Delivery windows, time zones, cut-offs | Billing periods, trials, token expiry | Tick rate, latency, live events | Effective-dated law, statutory deadlines | Clock drift, real-time deadlines, certificate validity |
| **Compliance** | Customs, dangerous goods, driver hours | SOC 2, GDPR, residency | Age ratings, minors' privacy, licensing regions | WCAG, privacy, records retention, accreditation | ISO 26262, R155 and R156, ISO/SAE 21434 |
| **Reconciliation** | Stock vs physical, invoices vs shipments | Usage vs invoice | Items and currency vs sources and sinks | Payments vs the finance system | Fleet inventory vs device reports |
| **Test environment pain** | Real warehouses and devices | Production-sized tenants | Devices, networks, player populations | Accredited or air-gapped environments | Scarce benches and hardware |
| **Peak load** | Holiday season | Month-end, big-tenant imports | Launch, events, new releases | Filing deadlines, emergencies | Reconnect storms, release-day updates |

**What transfers directly:** your travel experience with idempotency, reconciliation, refunds, supplier unreliability and state machines is the same skill set fintech and banking ask for. Use travel examples when answering fintech or banking questions and name the parallel explicitly. E-commerce is the closest relative of travel (carts, inventory, promotions, partial refunds), and telecom is the closest relative of banking (rating and billing over time, batch, reconciliation). Insurance shares the dated, long-lived contract logic of banking, and healthcare shares its audit and privacy obligations; healthcare is the one domain where the top risk is physical safety. Government work shares the effective-dated rules of insurance and the audit and privacy duties of healthcare, with accessibility as a legal duty. Automotive and IoT adds hardware, real-time limits and over-the-air updates, where a bad release can brick a fleet. Logistics resembles travel and telecom (event streams, third-party carriers, reconciliation), SaaS is the home of tenant isolation and entitlements, and gaming adds real-time behaviour and economies that players actively try to break.

## 4. Choosing a Technique

The domain guides reuse the same techniques. Each one has a case where it misleads.

| Technique | Use when | Avoid or do not rely on it when | Limits |
|---|---|---|---|
| **Invariants** (money conserved, stock never negative) | Many interleavings or rows, where exact expected values are hard | One exact result matters, such as a specific fee | A balanced ledger can still have paid the wrong account |
| **Simulator or service virtualization** | You need timeouts, duplicates or rare errors on demand | It is the only evidence the integration works | It behaves as you believe the supplier does, and drifts |
| **Vendor sandbox** | Confirming the real protocol and a few journeys | The bulk of regression, load or failure testing | Slow, rate-limited, shared and unlike production |
| **Contract tests** | Separately deployed services or suppliers | Behaviour and business rules need proof | Check the shape of messages, not that the result is right |
| **Controllable clock** | Expiry, accrual, billing cycles, effective dates | External systems that keep their own time | Every component must use it; a single direct time call breaks the test |
| **Parallel run or comparison** | Migrations and rewrites of calculations | The new behaviour is meant to differ widely | Agreement can mean both are wrong |
| **Golden files** | Message formats and complex documents | Output changes often, so people approve diffs blindly | Cover only the recorded cases |
| **Property tests** | Optimizers, state machines, allocation | No property is stronger than "it did not crash" | Weak generators miss the interesting inputs |
| **Reconciliation** | Money, stock and records across systems | Prevention is needed: it finds errors after they happen | Only compares what both sides record |
| **Production synthetics** | Detecting supplier drift and broken journeys | It would move real money, data or goods without a safe undo | A few paths only; must be excluded from reporting |

**What not to test is part of the strategy.** For each risk, name the cheapest layer that shows it, and say what you leave to suppliers, lower layers or monitoring.

## 5. General Interview Questions

### Q1. What is the same, and what differs, between testing travel, fintech and banking?

**Answer:** The shared core is money correctness, idempotency, state machines, third-party integration, reconciliation and time. What differs is the dominant risk. Travel: unreliable suppliers and complex pricing rules. Fintech: duplicate or lost money movements in an asynchronous world, and security standards like PCI. Banking: correctness over time (interest, cut-offs, batch), legacy integration, audit and regulation. So the tooling is similar, but the emphasis shifts: virtualization and contract testing for travel, idempotency and webhook handling for fintech, clock control, batch and reconciliation for banking.

### Q2. You join a company in a domain you don't know. What do you do in the first 30 days?

**Answer:** See [section 1](#1-how-to-approach-an-unfamiliar-domain). In short: learn the glossary, draw the lifecycle as a state machine, find where money and compliance risk sit, map integrations and what their sandboxes miss, collect the incident history from support and finance, then turn that into a ranked risk list and a strategy. I share the draft with domain experts early and let them correct it, since that also builds trust.

### Practice prompts (answer aloud)

1. Pick one domain and list its five most expensive past-incident types, then the tests that would prevent each.
