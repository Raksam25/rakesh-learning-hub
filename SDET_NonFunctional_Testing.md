# SDET Non-Functional Testing

*Last updated: 2026-12-03.*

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

> Only test systems you own or have written authorization to test. Scanning someone else's system is illegal in many places, and penetration testing is a separate, authorized discipline. This section covers what an SDET builds into the delivery pipeline.

### 2.1 The Layers of Security Testing

| Layer | Question | Examples |
|---|---|---|
| **SAST** (static application security testing) | Does the source code contain risky patterns? | SonarQube, Semgrep, CodeQL |
| **SCA** (software composition analysis) | Do our dependencies have known vulnerabilities? | Dependabot, OWASP Dependency-Check, Snyk, Trivy |
| **Secrets scanning** | Did anyone commit a key or password? | gitleaks, TruffleHog, platform secret scanning |
| **Container and IaC scanning** | Are images and infrastructure definitions misconfigured or outdated? | Trivy, Grype, Checkov |
| **DAST** (dynamic application security testing) | Does the *running* application have exploitable weaknesses? | OWASP ZAP, Burp Suite |
| **Security-focused functional tests** | Do authentication, authorization and validation behave correctly? | Your REST Assured or Playwright suites |
| **Fuzzing and property-based API tests** | What happens with unexpected input? | Schemathesis, Jazzer, built-in framework fuzzers |
| **Penetration testing** | Can a skilled attacker chain weaknesses? | Specialist or external team, scheduled |

Automated scanners find known classes of problem. They do **not** find business-logic flaws such as "a user can apply the same coupon twice", and those are where tests you write add the most value.

### 2.2 What to Test: OWASP Top 10 and API Security Top 10

OWASP publishes a Top 10 for web applications and a separate **API Security Top 10**. Check the current edition of each, because the lists are revised. The risks most relevant to a test suite:

| Risk | Test idea |
|---|---|
| **Broken access control**, including object-level authorization (IDOR / BOLA) | Log in as user A, request user B's resource by ID; expect 403 or 404 and no data |
| **Broken function-level authorization** | A normal user calls an admin endpoint; expect 403 |
| **Authentication failures** | Weak password accepted, no lockout or throttling, session not invalidated on logout, token still valid after password change |
| **Injection** (SQL, command, template) | Send quotes, SQL fragments and script tags in every input; expect rejection or safe handling, never a stack trace or changed data |
| **Cryptographic failures and data exposure** | HTTP not redirected to HTTPS, sensitive fields in responses or logs, secrets in URLs |
| **Security misconfiguration** | Missing security headers, verbose error pages, default credentials, open admin consoles, permissive CORS |
| **Unrestricted resource consumption** | No rate limit on login or expensive endpoints, no page-size cap, huge payloads accepted |
| **Unrestricted access to sensitive business flows** | Automated abuse of sign-up, booking or voucher flows |
| **Server-side request forgery (SSRF)** | A URL-taking parameter accepts internal addresses |
| **Vulnerable and outdated components** | The SCA scan finds a known vulnerability |
| **Insufficient logging and monitoring** | A failed-login burst or a forbidden access attempt produces a log entry and an alert |

### 2.3 Authorization Tests in Your API Suite

```java
@Test
void userCannotReadAnotherUsersOrder() {
    String tokenA = auth.loginAs("user-a");
    String orderOfB = orders.createFor("user-b");            // created via API as user B

    given().auth().oauth2(tokenA)
    .when().get("/orders/{id}", orderOfB)
    .then().statusCode(anyOf(is(403), is(404)))               // reveal nothing about existence
           .body("email", nullValue());                       // and leak no data
}

@Test
void expiredOrTamperedTokenIsRejected() {
    given().auth().oauth2(tamper(validToken()))
    .when().get("/orders")
    .then().statusCode(401);
}
```

Build an **authorization matrix**: rows are roles (anonymous, user, other user, admin), columns are endpoints, cells are the expected status. Generate the tests from the matrix so a new endpoint without an entry fails the build.

**Other token checks:** expired token, missing token, a token for the wrong audience or tenant, a token whose signature was altered, and (for JWT) that the server rejects unsigned tokens.

### 2.4 Browser-Side and Header Checks

Check the response headers of key pages in one parameterized test:

| Header | Purpose |
|---|---|
| `Strict-Transport-Security` | Force HTTPS |
| `Content-Security-Policy` | Limit where scripts and resources can load from (reduces XSS impact) |
| `X-Content-Type-Options: nosniff` | Stop MIME sniffing |
| `Cookie` flags `Secure`, `HttpOnly`, `SameSite` | Protect session cookies |
| `X-Frame-Options: DENY` or CSP `frame-ancestors` | Prevent clickjacking by blocking framing |
| `Referrer-Policy` | Limit what URL information is sent to other sites |
| `Permissions-Policy` | Disable browser features the app does not need (camera, geolocation) |
| `Cache-Control: no-store` on sensitive pages | Keep personal data out of shared and browser caches |
| CORS (`Access-Control-Allow-Origin`) | Must not be `*` for authenticated APIs |

