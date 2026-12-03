# SDET Framework Design

> Lead SDET / Test Architect topics: test strategy (levels, risk-based testing, gates), test data, containers, observability, code quality, microservices testing, contract testing with Pact, and framework design principles. Moved out of [SDET_Java_Reference.md](SDET_Java_Reference.md) §12.

## Table of Contents
1. [Test Strategy](#1-test-strategy)
2. [Test Data Management](#2-test-data-management)
3. [Containerized Testing with Testcontainers](#3-containerized-testing-with-testcontainers)
4. [Observability & Logging in Tests](#4-observability--logging-in-tests)
5. [Test Code Quality (SOLID in Automation)](#5-test-code-quality-solid-in-automation)
6. [Microservices Testing Strategy](#6-microservices-testing-strategy)
7. [Contract Testing with Pact](#7-contract-testing-with-pact)
8. [Framework Design Principles (Lead SDET / Architect Level)](#8-framework-design-principles-lead-sdet--architect-level)

---

## 1. Test Strategy

A **test strategy** answers *what we test, at which level, with which tools, and why*. It is long-lived and changes rarely. A **test plan** applies the strategy to one release or project (scope, schedule, owners, environments). Mixing them up is the most common mistake in architect-level answers.

### 1.1 Test Levels: Pyramid, Trophy and Honeycomb

| Model | Shape | Best for | Core idea |
|---|---|---|---|
| **Pyramid** (Mike Cohn) | Many unit, fewer service/integration, few UI | Monoliths, logic-heavy code | Push each check to the cheapest, fastest level that can catch the bug |
| **Trophy** (Kent C. Dodds) | Static analysis at the base, a few unit, **most integration**, few E2E | Front-end and component-based apps | Integration tests give the best confidence per unit of effort |
| **Honeycomb** (Spotify) | Few implementation-detail tests, **most integrated (service-level) tests**, few integration tests across services | Microservices | A service is the unit of value: test it through its API with its real dependencies stubbed, and verify service-to-service agreements with contract tests |

- The common 70/20/10 split is a **starting heuristic, not a rule**. Pick the shape from where your bugs come from and where tests are cheap, not from a diagram.
- **Anti-pattern: the ice-cream cone.** Many manual and UI tests, few unit tests. Feedback is slow, runs are flaky and failures are hard to localize. A typical fix is to replace UI checks with API checks and to cover the data rules at the unit layer.
- **Anti-pattern: the hourglass.** Plenty of unit and E2E tests but nothing in the middle, so integration bugs are found late.

| Level | Proves | Typical speed | Owner |
|---|---|---|---|
| Static analysis, linting, type checks | Obvious defects, style, known vulnerable patterns | Seconds | Developers |
| Unit | One class or function behaves correctly | Milliseconds | Developers |
| Component / service | One service works through its public API, with dependencies replaced or containerized | Seconds | Developers and SDETs |
| Contract | Two services agree on the interface between them (see [section 7](#7-contract-testing-with-pact)) | Seconds | Both teams |
| Integration | Real infrastructure works together (DB, queue, cache) | Seconds to minutes | SDETs |
| End-to-end | A critical user journey works across the whole system | Minutes | SDETs |
| Non-functional | Performance, security, accessibility, resilience | Varies | SDETs and specialists |

### 1.2 Risk-Based Testing

You can never test everything, so you spend effort where failure is most likely and most costly.

1. **List the features or components** (use the architecture diagram, not just the UI).
2. **Score each one:** `risk = likelihood of failure × impact of failure`. Likelihood rises with complexity, recent change, new technology and a poor defect history. Impact rises with revenue, regulatory exposure, safety and number of users affected.
3. **Map risk to depth:** high risk gets automation at several levels plus exploratory testing and monitoring; low risk gets a smoke check or none.
4. **Review it every release.** Risk moves with the code, so a stale risk matrix is worse than none.

Example for a travel booking system:

| Area | Likelihood | Impact | Depth |
|---|---|---|---|
| Payment capture and refunds | Medium | Very high | Unit, API, contract, DB validation, E2E, production alerts |
| Search and fare display | High (many suppliers) | High | API and contract tests, a few UI checks, synthetic monitoring |
| Profile settings page | Low | Low | One smoke test |

### 1.3 What a Strategy Document Contains

| Section | What to write |
|---|---|
| Objectives | The quality goals in business terms (for example "no payment defects reach production") |
| Scope | In scope, out of scope, and what other teams own |
| Risk assessment | The risk table from 1.2 |
| Test levels and types | Which level covers which risk (the pyramid, trophy or honeycomb you chose, and why) |
| Tooling | Tool per layer, with the reason and the alternative you rejected |
| Environments and data | Which environments exist, how test data is created and cleaned (see [section 2](#2-test-data-management)) |
| Entry and exit criteria | See 1.4 |
| Automation approach | What to automate, what stays manual or exploratory, how flaky tests are handled |
| CI/CD integration | Which suites run on pull request, merge, nightly and before release |
| Metrics and reporting | What you measure and who sees it |
| Roles and responsibilities | Who writes, reviews and fixes each kind of test |
| Risks and mitigations | Test-process risks such as unstable environments or missing test data |

Keep it to a few pages. A strategy nobody reads does not change behavior.

### 1.4 Entry and Exit Criteria and Quality Gates

- **Entry criteria** (when testing may start): build deployed and smoke test green, environment and data ready, requirements or acceptance criteria agreed.
- **Exit criteria** (when testing may stop): no open critical or high defects, agreed pass rate on the regression suite, risk-based coverage met, performance and security checks within thresholds.
- **Quality gates** turn criteria into automation. Examples: a pull request cannot merge if unit tests fail or coverage on **changed lines** drops; a release cannot ship if `can-i-deploy` fails (section 7) or the p95 latency regresses past the agreed budget.
- Gate on things that are **fast and reliable**. A gate on a flaky suite trains people to ignore it or to re-run until it passes.

### 1.5 Shift-Left and Where Each Check Runs

| Stage | Checks | Target time |
|---|---|---|
| Developer machine | Lint, type check, unit tests | Seconds |
| Pull request | Unit, component, contract, a small API smoke | Under about 10 minutes |
| Merge to main | Full API and integration suites, a UI smoke subset | Under about 30 minutes |
| Nightly | Full UI regression, cross-browser, broader performance and security scans | Hours are acceptable |
| Release | Contract `can-i-deploy`, smoke in the target environment, performance baseline | Minutes |
| Production | Synthetic checks, monitoring, feature-flag and canary checks | Continuous |

The times are guidelines. What matters is that **feedback speed matches how often the check runs**: the more often it runs, the faster it must be.

### 1.6 Choosing What to Automate

Automate when a check is **repeated often, stable, deterministic, high-risk and cheap to maintain**. Keep these manual or exploratory: one-off checks, rapidly changing UI, usability and visual judgment, and anything whose automation cost exceeds the cost of running it by hand for the life of the feature. Re-examine this regularly, because maintenance cost is the part teams underestimate.

### 1.7 Common Interview Questions

- *How would you build a test strategy for a new product?* Start with risk and architecture, choose the level for each risk, define gates and environments, then agree metrics. Do not start with a tool.
- *How do you decide the test pyramid for microservices?* Honeycomb: service-level tests dominate, contract tests replace most cross-service E2E, and a handful of E2E journeys remain.
- *Your regression takes 3 hours. What do you do?* Measure first (find the slowest and the flakiest tests), move checks down a level, parallelize and shard, run risk-based subsets per change, and delete tests that no longer earn their cost.
- *How do you know testing is enough?* You do not prove it; you show that the high-risk areas are covered, exit criteria are met, and escaped defects are trending down.

---

## 2. Test Data Management
- **Strategy:** Test data should be independent per test (not shared state that causes order-dependency).
- **Approaches:**
  - DB fixtures / SQL scripts (`@Sql` annotation in Spring)
  - API-based setup (call API to create data → test → teardown via API)
  - Builder pattern for in-memory data
  - Testcontainers for isolated DB per test run
- **Data cleanup:** `@Transactional` rollback, `@AfterEach` deletion, dedicated cleanup service

---

## 3. Containerized Testing with Testcontainers
```java
@SpringBootTest
@Testcontainers
public class OrderRepositoryTest {

    @Container
    static PostgreSQLContainer<?> postgres =
        new PostgreSQLContainer<>("postgres:15")
            .withDatabaseName("testdb")
            .withUsername("test")
            .withPassword("test");

    @DynamicPropertySource
    static void configureProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url",      postgres::getJdbcUrl);
        registry.add("spring.datasource.username", postgres::getUsername);
        registry.add("spring.datasource.password", postgres::getPassword);
    }

    @Test
    public void saveOrder_persistsToRealDB() { ... }
}
```
- Also supports Kafka, Redis, MongoDB, LocalStack (AWS) containers
- Each test run gets isolated, real infrastructure — no mocking needed

---

## 4. Observability & Logging in Tests
- Structured test logging: log each step with test name, thread ID, timestamp
- Allure reporting: `@Step`, `@Attachment`, `@Description`, severity levels
- MDC (Mapped Diagnostic Context) for thread-specific log context in parallel runs:
  ```java
  MDC.put("testName", result.getName());
  MDC.put("threadId", String.valueOf(Thread.currentThread().getId()));
  ```
- Correlation IDs: pass `X-Correlation-ID` header in API tests to trace requests in server logs

---

## 5. Test Code Quality (SOLID in Automation)
| SOLID Principle | Test Framework Application |
|---|---|
| **S** – Single Responsibility | Each Page Object handles ONE page; each utility class does ONE thing |
| **O** – Open/Closed | Add new browsers via BrowserType enum — no existing code changes |
| **L** – Liskov Substitution | Any BasePage subclass must be usable where BasePage is expected |
| **I** – Interface Segregation | Don't force all pages to implement methods they don't use |
| **D** – Dependency Inversion | Test depends on `AuthStrategy` interface, not `StandardLoginStrategy` |

**Common test code smells to avoid:**
- `Thread.sleep()` — replace with explicit waits
- Hard-coded test data in test methods — use builders or data providers
- Test depending on execution order — each test must be independent
- Assertions inside page objects — assertions belong in test classes
- `driver.findElement()` in test classes — always through page objects

---

## 6. Microservices Testing Strategy
- **Consumer-Driven Contract Testing (Pact):** the consumer publishes a contract and the provider's CI verifies it, so cross-service compatibility is checked without an end-to-end environment. Full treatment in [section 7](#7-contract-testing-with-pact)
- **Component Testing:** Test each microservice in isolation with mocked dependencies (WireMock)
- **End-to-End Testing:** Full journey across services — Docker Compose to spin up all services
- **Chaos Engineering basics:** Simulate service failures to verify resilience (Resilience4j tests)

---

## 7. Contract Testing with Pact

### 7.1 The Problem It Solves

In microservices, most production breakages are **interface mismatches**: a provider renames a field, drops an enum value or tightens validation, and a consumer that was never told breaks. End-to-end tests can catch this, but they are slow, need every service deployed together and tell you little about *which* change broke *which* consumer. A **contract test** checks each side of one interface in isolation, against a shared, versioned description of what the consumer actually uses.

### 7.2 How Consumer-Driven Contracts Work

1. **Consumer test:** the consumer team writes a test describing the request it sends and the response it needs. The test runs against a **Pact mock provider**, so the consumer code is proven to work with that response.
2. A passing run **generates a pact file** (JSON) recording each interaction.
3. The consumer **publishes the pact** to a broker, tagged with its version and branch.
4. **Provider verification:** the provider's CI fetches the pacts of its consumers, **replays each request against the real provider** (with its own dependencies stubbed) and checks the response.
5. The provider publishes the **verification result** to the broker.
6. Before deploying, either side asks the broker `can-i-deploy`: is this version compatible with what is currently in the target environment?

Key properties:
- The contract holds only what the consumer **actually uses**, so a provider may freely change anything nobody depends on.
- The provider is **never mocked** in verification. The consumer's mock is only used on the consumer side.
- It tests the **shape and semantics of the interface**, not business logic or the whole journey.

### 7.3 A Consumer Test (Pact JVM, JUnit 5)

```java
@ExtendWith(PactConsumerTestExt.class)
@PactTestFor(providerName = "order-service", pactVersion = PactSpecVersion.V3)
class OrderClientPactTest {

    @Pact(consumer = "checkout-ui-bff")
    RequestResponsePact getOrder(PactDslWithProvider builder) {
        return builder
            .given("order 1001 exists")                          // provider state
            .uponReceiving("a request for order 1001")
            .path("/orders/1001")
            .method("GET")
            .willRespondWith()
            .status(200)
            .body(new PactDslJsonBody()
                .integerType("id", 1001)                         // matches by type, not exact value
                .stringType("status", "PAID")
                .decimalType("total", 49.90))
            .toPact();
    }

    @Test
    @PactTestFor(pactMethod = "getOrder")
    void clientParsesOrder(MockServer mockServer) {
        OrderClient client = new OrderClient(mockServer.getUrl());   // the real client code
        Order order = client.getOrder(1001);
        assertEquals("PAID", order.getStatus());
    }
}
```

- Use **type matchers** (`integerType`, `stringType`, `like`, regex) rather than fixed values, or the provider is forced to return the exact example data.
- Only include fields the consumer reads. Extra fields in the real response are allowed.
- The `.given(...)` text is a **provider state**: the provider must be able to set up that precondition.

### 7.4 Provider Verification

```java
@Provider("order-service")
@PactBroker                                   // host and credentials from system properties
@SpringBootTest(webEnvironment = RANDOM_PORT)
class OrderProviderPactTest {

    @LocalServerPort int port;

    @BeforeEach
    void setUp(PactVerificationContext context) {
        context.setTarget(new HttpTestTarget("localhost", port));
    }

    @TestTemplate
    @ExtendWith(PactVerificationInvocationContextProvider.class)
    void verify(PactVerificationContext context) {
        context.verifyInteraction();
    }

    @State("order 1001 exists")
    void order1001Exists() {
        orderRepository.save(new Order(1001L, "PAID", new BigDecimal("49.90")));
    }
}
```

Each `@State` method prepares data for the matching `.given(...)` in a consumer test. Keep states small and few; a long list of states means the contracts are too specific.

### 7.5 The Broker and the Deployment Gate

A **Pact Broker** (open source) or **PactFlow** (hosted) stores pacts and verification results and answers compatibility questions.

```bash
# consumer CI: publish pacts for this commit and branch
pact-broker publish ./target/pacts \
  --consumer-app-version "$GIT_SHA" --branch "$GIT_BRANCH" \
  --broker-base-url "$PACT_BROKER_URL" --broker-token "$PACT_BROKER_TOKEN"

# before deploying either side
pact-broker can-i-deploy --pacticipant order-service --version "$GIT_SHA" \
  --to-environment production

# after deploying
pact-broker record-deployment --pacticipant order-service --version "$GIT_SHA" \
  --environment production
```

- **`can-i-deploy`** is the gate: it fails unless every consumer and provider this version interacts with has a **successful verification against what is currently deployed** in the target environment. Without `record-deployment`, the broker does not know what is live and the gate is meaningless.
- **Pending pacts:** a new or changed contract does not fail the provider's build until it has been verified once, so a consumer cannot break a provider's pipeline unilaterally.
- **Work-in-progress pacts:** pacts from consumer feature branches are verified too, but reported as non-blocking, so providers learn early.
- **Webhooks:** when a consumer publishes a changed pact, the broker triggers the provider's verification job.

### 7.6 Beyond HTTP, and Alternatives

| Need | Option |
|---|---|
| Asynchronous messages (Kafka, SQS) | **Message pacts**: the contract describes the message payload, and the producer is verified by generating that message |
| Provider already publishes an OpenAPI spec | **Bi-directional contract testing** (PactFlow): the provider's spec and tests are compared with consumer pacts, with less provider-side effort |
| Provider-led contracts | **Spring Cloud Contract**: the provider writes the contract and stubs are generated for consumers (stronger fit when the provider team owns the interface) |
| Detect breaking spec changes only | An **OpenAPI diff** tool in provider CI (catches removed or changed fields, but not whether a consumer uses them) |
| GraphQL or gRPC | Pact supports gRPC and GraphQL through plugins; also consider schema checks in CI |

### 7.7 Contract vs Schema vs End-to-End vs Component Tests

| | JSON Schema check ([API 4.4](SDET_Automation_Reference.md#44-schema-contract-and-versioning)) | Contract (Pact) | Component test | End-to-end |
|---|---|---|---|---|
| Checks | Response shape against a schema | What each consumer needs from each provider | One service, its logic and persistence | Whole journey |
| Needs other services running | No | No | No | Yes |
| Finds | Structure drift | Cross-team interface breaks | Service-level defects | Wiring and journey defects |
| Weakness | Does not know who depends on what | Does not test business logic or data correctness | Does not test the real neighbors | Slow, flaky, hard to localize |

Contract tests **complement** the others. They let you drop most cross-service E2E tests, but you still keep a few journeys for wiring and configuration problems.

### 7.8 Adoption Pitfalls

- **Contracts that assert exact values** instead of matching rules, so providers cannot change anything. Use matchers.
- **Contracts that test provider logic** ("returns 400 when the amount is negative"). That belongs in the provider's own tests.
- **No `record-deployment`**, so `can-i-deploy` gives wrong answers.
- **Treating it as a tool rollout instead of a team agreement.** Consumers and providers must agree on who reviews pacts and how breaking changes are negotiated.
- **Too many provider states**, which makes verification slow and brittle.
- **Starting everywhere at once.** Begin with the one or two interfaces that break most often.

### 7.9 Common Interview Questions

- *What is consumer-driven contract testing and why use it over E2E?* The consumer states its expectations, the provider proves it still meets them in its own pipeline. It is faster, independent of other services and points directly to the breaking change.
- *What does `can-i-deploy` check?* Whether the version being deployed has successfully verified contracts with every counterpart currently deployed in the target environment.
- *The provider wants to remove a field. How do you know it is safe?* Run provider verification. If no consumer contract uses it, verification passes and the field can go; otherwise the failing pact names the consumer.
- *Pact vs OpenAPI schema validation?* A schema describes what the provider *offers*; a pact records what consumers *use*. Pact catches breaks only where a consumer depends on the field.
- *Can contract tests replace integration tests?* No. They verify the agreement, not that services are correctly deployed, configured and connected.

---

## 8. Framework Design Principles (Lead SDET / Architect Level)
- **Modularity:** Core module (driver, config, reporting) separate from test modules (UI, API, DB)
- **Configuration hierarchy:** `default.properties` → `env-specific.properties` → system properties (CI) — later overrides earlier
- **Reporting strategy:** Screenshots + logs + videos on failure; Allure/ExtentReports dashboard integrated with CI
- **Retry mechanism:** TestNG `IRetryAnalyzer` for known flaky scenarios — max 1 retry, log each retry
- **Fail-fast vs Fail-safe:** For smoke tests, fail suite on first failure; for regression, collect all failures
- **Version control:** Test code in same repo as application code (shift-left) OR separate repo with agreed contract
- **Framework documentation:** Onboarding guide, architecture diagram, contribution standards
