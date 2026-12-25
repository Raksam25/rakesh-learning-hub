# SDET Non-Functional Testing

*Last updated: 2026-12-25.*

> Lead SDET / Test Architect topics beyond "does it work": security, accessibility, visual regression, performance beyond JMeter, other quality attributes, and resilience, localization and data-migration testing in depth. For test strategy and environments see [SDET_Framework_Design.md](SDET_Framework_Design.md); for JMeter see [SDET_Automation_Reference.md section 8](SDET_Automation_Reference.md#8-performance-testing-with-jmeter).

## Table of Contents
1. [Making Non-Functional Requirements Testable](#1-making-non-functional-requirements-testable)
2. [Security Testing](#2-security-testing)
3. [Accessibility Testing](#3-accessibility-testing)
4. [Visual Regression Testing](#4-visual-regression-testing)
5. [Performance Testing with k6, Gatling and Locust](#5-performance-testing-with-k6-gatling-and-locust)
6. [Other Quality Attributes](#6-other-quality-attributes)
7. [Where Each Check Runs in the Pipeline](#7-where-each-check-runs-in-the-pipeline)
8. [Resilience, Localization and Data Migration in Depth](#8-resilience-localization-and-data-migration-in-depth)

---

## 1. Making Non-Functional Requirements Testable

"The system must be fast and secure" cannot be tested. A non-functional requirement (NFR) becomes testable when it has a **measure, a threshold, a condition and a way to check it**.

| Vague | Testable |
|---|---|
| "Fast" | p95 latency of `GET /search` under 400 ms at 200 requests per second, on the production-sized dataset |
| "Secure" | No critical or high findings from the dependency and container scan; every endpoint rejects another user's object with 403 or 404 |
| "Accessible" | No WCAG 2.2 AA violations from the automated scan on the 10 key pages, plus a manual keyboard and screen-reader pass each release |
| "Reliable" | 99.9% of checkout requests succeed over 30 days (see the SLO discussion in [Framework Design section 9.7](SDET_Framework_Design.md#97-slos-and-what-an-sdet-contributes)) |
| "Works on all browsers" | The supported-browser matrix is written down, and the critical journeys pass on every browser in it |

Architect habit: **write the NFR, the measurement, the owner and the pipeline stage** together. If there is no automated check or alert, it is a wish and not a requirement.

---

## 2. Security Testing

> The full guide is on its own page: [SDET_Security_Testing.md](SDET_Security_Testing.md), with a practice app, tests, scanners and answers. This is the summary.

| Do this | Details |
|---|---|
| **Permission tests with two ordinary users** and a matrix of roles and endpoints | [Access Control](SDET_Security_Testing.md#5-access-control) |
| **Sign-in, session and token tests** | [Sign-in, Sessions and Tokens](SDET_Security_Testing.md#6-sign-in-sessions-and-tokens) |
| **Hostile input** in every field, file and address | [Injection, XSS, SSRF, Uploads and Redirects](SDET_Security_Testing.md#8-injection-xss-ssrf-uploads-and-redirects) |
| **Abuse of business rules:** races, prices, skipped steps | [Business Abuse](SDET_Security_Testing.md#9-business-abuse) |
| **Scanners** for code, dependencies, secrets and the running app | [Scanners: What They Find and Miss](SDET_Security_Testing.md#13-scanners-what-they-find-and-miss) |
| **A threat modeling hour** for each new feature | [Threat Modeling](SDET_Security_Testing.md#3-threat-modeling-for-test-design) |

**Remember:** a clean scan does not mean a safe product. Scanners do not know who may see which record.

---

## 3. Accessibility Testing

### 3.1 Standards in Brief

- **WCAG** (Web Content Accessibility Guidelines), currently **2.2**, has levels **A, AA and AAA**. Most laws and contracts require **AA**.
- The four principles, **POUR**: **P**erceivable, **O**perable, **U**nderstandable, **R**obust.
- Accessibility is also a legal matter in many regions (for example the European Accessibility Act and the ADA in the United States). The version can differ from the latest: the ADA Title II rule for state and local government uses WCAG **2.1** AA, with compliance dates in April 2027 and April 2028. So ask your compliance team which standard applies.

### 3.2 Automated Checks

Automated tools catch a **minority of issues** (commonly cited as around a third): missing alt text, low color contrast, missing form labels, invalid ARIA, duplicate IDs. They cannot judge whether alt text is meaningful or whether the focus order makes sense.

**axe with Playwright:**

```ts
import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

test('checkout page has no WCAG A/AA violations', async ({ page }) => {
  await page.goto('/checkout');
  const results = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'])   // tags are not cumulative
    .exclude('#third-party-chat')          // out-of-our-control widget, documented
    .analyze();
  expect(results.violations).toEqual([]);
});
```

**axe with Selenium (Java):** Deque's `axe-selenium` integration runs the same engine: `new AxeBuilder().analyze(driver)` and asserts on the violations. Other options: **Lighthouse** (accessibility score, also in CI), **pa11y** (command line) and component-level checks in Storybook.

Practical points:
- Run the scan on **every key page and key state** (open modal, error state, expanded menu), not just on page load.
- To avoid blocking the whole team on day one, **record the current violations as a baseline** and fail only on *new* ones, while a backlog burns down the old ones.
- Report violations with the rule ID, the element and the help link so developers can fix them without research.

### 3.3 Manual Checks That Automation Cannot Replace

| Check | How |
|---|---|
| **Keyboard only** | Complete the main journey using Tab, Shift+Tab, Enter, Space and arrows; focus is always visible, never trapped, in a logical order |
| **Screen reader** | NVDA or JAWS on Windows, VoiceOver on macOS and iOS, TalkBack on Android; headings, landmarks, labels and announcements make sense |
| **Zoom and reflow** | Zoom to 200–400% and a narrow viewport; no loss of content or horizontal scrolling |
| **Color and contrast** | Information is not conveyed by color alone |
| **Motion and timing** | Animations can be paused; time limits can be extended |
| **Forms and errors** | Errors are announced, tied to the field and explain how to fix them |

You can encode some of these as automated tests too, for example that every interactive element is reachable with Tab (`page.keyboard.press('Tab')` in a loop and checking `document.activeElement`).

### 3.4 Accessibility-Friendly Locators

Playwright's role-based locators (`getByRole`, `getByLabel`) only work when the page has proper roles and labels, so a suite built on them **doubles as an accessibility smoke test**: if a test cannot find a button by its accessible name, a screen-reader user probably cannot either (see [Automation Reference 2.4](SDET_Automation_Reference.md#24-locators-and-auto-waiting)).

### 3.5 Common Interview Questions

- *Can accessibility be fully automated?* No. Automation covers rule-based issues; keyboard, screen-reader and usability judgment need manual testing.
- *How do you introduce accessibility checks to an existing app with many violations?* Baseline the current violations, fail on new ones, and prioritize fixing the key journeys first.
- *What is WCAG AA and who decides which level you need?* The mid conformance level; the legal and contractual requirement decides, and AA is the usual target.

---

## 4. Visual Regression Testing

### 4.1 What It Catches

Functional assertions check the DOM, so a page can pass every test while a CSS change overlaps the checkout button. Visual tests compare **screenshots against an approved baseline** and flag differences.

### 4.2 Playwright Built-In Screenshots

```ts
test('product page looks right', async ({ page }) => {
  await page.goto('/product/42');
  await expect(page).toHaveScreenshot('product.png', {
    fullPage: true,
    animations: 'disabled',
    mask: [page.locator('.price-ticker'), page.locator('[data-test=timestamp]')],
    maxDiffPixelRatio: 0.01,
  });
});
```

- The first run creates the baseline; later runs compare. Update baselines deliberately with `npx playwright test --update-snapshots` and review the image diff in the pull request like any other change.
- Baselines are **specific to browser, operating system and rendering**. Generate and compare them **in the same container image used in CI**, or fonts and anti-aliasing will produce false failures between a laptop and the build server.

### 4.3 Keeping Visual Tests Stable

| Cause of noise | Fix |
|---|---|
| Animations and transitions | Disable animations; wait for the page to settle |
| Dynamic data (dates, prices, ads, avatars) | Mock or seed the data, or mask those regions |
| Fonts and rendering differences | Run in one pinned container; wait for fonts to load |
| Viewport differences | Fix the viewport size per test |
| Lazy-loaded images | Scroll or wait for the network to go idle before capture |
| Whole-page snapshots | Prefer component or section snapshots; smaller scope, smaller diffs |

### 4.4 Tool Options

| Tool | Approach |
|---|---|
| Playwright `toHaveScreenshot` | Pixel comparison in your repo; free, no service |
| **Percy**, **Chromatic** | Hosted service: captures snapshots, shows diffs in a review UI, integrates with pull requests; Chromatic is built around Storybook |
| **Applitools** | Hosted service using AI-based comparison that tries to ignore irrelevant rendering differences and flag meaningful ones |
| **BackstopJS** | Open-source, configuration-driven screenshot comparison |

Choose pixel diffing when you control the environment and want no cost; choose a hosted service when many people review visual changes or when cross-browser rendering variation causes too much noise.

### 4.5 Common Interview Questions

- *Why are visual tests flaky and how do you fix it?* Rendering depends on fonts, OS, animation and data. Pin the container, disable animation, control data, mask dynamic regions and scope snapshots narrowly.
- *Who approves a changed baseline?* The reviewer of the pull request, after looking at the diff image. Never auto-accept.
- *Visual regression vs functional UI test?* Functional tests check behavior and content; visual tests check how it renders. They are complementary.

---

## 5. Performance Testing with k6, Gatling and Locust

JMeter concepts (test types, percentiles, correlation, distributed runs) are in [Automation Reference section 8](SDET_Automation_Reference.md#8-performance-testing-with-jmeter). This section adds the code-first tools that fit modern pipelines and the architect-level questions.

### 5.1 Choosing a Tool

| Tool | Script language | Strengths | Trade-offs |
|---|---|---|---|
| **JMeter** | GUI/XML (plus Groovy) | Mature, many protocols, big community | Heavier, XML scripts diff poorly in code review |
| **k6** | JavaScript (runs on a Go engine, not Node) | Small, scripts are code, thresholds that fail the build, good CI fit | Fewer protocols than JMeter; some npm libraries do not work |
| **Gatling** | Scala, Java, Kotlin or JavaScript DSL | Efficient, readable reports, good for HTTP and WebSocket | Learning curve for the DSL |
| **Locust** | Python | Easy to write user behavior in plain Python, distributed mode | Per-user Python cost makes very high load more expensive |

Choose by **team language, protocol needs and how the results feed your pipeline**. Do not choose by benchmark alone.

### 5.2 A k6 Script with Thresholds

```js
import http from 'k6/http';
import { check } from 'k6';

export const options = {
  scenarios: {
    browse: {
      executor: 'ramping-arrival-rate',     // open model: fixed arrival rate, not fixed users
      startRate: 5, timeUnit: '1s',
      preAllocatedVUs: 50, maxVUs: 200,
      stages: [
        { target: 50, duration: '2m' },     // ramp up
        { target: 50, duration: '5m' },     // hold
        { target: 0,  duration: '1m' },     // ramp down
      ],
    },
  },
  thresholds: {                              // the run FAILS if these are broken
    http_req_failed:   ['rate<0.01'],
    http_req_duration: ['p(95)<500', 'p(99)<1200'],
    dropped_iterations: ['count<10'],        // k6 ran out of VUs and could not keep the rate
  },
};

export default function () {
  const res = http.get(`${__ENV.BASE_URL}/api/products`);
  check(res, { 'status is 200': (r) => r.status === 200 });
  // no sleep(): the arrival-rate executor already paces the iterations
}
```

Run it with `k6 run -e BASE_URL=https://test.example.com script.js`. A non-zero exit code on a broken threshold lets a CI job gate on performance.

### 5.3 Workload Models: Open vs Closed

- **Closed model:** a fixed number of virtual users, each waits for a response before the next request. When the system slows, the *request rate drops*, which can hide the problem.
- **Open model:** requests arrive at a fixed rate regardless of how slow the system is, like real internet traffic. When the system slows, the queue grows and the latency shows it.
- Use an **open model** (arrival-rate executors in k6, injection profiles in Gatling) when you want to know whether the system can sustain a given request rate. This also avoids **coordinated omission**, where a slow response delays the next measured request and the tool under-reports bad latency.

### 5.4 Types of Performance Test

| Type | Goal | Shape |
|---|---|---|
| **Smoke** | Confirm the script and system work | Minimal load, a minute |
| **Load** | Behavior at expected peak | Ramp to expected load, hold |
| **Stress** | Find the breaking point and how it fails | Ramp past expected load |
| **Spike** | Recovery from sudden bursts | Sharp jump and drop |
| **Soak (endurance)** | Memory leaks, connection exhaustion, slow degradation | Moderate load for hours |
| **Breakpoint / capacity** | The maximum sustainable throughput | Increase steadily until a threshold fails |

### 5.5 What to Measure

- **Latency percentiles** (p50, p95, p99), not averages, because averages hide the slow tail that users notice.
- **Throughput** (requests per second) and **error rate**.
- **Saturation of resources** on the system under test: CPU, memory, connection pools, thread pools, queues, database load. The **RED** method (Rate, Errors, Duration) for services and the **USE** method (Utilization, Saturation, Errors) for resources are useful checklists.
- A load result without **server-side metrics** only says *that* it is slow, not *why*. Correlate the test timeline with dashboards and traces.

### 5.6 Performance Testing as an Architect Practice

1. **Set budgets** from user expectations and SLOs (for example p95 under 400 ms), not from what the system currently does.
2. **Run a small performance check on every merge** (a short smoke at low load with thresholds) to catch regressions early, and a **full load test on a schedule or before release** in a production-like environment (see [Framework Design section 8](SDET_Framework_Design.md#8-test-environments-and-test-data-at-scale)).
3. **Use production-like data volume**; a query that is fast on a small table may not be at scale.
4. **Compare against a baseline** from the last good run, and keep the history to see trends.
5. **Isolate the system under test** and account for noisy neighbors; shared infrastructure gives unreliable results.
6. **Capacity planning:** find the throughput at which p95 breaks, add headroom for peaks and failures, and turn it into a scaling and cost statement.
7. **Do not load-test third-party systems** you do not own; use virtual services (see [Framework Design 8.4](SDET_Framework_Design.md#84-production-parity-and-third-party-dependencies)).

### 5.7 Front-End Performance

- **Core Web Vitals:** LCP (loading), INP (responsiveness) and CLS (visual stability). "Good" at the 75th percentile of page loads: LCP 2.5 s or less, INP 200 ms or less, CLS 0.1 or less. Google can revise these, so check the current values.
- **Lighthouse CI** can fail a build when a performance, accessibility or best-practice budget is missed.
- Playwright can collect performance entries (`page.evaluate(() => performance.getEntriesByType('navigation'))`) for custom checks, and its tracing helps find slow requests.
- Lab data (Lighthouse) is repeatable but synthetic; **real user monitoring** shows what users experience (see [Framework Design 9.2](SDET_Framework_Design.md#92-techniques)).

### 5.8 Common Interview Questions

- *k6 vs JMeter?* k6 scripts are code that fits version control and pipeline thresholds; JMeter supports more protocols and has a larger ecosystem. Choose by team skills and needs.
- *Why use percentiles?* Averages hide the slow tail; p95 and p99 show what the worst-served users get.
- *Open vs closed workload?* Closed fixes users and under-reports problems when the system slows; open fixes arrival rate and shows queuing.
- *Where does performance testing fit in CI/CD?* A fast check with thresholds on every merge, full load tests on a schedule or release candidate, and production monitoring against the SLO.
- *The test shows p95 of 3 s. What next?* Check the test first (load generator saturated, wrong data), then correlate with server metrics and traces to find the bottleneck: database, thread pool, downstream call or garbage collection.

---

## 6. Other Quality Attributes

| Attribute | What to test | Notes and tools |
|---|---|---|
| **Compatibility** | Supported browsers, devices and operating systems | Base the matrix on real usage analytics; see [Automation Reference 3.5](SDET_Automation_Reference.md#35-cross-browser-strategy) |
| **Localization / internationalization** | Translated text fits layouts, right-to-left languages, date, number and currency formats, Unicode and long names, time zones | **Pseudo-localization** (replace text with accented, longer strings) exposes hard-coded text and overflow before translations exist |
| **Reliability and resilience** | Timeouts, retries, circuit breakers, failover, recovery | Fault injection and chaos experiments; see [Framework Design 9.6](SDET_Framework_Design.md#96-chaos-and-resilience-testing) |
| **Data integrity and migration** | Counts, checksums and sampled records match before and after a migration; rollbacks work | See the DB validation approach in [Automation Reference 5.6](SDET_Automation_Reference.md#56-what-to-validate) |
| **Privacy and compliance** | Personal data is collected only with consent, can be exported and deleted, and does not appear in logs, analytics or lower environments | Tests for data-subject requests, retention jobs and masking |
| **Usability** | Can users complete tasks without help? | Mostly manual: moderated sessions, heuristic review |
| **Installability, upgrade and backward compatibility** | Upgrade from the previous version keeps data and settings; old API clients keep working | Version-matrix tests and consumer contracts (see [Framework Design section 7](SDET_Framework_Design.md#7-contract-testing-with-pact)) |
| **Observability** | The right logs, metrics and traces exist for failures | Test that a forced error appears in logs and raises the expected alert (see [SDET_Observability.md](SDET_Observability.md)) |
| **AI-specific quality** | Hallucination, bias, safety and robustness | See [Automation Reference 9.7-9.12](SDET_Automation_Reference.md#97-why-testing-ai-is-different) |

---

## 7. Where Each Check Runs in the Pipeline

| Check | Pull request | Merge | Nightly | Release | Production |
|---|---|---|---|---|---|
| Secrets, dependency and SAST scans | Yes | Yes | Dependency re-scan | Yes | Alerting on new CVEs |
| Container and IaC scan | | Yes | Yes | Yes | |
| Authorization and header tests | A subset | Yes | | Yes | |
| ZAP baseline | | Yes | | | |
| ZAP full or active scan, fuzzing | | | Yes (test environment only) | | |
| Accessibility scan (axe) | Key pages | Yes | Full site | Yes + manual pass | |
| Visual regression | Changed components | Yes | Cross-browser | Yes | |
| Performance smoke with thresholds | | Yes | | | |
| Full load, stress and soak | | | Yes (scheduled) | Yes | |
| Synthetic monitoring and SLO alerts | | | | | Continuous |

Adjust this to your pipeline speed: the more often a check runs, the faster and less flaky it must be (the same rule as in [Framework Design 1.5](SDET_Framework_Design.md#15-shift-left-and-where-each-check-runs)).

---

## 8. Resilience, Localization and Data Migration in Depth

> Section 6 lists these attributes in one line each. This section gives the approach and the model answers expected at lead and architect level.

### 8.1 Resilience Testing

Resilience means the system keeps serving, or fails in a controlled way, when a dependency is slow, wrong or gone. Test the **failure behaviour**, not only the happy path.

| Pattern under test | What to verify | How to inject the fault |
|---|---|---|
| **Timeouts** | Every outbound call has a timeout shorter than the caller's own deadline | Delay a dependency with WireMock, Toxiproxy or a service-mesh fault |
| **Retries with backoff and jitter** | Retries happen only for safe, transient errors; the count is capped; the operation is **idempotent** | Return 503 twice, then 200; assert the call count and a single side effect |
| **Circuit breaker** | After N failures it opens, fails fast, then half-opens and recovers | Fail a dependency, watch the state metric, restore it |
| **Bulkhead / rate limit** | One slow dependency cannot exhaust all threads or connections | Slow one downstream and confirm unrelated endpoints stay fast |
| **Fallback / graceful degradation** | A cached or reduced response is served, and the user sees a clear message | Disable the recommendation service; checkout still works |
| **Failover and recovery** | Traffic moves to a healthy node or region; no data is lost; recovery time is within the target | Kill a pod, node or database primary in a test environment |
| **Back-pressure** | A slow consumer or a traffic spike does not crash the service | Load above capacity and check it sheds load with 429/503 |

```bash
# Toxiproxy: the service connects to port 15432 instead of the database's 5432
toxiproxy-cli create -l 0.0.0.0:15432 -u db:5432 orders_db
# 3 s latency (plus or minus 0.5 s) on every connection
toxiproxy-cli toxic add -n slow_db -t latency -a latency=3000 -a jitter=500 orders_db
# 10% of connections hang: no data gets through (timeout=0 never closes them)
toxiproxy-cli toxic add -n hung_db -t timeout -a timeout=0 --toxicity 0.1 orders_db
# recover
toxiproxy-cli toxic remove -n slow_db orders_db
toxiproxy-cli toxic remove -n hung_db orders_db
```

**Chaos experiments follow the scientific method:** state a **steady-state hypothesis** ("checkout success stays above 99.5%"), inject **one** fault with a limited **blast radius**, observe, and have an **abort condition**. Start in a test environment, then move to production behind feature flags with the team watching. Tools: Chaos Mesh, LitmusChaos, Gremlin, AWS Fault Injection Service. See [Framework Design 9.6](SDET_Framework_Design.md#96-chaos-and-resilience-testing).

**Targets to agree and measure:** **RTO** (how long recovery may take) and **RPO** (how much data loss is acceptable). A backup you have not restored in a drill is not a backup, so schedule **restore tests**.

### 8.2 Localization (l10n) and Internationalization (i18n)

i18n is building the product so it *can* support many locales. l10n is adapting it for one locale. Most defects are i18n defects found late.

| Area | Typical defect | Test |
|---|---|---|
| **Text expansion** | German or Finnish text is 30% longer and truncates or overflows | Pseudo-localization (`[!!! Ĥéļļö Ŵöŕļď !!!]`) and long-string checks |
| **Hard-coded strings** | English appears in a translated screen | Pseudo-localization shows every string that was not externalised |
| **Right-to-left** | Arabic and Hebrew layouts do not mirror | Visual tests with `dir="rtl"` |
| **Formats** | `1,234.56` vs `1.234,56`; `03/04/2026` means different dates | Assert with the locale's formatter, not hard-coded strings |
| **Currency and rounding** | Wrong symbol, decimals (JPY has none), tax display | Table-driven tests per currency and locale |
| **Time zones and DST** | Booking shown on the wrong day; a missing or repeated hour at the DST change | Run with several time zones; test dates around DST, month end and leap day; store UTC |
| **Unicode** | Names with accents, emoji, combining characters; truncation inside a character | Names such as `Zoë`, `O'Brien`, `李雷`, `Åsa`; test sorting, search and length limits in characters, not bytes |
| **Pluralization and grammar** | "1 items", Russian and Arabic plural forms | Use ICU message format and test each plural category |
| **Input** | Address, phone and postcode formats differ per country | Country-specific validation tests |

```ts
// Playwright: run the same suite per locale and time zone
projects: [
  { name: 'de-DE', use: { locale: 'de-DE', timezoneId: 'Europe/Berlin' } },
  { name: 'ar-EG', use: { locale: 'ar-EG', timezoneId: 'Africa/Cairo' } },
  { name: 'ja-JP', use: { locale: 'ja-JP', timezoneId: 'Asia/Tokyo' } },
]
```
**Strategy:** run full functional suites in one or two locales, and run **locale-sensitive checks** (layout, formats, validation) across all. Use pseudo-localization in the pull-request pipeline so the problem is caught before translations arrive.

### 8.3 Data Migration Testing

A migration moves data between schemas, systems or platforms. The risk is silent loss or corruption, so verification must be **systematic and independent of the migration script**.

**Phases:**

| Phase | Checks |
|---|---|
| **Before** | Profile the source: row counts, nulls, duplicates, orphan keys, invalid formats, volume. Agree the **mapping document** (source field, target field, transformation, default). Decide what is *not* migrated. |
| **Dry runs** | Run on a masked copy of production-sized data. Measure duration, and confirm the migration is **re-runnable** (idempotent) and can resume after failure. |
| **Reconciliation** | Compare source and target: row counts per table, sums of numeric columns, checksums or hashes of key fields, **sampled full-record comparison**, referential integrity, and counts of rejected rows with reasons. |
| **Business validation** | Run real reports and key journeys on migrated data; users verify records they know. |
| **Cut-over** | Rehearse the sequence and timing, the freeze window, smoke tests after switch-over, and the **rollback** plan with the point of no return stated. |
| **After** | Monitor errors and data-quality metrics for days, keep the old system read-only for a period, and reconcile again. |

```sql
-- Reconciliation examples (run against source and target, then diff the results)
SELECT COUNT(*), SUM(amount), COUNT(DISTINCT customer_id) FROM orders;

SELECT o.id FROM orders o
LEFT JOIN customers c ON c.id = o.customer_id
WHERE c.id IS NULL;                         -- orphan check

-- checksum (PostgreSQL). ROW(...)::text keeps NULLs and separates the fields. Do not join columns with ||:
-- one NULL makes the whole row NULL, STRING_AGG skips it, and the lost row goes unnoticed
SELECT MD5(STRING_AGG(ROW(id, status, amount)::text, ',' ORDER BY id)) FROM orders;
```

**Special cases:** character-set changes (check accents and emoji), time-zone and precision changes (decimals, timestamps), **soft-deleted and archived rows**, large objects, sequences and identity columns after load, and **zero-downtime** approaches (expand and contract: add new columns, dual-write, backfill, switch reads, remove old). For the last, test that **old and new application versions both work** against the intermediate schema.

### 8.4 Interview Questions with Answers

**How do you test that a service survives a dependency outage?**
List its dependencies and the expected behaviour for each failure mode (slow, error, down). Inject each fault in a test environment with a fault proxy, and assert the timeout, retry count, circuit-breaker state, fallback response and a single side effect. Confirm the metrics and alerts fire, and that the service recovers without a restart when the dependency returns.

**What is a good chaos experiment?**
One with a steady-state hypothesis expressed as a business metric, a single injected fault, a limited blast radius, an abort condition and an action plan for what to fix. It starts in a test environment and moves to production only when the team trusts monitoring and rollback.

**How do you validate a large data migration?**
Profile the source, write and review a mapping document, run rehearsals on production-sized masked data, and reconcile with counts, sums, checksums, sampled full-record comparisons and orphan checks, using queries independent of the migration code. Validate business reports with users, rehearse cut-over and rollback, and monitor after go-live.

**How would you introduce localization testing to a product that ignored it?**
Start with pseudo-localization in the pull-request pipeline to find hard-coded text and layout overflow, add right-to-left and long-string visual checks, run locale and time-zone projects for locale-sensitive tests, and cover currency, date and plural rules with table-driven tests. Add a release check with native-speaker review for the highest-revenue locales.

**What is the difference between RTO and RPO, and how do you test them?**
RTO is the maximum acceptable time to restore service, RPO the maximum acceptable data loss. Test both with a disaster-recovery drill: fail over or restore from backup, time it, and compare the restored data with the last known good state.