```ts
test('security headers are present', async ({ request }) => {
  const res = await request.get('/');
  const h = res.headers();
  expect(h['strict-transport-security']).toBeDefined();
  expect(h['x-content-type-options']).toBe('nosniff');
  expect(h['content-security-policy']).toBeDefined();
});
```

### 2.5 DAST in the Pipeline (OWASP ZAP)

ZAP runs as a container against a deployed test environment. Two common modes:

```bash
# Baseline: passive scan, quick, safe to run on every merge
docker run --rm -v "$PWD:/zap/wrk" ghcr.io/zaproxy/zaproxy:stable \
  zap-baseline.py -t https://test.example.com -r zap-report.html

# API scan driven by your OpenAPI definition
docker run --rm -v "$PWD:/zap/wrk" ghcr.io/zaproxy/zaproxy:stable \
  zap-api-scan.py -t https://test.example.com/openapi.json -f openapi -r zap-api.html
```

- **Baseline (passive)** looks at responses without attacking, so it is fast and low-risk.
- **Full or active scans** send attack payloads and can modify data. Run them only against a disposable test environment, never production, and usually nightly.
- Handle **authentication** (a scripted login or a token header) or the scan only sees the login page.
- Tune the results: keep a reviewed **ignore list** with a reason for each entry, and fail the build only on agreed severities. A scan that fails every run on known noise gets disabled.

### 2.6 Shift-Left Security Checklist for a Pipeline

1. **Pre-commit:** secrets scan.
2. **Pull request:** SAST, dependency scan, unit tests of validation and authorization logic.
3. **Build:** container image scan, IaC scan, software bill of materials (SBOM) generated.
4. **Deployed test environment:** authorization matrix tests, header checks, ZAP baseline.
5. **Nightly:** ZAP full scan, fuzzing, dependency re-scan (new vulnerabilities appear after you ship).
6. **Production:** alerts on authentication anomalies, scheduled external penetration tests.

### 2.7 Threat Modeling for Test Design

A short threat-modeling session turns security into test cases. For each data flow ask the **STRIDE** questions: **S**poofing identity, **T**ampering with data, **R**epudiation (no audit trail), **I**nformation disclosure, **D**enial of service, **E**levation of privilege. Each "yes, that could happen" becomes either a test or a documented accepted risk.

### 2.8 Security of the Test Framework Itself

