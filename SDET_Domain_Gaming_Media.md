# SDET Domain: Gaming and Media

*Last updated: 2026-12-25.*

> Netcode and anti-cheat, virtual economy, in-app purchases, matchmaking, device performance, and streaming QoE and DRM. Part of the [SDET Domain Playbook](SDET_Domain_Playbook.md), which has the method for approaching an unfamiliar domain and the cross-domain comparison. Related domains: [Fintech and Payments](SDET_Domain_Fintech.md), [SaaS and Enterprise B2B](SDET_Domain_SaaS.md). General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [Vocabulary](#1-vocabulary)
2. [Flows](#2-flows)
3. [Top risks](#3-top-risks)
4. [Test scenarios worth having](#4-test-scenarios-worth-having)
5. [Test strategy](#5-test-strategy)
6. [Example: economy conservation under concurrency](#6-example-economy-conservation-under-concurrency)
7. [Example: the server does not trust the client](#7-example-the-server-does-not-trust-the-client)
8. [Case study: a multiplayer game with a virtual economy and in-app purchases](#8-case-study-a-multiplayer-game-with-a-virtual-economy-and-in-app-purchases)
9. [Interview Questions with Answers](#9-interview-questions-with-answers)

---

## 1. Vocabulary

| Term | Meaning |
|---|---|
| **Tick rate / netcode** | How often the server simulates the world / the networking logic that keeps players in sync. |
| **Client prediction / reconciliation** | The client guesses the result of input immediately; the server later corrects it. |
| **Authoritative server** | The server decides what is true; the client only sends input. Basis of most anti-cheat. |
| **Desync** | Players see different game states. |
| **Matchmaking / MMR** | Grouping players by skill rating (Elo, Glicko, TrueSkill-like systems), latency and queue time. |
| **Live ops** | Running a game after launch: events, content drops, balance changes, remote configuration. |
| **Virtual economy** | In-game currency and items: sources (rewards), sinks (fees, purchases) and trading. |
| **IAP** | In-app purchase, with store receipts validated server-side. |
| **Certification** | Platform holders' requirements (consoles, stores) that a build must pass. |
| **ABR (HLS / DASH)** | Adaptive bitrate streaming: the player switches between quality levels as bandwidth changes. |
| **Transcoding ladder** | The set of encoded versions (resolutions and bitrates) of a video. |
| **DRM** | Content protection (Widevine, FairPlay, PlayReady) with device-specific licences. |
| **CDN** | Content delivery network that serves the video or game files near the viewer. |
| **QoE** | Quality of experience: startup time, rebuffering ratio, bitrate, errors, and playback failures. |
| **SSAI** | Server-side ad insertion in a stream. |

## 2. Flows

```
Game:    Launch -> Login (queue at peak) -> Matchmaking -> Session (server tick loop)
         -> Results -> Progression / rewards -> Store (IAP) -> Live-ops update
Media:   Ingest -> Transcode (ladder) -> Package + DRM -> CDN -> Player (ABR, subtitles, ads)
         -> Entitlement and region check -> Playback telemetry (QoE)
```

## 3. Top risks

| Risk | Why it happens |
|---|---|
| **Latency and desync** | Real-time play depends on network conditions you do not control: jitter, packet loss, and mobile switching. |
| **Cheating** | Speed hacks, aim bots, packet tampering, memory editing. A trusting server loses. |
| **Economy exploits** | Item or currency duplication, trade races, reward loops and inflation that destroy the game's balance. |
| **Purchase problems** | Receipt validation, double crediting, refunds and chargebacks, store outages, and minors' spending rules. |
| **Matchmaking quality** | Long waits, unfair matches, and low-population behaviour. |
| **Performance on devices** | Frame rate, memory, thermal throttling, battery and load time across a fragmented device range. |
| **Progression loss** | Save-data corruption, cloud-save conflicts, and rollbacks after a bad patch. |
| **Launch and event spikes** | Login storms, servers at capacity, and a flash event overloading one shard. |
| **Content and updates** | Patch size, download failures, version mismatch between client and server, and a hotfix that breaks something else. |
| **Playback failures (media)** | Startup delay, rebuffering, wrong quality, DRM licence failures on particular devices, and audio or subtitle sync. |
| **Rights and region (media)** | Content shown in a region where the licence does not allow it, or blocked where it should play. |
| **Child safety and privacy** | Age ratings, parental controls, data rules for minors, and chat moderation. |

## 4. Test scenarios worth having

**Gameplay and networking**
- **Network emulation:** latency, jitter, packet loss and bandwidth limits (including switching between Wi-Fi and cellular), with checks that the game stays playable and in sync.
- **Authoritative checks:** impossible movement, rate-of-fire or damage sent by a tampered client is rejected and flagged (see section 7).
- Deterministic simulation and **replay**: record a session, replay it against a new build and compare the results.
- **Bots** that play: scripted or AI-driven clients to run many sessions, find crashes, soft locks and balance outliers.
- Reconnect, disconnect and host-migration behaviour; match end with players leaving.

**Economy and purchases**
- **Conservation invariants:** currency and items in the system equal what was created by sources minus what was destroyed by sinks, with no duplicates (see section 6).
- Concurrency: two players trading the same item, the same reward claimed twice, parallel purchases.
- IAP: receipt validation, idempotent crediting, restore purchases, refund and chargeback handling, store outage behaviour, region pricing and taxes, parental spending limits.

**Matchmaking**
- Simulate thousands of synthetic players and measure wait time, skill gap and latency distributions per region and per time of day, including the low-population case.
- Party matchmaking, rating updates after a match, and abuse (smurf accounts, queue dodging).

**Performance and devices**
- **Performance budgets:** frame-time percentiles (for example p95), memory and load time on the lowest supported device tier, thermals and battery in a long session.
- **Soak tests** for memory leaks and long-running servers.
- A risk-based **device matrix**: a few real devices per tier, with a cloud device farm for breadth.

**Progression and live ops**
- Save and cloud-save: conflict between devices, corruption recovery, version upgrades, and rollback after a bad patch.
- Remote configuration and feature flags: staged rollouts, kill switches, and the client and server version compatibility matrix.
- Patch and download: interruption and resume, low disk space, and patch size.

**Platform and compliance**
- Certification checklists per platform, localization (text length, right-to-left, fonts), accessibility options, age rating content, and privacy flows.

**Media and streaming**
- **QoE automation:** startup time, rebuffering ratio and bitrate under controlled bandwidth profiles, and ABR switching up and down.
- DRM: a licence for each supported device and DRM system, expiry and offline playback rules, and concurrent stream limits.
- Regional rules and entitlements: test from each region (regional proxies or test infrastructure) with and without a subscription.
- Subtitles, captions and audio tracks: presence, language, timing and sync across devices; ad insertion and ad break behaviour; live latency and live-to-VOD.
- Device coverage: smart TVs, set-top boxes, mobile, browsers and casting.

**Non-functional**
- Launch and event load: login storms and queueing, shard hot-spotting, CDN capacity, and graceful degradation (a waiting room, not a crash).
- Chaos on the server fleet: lose a game server mid-match, a region, or a database replica.

## 5. Test strategy

| Layer | Approach |
|---|---|
| **Game logic** | Deterministic unit tests and simulation, with a fixed random seed for reproducibility. |
| **Server** | Headless client bots and protocol-level tests; load tests with synthetic players. |
| **Network** | Emulated conditions in CI on a schedule; real-network sessions before major releases. |
| **Economy** | Invariant checks in tests and as production monitors, plus concurrency tests on trades and rewards. |
| **Client** | Automated smoke and performance runs on a device tier matrix; manual exploratory play for feel, fun and balance, which automation cannot judge. |
| **Media** | Player and QoE test rigs across a device list, with synthetic monitoring in production by region. |
| **Production** | Telemetry dashboards (crash rate, QoE, matchmaking waits), staged rollouts, kill switches. |

## 6. Example: economy conservation under concurrency

```java
@Test
void tradesAndRewardsNeverCreateOrDuplicateItems() throws Exception {
    Totals before = economy.totals();

    var pool = Executors.newFixedThreadPool(32);
    List<Callable<Void>> actions = new ArrayList<>();
    for (int i = 0; i < 500; i++) {
        actions.add(() -> { trades.tryTrade(randomPlayer(), randomPlayer(), randomItem(), randomPrice()); return null; });
        actions.add(() -> { rewards.claim(randomPlayer(), "DAILY_LOGIN"); return null; });          // may be claimed twice at once
    }
    actions.add(() -> { trades.tryTrade(a, b, sharedItem, 100); return null; });
    actions.add(() -> { trades.tryTrade(a, c, sharedItem, 100); return null; });                     // same item offered to two buyers
    for (Future<Void> f : pool.invokeAll(actions)) f.get();          // rethrows any exception from a task
    pool.shutdown();

    Totals after = economy.totals();
    assertThat(economy.completedTrades()).isPositive();                  // the test really traded something
    assertThat(after.currency())
        .isEqualTo(before.currency() + economy.createdBySources() - economy.destroyedBySinks());
    assertThat(after.itemCount())
        .isEqualTo(before.itemCount() + economy.itemsCreated() - economy.itemsDestroyed());
    assertThat(economy.duplicateItemIds()).isEmpty();                    // an item exists in exactly one place
    assertThat(rewards.claimCountsByPlayer("DAILY_LOGIN", today()).values())
        .isNotEmpty().allMatch(claims -> claims == 1);                  // once per player per day
}
```

## 7. Example: the server does not trust the client

```java
@Test
void serverRejectsImpossibleMovement() {
    GameClient c = server.connect("player-1");
    c.send(Move.to(0, 0));
    clock.advance(Duration.ofMillis(100));
    c.send(Move.to(500, 0));                       // 5000 units per second, while the maximum speed is 7

    Position p = server.positionOf("player-1");
    assertThat(p.x()).isLessThanOrEqualTo(0.7 + EPSILON);               // clamped to what is physically possible
    assertThat(server.flagsFor("player-1")).contains(Flag.SPEED_ANOMALY);
    assertThat(server.kickCount("player-1")).isZero();                  // a single anomaly flags the player, repeated ones escalate
}
```

## 8. Case study: a multiplayer game with a virtual economy and in-app purchases

> A **composite reference architecture** built from common industry patterns, not any one studio's system. Names and numbers are illustrative.

### 8.1 Context

A mobile multiplayer game has real-time matches, a currency earned by playing and bought with real money, and a store. The server is the authority: clients only send intent. Players actively try to cheat, replay purchase receipts and exploit rewards. A launch or event brings sudden traffic.

### 8.2 Architecture

```mermaid
flowchart TD
    Cl["Game client"] --> GW["Gateway and login"]
    GW --> MM["Matchmaking"]
    MM --> GS["Game servers"]
    GS --> Eco["Economy service"]
    Cl --> Store["Store service"]
    Store --> Plat["Platform store: Apple or Google"]
    Store --> Val["Receipt validation"]
    Val --> Plat
    Val --> Eco
    Eco --> EDB[("Wallets and inventory ledger")]
    GS --> Tel{{"Telemetry stream"}}
    Tel --> Anti["Anti-cheat analytics"]
    Tel --> Lead["Leaderboards"]
    Eco --> Live["Live-ops: events and offers"]
```

### 8.3 End-to-end flow

```mermaid
sequenceDiagram
    participant P as Player client
    participant S as Store service
    participant X as Platform store
    participant V as Receipt validation
    participant E as Economy
    participant G as Game server
    P->>X: Buy 500 gems
    X-->>P: Receipt
    P->>S: Submit receipt
    S->>V: Validate with platform
    V-->>S: Valid and not used before
    S->>E: Credit 500 gems once
    E-->>P: New balance
    P->>G: Join match and spend 100 gems
    G->>E: Debit with match id
    G-->>P: Result and rewards
```

| Step | State change | What can go wrong |
|---|---|---|
| Purchase | Receipt received | Receipt replayed or forged; purchase refunded by the platform later but gems kept |
| Credit | Wallet increased | Duplicate credit on retry; two concurrent spends overspend the wallet |
| Match | Match `Running` | Server trusts a client value (position, damage, reward); lag causes unfair results |
| Reward | Items granted | Reward claimed twice by racing requests; event reward outside its window |
| Telemetry | Events stored | Dropped events skew leaderboards and cheat detection |

### 8.4 Test map

| Layer | What it proves | How |
|---|---|---|
| Unit | Economy math, reward rules, matchmaking scoring | Table-driven; property tests on conservation |
| Contract | Platform receipt format; client-server protocol | Recorded receipts, including refunded ones |
| Component | Wallet under concurrency | Many parallel spends and credits; assert no negative balance |
| Integration | Purchase to credit to spend | Sandbox purchases with the platform test accounts |
| E2E | A match and a purchase on real devices | Small device matrix; bots driving the client |
| Load | Launch day and events | Bot swarms; matchmaking queue time and server tick under load |
| Security | The server does not trust the client | Tampered requests, speed and damage hacks, replayed receipts |

Not tested end to end: every device and network combination (choose a matrix from player data) and fun or balance by automation, which needs people.

### 8.5 A traced end-to-end test

1. Complete a sandbox purchase of 500 gems; submit the same receipt twice and from two sessions at once.
2. Assert the wallet gained 500 once and the second attempt is rejected as already used.
3. Fire 50 parallel requests that each spend 100 gems from a 500 balance. Assert at most 5 succeed and the balance never goes below zero.
4. Send a tampered "I dealt 99999 damage" request. Assert the server rejects it and the event is flagged.
5. Refund the purchase in the platform sandbox and assert the entitlement is revoked or the account flagged.
6. Check that `sources - sinks` of the currency equals the total of all wallets.

### 8.6 Lessons

- The server-authoritative rule is the main thing to test: assume every client value is hostile.
- Economy bugs are infinite-money bugs; the conservation check is a cheap, powerful monitor.
- Device and network variety is large; choose a device matrix from your player analytics.

### 8.7 Inside the economy service

> The service that carries the most risk in this design, opened up one level (C4 level 3). Names are illustrative.

#### Internals

```mermaid
flowchart TD
    API["Economy API"] --> Auth["Session and player check"]
    Auth --> Rules["Reward and price rules"]
    Auth --> Wallet["Wallet service"]
    Wallet --> Led[("Append-only transaction ledger")]
    Wallet --> Bal[("Balances")]
    Store["Store service"] --> RV["Receipt validator client"]
    RV --> Plat["Platform store"]
    RV --> Seen[("Used receipt ids")]
    RV --> Wallet
    Rules --> Wallet
    Wallet --> Abuse["Anti-abuse signals"]
    Wallet --> Out["Outbox"]
    Out --> Bus{{"Event stream"}}
```

#### Lifecycle of a purchase

```mermaid
stateDiagram-v2
    [*] --> Initiated
    Initiated --> ReceiptReceived : client submits receipt
    ReceiptReceived --> Rejected : invalid or already used
    ReceiptReceived --> Validated : platform confirms
    Validated --> Credited : wallet credited once
    Credited --> Refunded : platform refund received
    Refunded --> Reversed : currency removed or account flagged
    Rejected --> [*]
    Credited --> [*]
    Reversed --> [*]
```

Every change to a balance is a ledger entry with a unique transaction id. The balance is derived and can be rebuilt.

#### Contracts and data ownership

| Item | Owner or interface | Test |
|---|---|---|
| Wallet balances | Economy service (single writer) | Concurrency tests; never negative |
| Receipts | Platform store is the source of truth | Recorded valid, forged, replayed and refunded receipts |
| Price and reward rules | Live-ops configuration | Rule table tests, including event windows |
| Ledger | Economy service | Sum of entries equals each balance; sources minus sinks equals total |

#### Failure path

```mermaid
sequenceDiagram
    participant P1 as Request 1
    participant P2 as Request 2
    participant W as Wallet
    P1->>W: Spend 100 gems with tx T1
    P2->>W: Spend 100 gems with tx T2
    W->>W: Atomic check and debit for T1 leaves 400
    W->>W: Atomic check and debit for T2 leaves 300
    P1->>W: Retry T1
    W-->>P1: Already applied so no second debit
```

#### Where the tests attach

- **Wallet:** 50 parallel spends from a balance of 500; at most 5 succeed.
- **Receipt validator:** same receipt twice, in two sessions at once; one credit.
- **Ledger:** rebuild every balance from the ledger and compare.
- **Rules:** rewards claimed twice, outside the event window and with a manipulated client clock.

### 8.8 Second case study: playing a protected stream

> A shorter, composite example for the media side. Names are illustrative.

```mermaid
sequenceDiagram
    participant P as Player
    participant E as Entitlement service
    participant C as CDN
    participant D as DRM licence server
    P->>E: Request playback
    E-->>P: Signed manifest URL if subscribed and in region
    P->>C: Get manifest and segments
    C-->>P: Encrypted segments
    P->>D: Request licence
    D-->>P: Licence with expiry and output rules
    P->>E: Heartbeat for stream limit and quality telemetry
```

| What can go wrong | How to test |
|---|---|
| Not subscribed or wrong region still plays | Reuse a signed URL from another account or region, and after expiry |
| Licence fails on one device or DRM system | Device matrix; expiry mid-playback; offline licence |
| Rebuffering when bandwidth drops | Shaped bandwidth profiles; assert rebuffering ratio and quality switches |
| CDN node slow or failing | Fault injection; the player moves to another source |
| Stream limit bypassed or stuck | Parallel sessions; kill the app and check the slot is released |

## 9. Interview Questions with Answers

### Q1. How would you test a multiplayer game?

**Answer:** I separate what can be deterministic from what cannot. Game logic and the server get deterministic simulation tests and replay, so a recorded session can be rerun on a new build. Networking is tested with emulated latency, jitter and packet loss, and with reconnect and disconnect cases. Headless bots play many sessions to find crashes, soft locks and balance outliers, and run as a load test before launch. The server is authoritative, so I test that tampered input (impossible speed, damage or fire rate) is rejected and flagged. Fun and feel still need human playtesting, so exploratory sessions stay in the plan.

### Q2. How do you test a virtual economy and in-app purchases?

**Answer:** With invariants and concurrency. Currency and items in the system must equal what sources created minus what sinks destroyed, and no item exists in two places. I run many parallel trades and reward claims, including the same item offered to two buyers, and assert the invariants. For purchases: receipts are validated server-side, crediting is idempotent, restore works, refunds and chargebacks reverse the entitlement, and a store outage degrades safely. The same invariants run as production monitors, since exploits are often found by players first.

### Q3. How would you test a video streaming platform?

**Answer:** Around quality of experience and devices. I automate playback under controlled bandwidth profiles and measure startup time, rebuffering ratio and bitrate, and verify the player switches quality up and down. DRM gets a licence test per supported device and DRM system, including expiry, offline rules and concurrent stream limits. Regional rules and entitlements are tested from each region, with and without a subscription. Subtitles, audio tracks and ad breaks are checked for presence and sync. Because the device list is long, I keep a tiered device matrix, and synthetic monitoring by region in production.

### Practice prompts (answer aloud)

1. Players found a way to duplicate an item. How do you contain it, and which invariant would have caught it?
2. Rebuffering doubled after a release, on smart TVs only. How do you investigate and what do you add to the tests?