- Keep **credentials and tokens out of the repository**; use the CI secret store and mask them in logs (see [Automation Reference 7.6](SDET_Automation_Reference.md#76-environments-configuration-and-secrets)).
- Test accounts get **least privilege** and never exist in production with real access.
- Reports, screenshots, traces and HAR files can **contain tokens and personal data**; restrict who can open them and set retention.

### 2.9 More Security Tests Worth Writing

A scanner will not write these for you. Each one is small and belongs in the regular API or UI suite.

**Authentication and session**

```java
@Test
void accountIsThrottledAfterRepeatedFailures() {
    for (int i = 0; i < 6; i++) {
        given().body(creds("user-a", "wrong-" + i)).post("/login").then().statusCode(401);
    }
    given().body(creds("user-a", correctPassword())).post("/login")
           .then().statusCode(anyOf(is(423), is(429)));               // locked or rate-limited
}

@Test
void logoutInvalidatesTheToken() {
    String token = auth.loginAs("user-a");
    given().auth().oauth2(token).post("/logout").then().statusCode(204);
    given().auth().oauth2(token).get("/orders").then().statusCode(401);   // not "still works"
}
```

Also test: password change invalidates existing sessions, password reset links are single-use and expire, and the error message for a wrong user and a wrong password is identical (so accounts cannot be enumerated).

**Injection and hostile input.** Send the same set of payloads to every input (query, body, header, path), and assert on *safe behavior*, not on a particular status:

```java
@ParameterizedTest
@ValueSource(strings = {"' OR '1'='1", "\"; DROP TABLE users;--", "<script>alert(1)</script>",
                        "${7*7}", "../../etc/passwd", "A".repeat(100_000)})
void searchHandlesHostileInput(String payload) {
    given().queryParam("q", payload)
    .when().get("/search")
    .then().statusCode(anyOf(is(200), is(400), is(413)))                 // never 500
           .body(not(containsString("SQLException")))                    // no stack trace or SQL text
           .body(not(containsString("<script>alert(1)</script>")));      // not reflected unescaped
}
```

For SQL injection, also check that **data did not change** and that an injected delay (`'; WAITFOR DELAY ...`) does not make the response slower. Use a tool like Schemathesis to generate this kind of input from your OpenAPI file.

**Rate limiting and resource abuse.** Call a login or expensive endpoint in a tight loop and assert the API returns `429` at some point, with a `Retry-After` header. Send a page-size of 1,000,000 and a very large body and expect a clean `400` or `413`.

**SSRF.** For any endpoint that takes a URL (webhook, image import, link preview), send addresses the server must refuse: `http://localhost`, `http://127.0.0.1`, a private range such as `http://10.0.0.5`, the cloud metadata address `http://169.254.169.254/`, and a non-HTTP scheme such as `file:///etc/passwd`. Expect `400` for each, and check that a public URL that *redirects* to an internal one is also refused.

**CSRF and cookies.** A state-changing request sent without the anti-CSRF token, or with a foreign `Origin`, must be rejected; session cookies carry `Secure`, `HttpOnly` and `SameSite`.

**Business-logic abuse** (no scanner finds these):
- Apply a single-use coupon twice, and **concurrently**: fire ten parallel redemptions and assert exactly one succeeds (a race condition).
- Send a negative quantity, a zero price, or a client-supplied `price` field; the server must recompute from its own catalog.
- Skip a step: call "confirm order" without "pay", or reuse an old checkout session.
- Change an immutable field (`userId`, `role`, `isAdmin`) in an update body (**mass assignment**) and expect it to be ignored or rejected.

### 2.10 Worked Example: Security Approach for a Payments API

*Interview prompt: "Design the security-testing approach for a REST API that handles payments, from commit to production."* A structured answer:

**1. Start from threats and obligations.** List the assets (card or token data, account balances, personal data), the actors (customer, merchant, support agent, attacker, partner system) and the obligations (PCI DSS scope, data-protection law, partner contracts). Run a STRIDE session ([2.7](#27-threat-modeling-for-test-design)) on the payment flow and turn every credible threat into a test or an accepted-risk entry.

**2. Reduce scope first.** The cheapest card data to protect is data you never hold. Use the provider's **hosted fields or tokenization** so card numbers never reach your servers; tests then use the provider's **test card numbers**, never real ones. Assert that card-like numbers (a Luhn-valid 13 to 19 digit pattern) never appear in API responses, logs or test artifacts.

**3. Layer the checks across the pipeline**

| Stage | Checks |
|---|---|
| Pre-commit and pull request | Secrets scan; SAST (Semgrep/CodeQL) with rules for crypto and injection; dependency scan (SCA); unit tests of validation and authorization rules |
| Build | Container image and IaC scan; SBOM; signed artifacts |
| Test environment (against the provider sandbox) | Authorization matrix tests; the tests in [2.9](#29-more-security-tests-worth-writing); security header checks; authenticated ZAP API scan from the OpenAPI file |
| Nightly | ZAP active scan on a disposable environment; fuzzing; re-run dependency scan |
| Production | Alerting on authentication and fraud anomalies, scheduled external penetration tests |

**4. Payment-specific tests**
- **Idempotency:** repeat a `POST /payments` with the same idempotency key (and with network retries simulated) and assert exactly one charge.
- **Amount and currency tampering:** the client cannot change the amount between "create" and "capture".
- **Webhook authenticity:** a callback with a missing or invalid signature is rejected; replaying an old valid callback is rejected.
- **Authorization:** one merchant cannot read or refund another merchant's payments; refunds above the captured amount are refused; refund and capture rights are separate roles.
- **Transport and secrets:** TLS only, no secrets in URLs, rotated keys, and no credentials in test code.
- **Auditability:** every payment state change writes an audit record, and a forbidden attempt raises an alert.

**5. Evidence and cadence.** PCI DSS expects regular vulnerability scanning and penetration testing (check the current version and your assessor's requirements), so keep the scan reports, fix tracking and retest results as audit evidence, and agree a fix-time target per severity.

**6. Measure it.** Time to fix by severity, open findings by age, percent of endpoints with an authorization-matrix entry, and escaped security defects. Report them next to the other quality metrics ([Quality Leadership 2](SDET_Quality_Leadership.md#2-quality-metrics)).

### 2.11 Triaging a Scan with Hundreds of Findings

A worked answer for "the scanner reports 300 findings":

1. **Deduplicate.** Group by rule and location; 300 results are often 30 distinct issues repeated across pages or dependencies.
2. **Classify each group:** true positive, false positive, or "true but not exploitable here" (for example a vulnerable library function your code never calls).
3. **Rank by risk,** not by the scanner's label: how exploitable is it, is it internet-facing, is authentication needed, and what data or action does it expose? A medium finding on the payment endpoint can outrank a high one in an internal tool.
4. **Decide per group:** fix now, schedule with an owner and date, accept the risk (written, with an expiry), or suppress as a false positive **with a reason and a review date**.
5. **Set the gate for the future.** Baseline the accepted findings and fail the build only on **new** findings at agreed severities (for example new critical or high). A gate that fails on old noise gets switched off.
6. **Re-scan,** because new vulnerabilities appear in dependencies after you ship, and track the trend, not just the count.

### 2.12 Common Interview Questions

- *How would you add security testing to a CI/CD pipeline?* Layered: secrets and dependency scanning early, SAST on pull requests, container scanning at build, authorization tests and a ZAP baseline on the test environment, deeper scans nightly, and production monitoring.
- *SAST vs DAST?* SAST reads source code without running it (early, precise location, false positives). DAST attacks the running application (finds runtime and configuration issues, no source location).
- *What is IDOR and how do you test it?* Accessing another user's object by changing an identifier. Create data as user B, request it as user A, expect 403 or 404 and no data.
- *Scanner reports hundreds of findings. What do you do?* Triage by severity and exploitability, deduplicate, mark confirmed false positives with a reason, fix or accept the rest with an owner and date, and gate only on agreed severities.
- *What can a scanner not find?* Business-logic flaws and many authorization problems, which need purpose-written tests.
- *Which headers would you assert?* HSTS, CSP, `X-Content-Type-Options`, framing protection (`X-Frame-Options` or `frame-ancestors`), `Referrer-Policy`, secure cookie flags, and a CORS policy that is not `*` for authenticated APIs ([2.4](#24-browser-side-and-header-checks)).
- *How do you test for business-logic flaws?* Write tests for abuse cases: double redemption (including concurrent), negative or tampered amounts, skipped workflow steps, and mass assignment ([2.9](#29-more-security-tests-worth-writing)).
- *Design security testing for a payments API.* Threat-model first, cut scope with tokenization, layer the checks across the pipeline, add payment-specific tests (idempotency, tampering, webhook signatures, authorization), and keep audit evidence ([2.10](#210-worked-example-security-approach-for-a-payments-api)).
- *How do you stop an unreliable security gate being ignored?* Baseline known findings and fail only on new ones at agreed severities ([2.11](#211-triaging-a-scan-with-hundreds-of-findings)).

---

## 3. Accessibility Testing

### 3.1 Standards in Brief

- **WCAG** (Web Content Accessibility Guidelines), currently **2.2**, has levels **A, AA and AAA**. Most laws and contracts require **AA**.
- The four principles, **POUR**: **P**erceivable, **O**perable, **U**nderstandable, **R**obust.
- Accessibility is also a legal matter in many regions (for example the European Accessibility Act and the ADA in the United States), so ask your compliance team which standard applies.

### 3.2 Automated Checks

Automated tools catch a **minority of issues** (commonly cited as around a third): missing alt text, low color contrast, missing form labels, invalid ARIA, duplicate IDs. They cannot judge whether alt text is meaningful or whether the focus order makes sense.

**axe with Playwright:**

```ts
import AxeBuilder from '@axe-core/playwright';

test('checkout page has no WCAG A/AA violations', async ({ page }) => {
  await page.goto('/checkout');
  const results = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag22aa'])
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
import { check, sleep } from 'k6';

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
  },
};

export default function () {
  const res = http.get(`${__ENV.BASE_URL}/api/products`);
  check(res, { 'status is 200': (r) => r.status === 200 });
  sleep(1);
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

- **Core Web Vitals:** LCP (loading), INP (responsiveness) and CLS (visual stability). Thresholds are published by Google; check the current values.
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

```yaml
# Toxiproxy: add 3 s latency and 10% timeouts between the service and its database
toxics:
  - { name: slow_db, type: latency, attributes: { latency: 3000, jitter: 500 } }
  - { name: flaky_db, type: timeout, attributes: { timeout: 0 }, toxicity: 0.1 }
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

SELECT MD5(STRING_AGG(id::text || status || amount::text, ',' ORDER BY id)) FROM orders;  -- checksum
```

**Special cases:** character-set changes (check accents and emoji), time-zone and precision changes (decimals, timestamps), **soft-deleted and archived rows**, large objects, sequences and identity columns after load, and **zero-downtime** approaches (expand and contract: add new columns, dual-write, backfill, switch reads, remove old). For the last, test that **old and new application versions both work** against the intermediate schema.

### 8.4 Interview Questions with Model Answers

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
