# SDET Framework Design

*Last updated: 2026-12-25.*

> Lead SDET / Test Architect topics: test strategy (levels, risk-based testing, gates), test data, containers, observability, code quality, microservices testing, contract testing with Pact, test environments and test data at scale, shift-right testing in production, multi-team framework architecture, test impact analysis, mutation testing and flaky-test management. Moved out of [SDET_Java_Reference.md](SDET_Java_Reference.md) §15.

## Table of Contents
1. [Test Strategy](#1-test-strategy)
2. [Test Data Management](#2-test-data-management)
3. [Containerized Testing with Testcontainers](#3-containerized-testing-with-testcontainers)
4. [Observability & Logging in Tests](#4-observability--logging-in-tests)
5. [Test Code Quality (SOLID in Automation)](#5-test-code-quality-solid-in-automation)
6. [Microservices Testing Strategy](#6-microservices-testing-strategy)
7. [Contract Testing with Pact](#7-contract-testing-with-pact)
8. [Test Environments and Test Data at Scale](#8-test-environments-and-test-data-at-scale)
9. [Shift-Right: Testing in Production](#9-shift-right-testing-in-production)
10. [Framework Design Principles (Lead SDET / Architect Level)](#10-framework-design-principles-lead-sdet--architect-level)

---

## 1. Test Strategy

A **test strategy** answers *what we test, at which level, with which tools, and why*. It is long-lived and changes rarely. A **test plan** applies the strategy to one release or project (scope, schedule, owners, environments). Mixing them up is the most common mistake in architect-level answers.

### 1.1 Test Levels: Pyramid, Trophy and Honeycomb

| Model | Shape | Best for | Core idea |
|---|---|---|---|
| **Pyramid** (Mike Cohn) | Many unit, fewer service/integration, few UI | Monoliths, logic-heavy code | Push each check to the cheapest, fastest level that can catch the bug |
| **Trophy** (Kent C. Dodds) | Static analysis at the base, a few unit, **most integration**, few E2E | Front-end and component-based apps | Integration tests give the best confidence per unit of effort |
| **Honeycomb** (Spotify) | A few implementation-detail tests, **mostly integration tests** (one service through its interaction points), and very few or no **integrated** tests (tests whose result depends on another live system) | Microservices | A service is the unit of value: test it through its API with its real dependencies stubbed, and verify service-to-service agreements with contract tests |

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
| Non-functional | Performance, security, accessibility, resilience (see [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md)) | Varies | SDETs and specialists |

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
| Pull request | Lint, unit, component, contract, secret and dependency scans, a small API and UI smoke | Target 10 minutes, limit 15 |
| Merge to main | Full API and integration suites, a UI smoke subset | Under about 30 minutes |
| Nightly | Full UI regression, cross-browser, broader performance and security scans | Hours are acceptable |
| Release | Contract `can-i-deploy`, smoke in the target environment, performance baseline | Minutes |
| Production | Synthetic checks, monitoring, feature-flag and canary checks (see [section 9](#9-shift-right-testing-in-production)) | Continuous |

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

> Basics here. Environment-level strategies (snapshots, masking, synthetic data, janitor jobs) are in [section 8.5](#85-test-data-at-scale).
- **Strategy:** Test data should be independent per test (not shared state that causes order-dependency).
- **Approaches:**
  - DB fixtures / SQL scripts (`@Sql` annotation in Spring)
  - API-based setup (call API to create data → test → teardown via API)
  - Builder pattern for in-memory data
  - Testcontainers for isolated DB per test run
- **Data cleanup:** `@Transactional` rollback, `@AfterEach` deletion, dedicated cleanup service
- **Rollback limit:** `@Transactional` rollback works only when the test and the code under test share one transaction on one thread. It does not undo what a running server commits, as in API, end-to-end or `RANDOM_PORT` tests; delete the data there.

| Approach | Use when | Watch out for |
|---|---|---|
| SQL scripts | Small, fixed reference data | Scripts break when the schema changes |
| API setup | API and UI tests against a running system | Slower; setup fails if that API is broken |
| Builders | Unit and component tests | Defaults can drift from real validation rules |
| Database container | Tests that depend on real database behaviour | Start-up time; data still needs resetting between tests |

---

## 3. Containerized Testing with Testcontainers
```java
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.postgresql.PostgreSQLContainer;   // Testcontainers 2.x package

@SpringBootTest
@Testcontainers
public class OrderRepositoryTest {

    @Container
    static PostgreSQLContainer postgres =
        new PostgreSQLContainer("postgres:15")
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
- **Versions:** this is Testcontainers 2.x, with the artifacts `testcontainers-postgresql` and `testcontainers-junit-jupiter`. In 1.x the artifacts were `postgresql` and `junit-jupiter`, and the class was the generic `org.testcontainers.containers.PostgreSQLContainer<?>`
- Also supports Kafka, Redis, MongoDB, LocalStack (AWS) containers
- Container lifecycle, the singleton pattern, resetting the schema per class and CI notes: [Automation 7.12](SDET_Automation_Reference.md#712-testcontainers)
- Each test run gets isolated, real infrastructure, so databases and queues need no mocks. Third-party services still need a virtual service
- **Use when:** behaviour depends on the real database, broker or cache.
- **Avoid when:** a unit test can prove the rule, or the runner cannot run containers.
- **Limitations:** needs Docker (or a compatible runtime) locally and in CI; image pulls and start-up add time; a container does not match production data volume, topology or managed-service behaviour. Pin the image tag to the production version.

---

## 4. Observability & Logging in Tests
- Structured test logging: log each step with test name, thread ID, timestamp
- Allure reporting: `@Step`, `@Attachment`, `@Description`, severity levels
- MDC (Mapped Diagnostic Context) for thread-specific log context in parallel runs:
  ```java
  @BeforeMethod
  public void startLogContext(Method method) {
      MDC.put("testName", method.getName());
      MDC.put("threadId", String.valueOf(Thread.currentThread().threadId()));   // getId() before Java 19
  }

  @AfterMethod(alwaysRun = true)
  public void clearLogContext() {
      MDC.clear();   // threads are reused, so old values would label the next test
  }
  ```
- Correlation IDs: pass `X-Correlation-ID` header in API tests to trace requests in server logs
- **Limitations:** MDC does not follow work handed to another thread; too much logging hides the failure and fills CI storage; never log passwords, tokens or personal data, including in request and response attachments
- Going further (OpenTelemetry, trace-based assertions in tests, testing alerts, observing the pipeline): [SDET_Observability.md](SDET_Observability.md)

---

## 5. Test Code Quality (SOLID in Automation)
| SOLID Principle | Test Framework Application |
|---|---|
| **S** – Single Responsibility | Each Page Object handles ONE page; each utility class does ONE thing |
| **O** – Open/Closed | Add a login method as a new `AuthStrategy` class, without editing the others (an enum such as `BrowserType` is simpler, but each new browser edits it) |
| **L** – Liskov Substitution | Any BasePage subclass must be usable where BasePage is expected |
| **I** – Interface Segregation | Don't force all pages to implement methods they don't use |
| **D** – Dependency Inversion | Test depends on `AuthStrategy` interface, not `StandardLoginStrategy` |

**Common test code smells to avoid:**
- `Thread.sleep()` — replace with explicit waits
- Hard-coded test data in test methods — use builders or data providers
- Test depending on execution order — each test must be independent
- Assertions inside page objects — assertions belong in test classes
- `driver.findElement()` in test classes — always through page objects

**Use SOLID** to decide where a change belongs. **Avoid** adding interfaces and layers for a case that has only one implementation: in test code, readability usually matters more.

---

## 6. Microservices Testing Strategy
- **Consumer-Driven Contract Testing (Pact):** the consumer publishes a contract and the provider's CI verifies it, so cross-service compatibility is checked without an end-to-end environment. Full treatment in [section 7](#7-contract-testing-with-pact)
- **Component Testing:** Test each microservice in isolation with mocked dependencies (WireMock)
- **End-to-End Testing:** Full journey across services — Docker Compose to spin up all services
- **Chaos Engineering basics:** Inject service failures (for example with Toxiproxy or Chaos Mesh) to verify that timeouts, retries and circuit breakers such as Resilience4j work (see [9.6](#96-chaos-and-resilience-testing))

| Type | Use when | Limitations |
|---|---|---|
| Component | Proving one service's logic and persistence | Mocks can drift from the real dependency, so pair with contract tests |
| Contract | Services are released independently | Says nothing about business logic or deployment wiring |
| End-to-end | A few journeys that must work across all services | Slow and flaky; Docker Compose for every service stops being practical as their number grows |
| Failure injection | Proving timeouts and fallbacks | Needs a clear expected result, a small blast radius and a stop condition |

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
    @Autowired OrderRepository orderRepository;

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
| GraphQL or gRPC | Pact tests GraphQL as ordinary HTTP requests, and gRPC through the Protobuf/gRPC plugin; also consider schema checks in CI |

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

**Avoid Pact when** the API is public with unknown consumers, the provider (often a third party) will not run verification, or one team releases both sides together and an integration test already covers them. Use a schema or OpenAPI diff check instead.

### 7.9 Common Interview Questions

- *What is consumer-driven contract testing and why use it over E2E?* The consumer states its expectations, the provider proves it still meets them in its own pipeline. It is faster, independent of other services and points directly to the breaking change.
- *What does `can-i-deploy` check?* Whether the version being deployed has successfully verified contracts with every counterpart currently deployed in the target environment.
- *The provider wants to remove a field. How do you know it is safe?* Run provider verification. If no consumer contract uses it, verification passes and the field can go; otherwise the failing pact names the consumer.
- *Pact vs OpenAPI schema validation?* A schema describes what the provider *offers*; a pact records what consumers *use*. Pact catches breaks only where a consumer depends on the field.
- *Can contract tests replace integration tests?* No. They verify the agreement, not that services are correctly deployed, configured and connected.

---

## 8. Test Environments and Test Data at Scale

### 8.1 Why Environments Are an Architecture Problem

Most "flaky" tests at scale are really **environment problems**: a shared staging system where another team's deploy, a half-finished migration or leftover data changes your result. At architect level, environments are designed, owned and measured like any other product.

| Environment | Purpose | Lifetime | Data |
|---|---|---|---|
| Local / CI container | Unit, component and contract tests | Minutes (per run) | Created by the test |
| **Ephemeral (per pull request)** | Full-stack or service-level checks on one change | Hours to days, destroyed on merge | Seeded baseline plus test-created |
| Shared integration / QA | Cross-team integration, exploratory testing | Permanent | Shared and long-lived (the main source of instability) |
| Staging / pre-production | Release candidate checks, performance baseline | Permanent | Production-like, masked |
| Production | Live traffic (see [section 9](#9-shift-right-testing-in-production)) | Permanent | Real |

### 8.2 Ephemeral Environments

- **What:** a full or partial copy of the system created automatically for a pull request or a test run, and destroyed afterwards.
- **How:**
  - **Docker Compose** for a few services on one machine or CI runner.
  - **Kubernetes namespace per pull request**, deployed with Helm or Kustomize and, if you use GitOps, an Argo CD ApplicationSet pull-request generator.
  - **Testcontainers** for dependencies of one service (see [section 3](#3-containerized-testing-with-testcontainers)).
  - **Infrastructure as code** (Terraform, Pulumi) for cloud resources that cannot be containerized.
- **Benefits:** no contention, a known clean state, and a failure maps to one change.
- **Costs to manage:** cloud spend (set a time-to-live, auto-destroy on merge or close, scale idle services to zero), start-up time (cache images, deploy only changed services and use stable versions of the rest) and dependencies that cannot be copied (third-party systems, large datasets).
- **Hybrid approach:** deploy only the services you changed and route the others to a shared, stable environment. This is cheaper than a full copy, but the shared part needs strict rules about what may change in it.

### 8.3 Fixing a Shared Staging Environment

If you cannot go fully ephemeral, reduce the damage:

1. **Give it an owner** and a channel for outages. An environment nobody owns degrades.
2. **Gate deploys:** a version reaches staging only after passing the earlier stages.
3. **Health and readiness checks** before any test run, so a broken environment fails fast with a clear message and is not reported as a test failure.
4. **Namespace test data** by run ID so parallel runs do not collide (see 8.5).
5. **Track environment-caused failures** separately from product failures. If you cannot measure it, nobody funds the fix.
6. **Prevent drift:** create environments from the same code (IaC and the same charts) as production, so configuration differences are visible in version control.

### 8.4 Production Parity and Third-Party Dependencies

Parity does not mean identical cost, but you need to know what differs. Check: software and configuration versions, feature flags, data volume and shape (a query that is fast on 1,000 rows may not be on 100 million), network topology and timeouts, and third-party behavior.

| Dependency problem | Options |
|---|---|
| External supplier or payment provider has no usable test system | **Service virtualization**: WireMock, Mountebank or Hoverfly simulate the API, including delays, errors and rate limits |
| Provider has a sandbox | Use it for a small set of end-to-end checks; it is usually slower and less stable than a virtual service, so do not run the whole suite against it |
| You need realistic responses | **Record and replay** real responses, then verify the recorded stubs against the provider with contract tests so they do not go stale |
| Failure behavior is untested | Inject faults in the virtual service (timeouts, 503, malformed payloads, slow responses) |

The rule: **use virtual services for volume and failure cases, and a real sandbox for a thin confirmation layer.**

### 8.5 Test Data at Scale

| Strategy | How it works | Good for | Watch out for |
|---|---|---|---|
| **Create through the API or a factory** per test | The test builds exactly the data it needs and removes it afterwards | Most functional tests | Slow if setup is long; needs reliable cleanup |
| **Seeded baseline** | A known dataset loaded at environment creation | Read-only reference data, performance baselines | Tests that modify baseline data break others |
| **Database snapshot or clone** | Restore a snapshot, or copy a template database (in PostgreSQL, `CREATE DATABASE test_run_42 TEMPLATE baseline`) | Fast, isolated databases for parallel runs | Snapshot must be rebuilt when the schema changes |
| **Synthetic generation** | Libraries such as Faker, or domain generators, create realistic but fake data | Large volumes, edge cases, privacy-safe data | Synthetic data can miss real-world oddities |
| **Masked or anonymized production subset** | Copy a slice of production and remove or scramble personal data | Realistic shape and volume | Privacy law (GDPR and similar), incomplete masking, referential integrity after masking |
| **Test-data service** | A shared internal API that hands out and reclaims data ("give me a customer with an expired card") | Many teams, complex data | A platform to build and own |

Practices that apply to all of them:
- **Make each test own its data.** No test relies on data another test created or left behind.
- **Tag everything created with the test run ID**, so cleanup, debugging and duplicate detection can find it. A scheduled **janitor job** deletes tagged data older than a threshold, because cleanup in `@AfterEach` does not run if the process is killed.
- **Make tests idempotent and independent of the clock.** Control time through an injectable clock or test helpers, because dates, expiry and time zones are a classic source of failures.
- **Do not put real personal data in lower environments.** If you use production data, mask it in a pipeline you can audit.
- **Keep data creation fast:** prefer API or direct database setup over driving the UI.
- **Version the schema and seed data together** so a migration cannot silently invalidate fixtures.

### 8.6 Metrics for Environments

- Environment **availability** and time to recover.
- **Failures caused by environment or data**, as a share of all failed runs.
- **Time to create** an environment, and cost per environment per day.
- **Queue time** waiting for a shared environment.

### 8.7 Common Interview Questions

- *Tests pass locally and fail in staging. Where do you look?* Compare configuration, versions, feature flags, data and third-party behavior; check whether another deploy or test run was active at the same time.
- *How would you remove the shared-staging bottleneck for 20 teams?* Move to ephemeral environments per pull request, with a stable shared baseline for services a team did not change, a time-to-live and cost reporting.
- *How do you handle a payment provider that has no test environment?* A virtual service for the broad suite (including failures), recorded responses verified by contract tests, and a thin sandbox layer if one exists.
- *How do you make test data safe in parallel runs?* Per-test ownership, run-ID tagging, isolated or cloned databases, and a janitor job.
- *Can you use production data in testing?* Only masked or synthetic, under privacy controls; never raw personal data in lower environments.

---

## 9. Shift-Right: Testing in Production

### 9.1 What and Why

**Shift-left** finds defects early, but no pre-production environment reproduces production traffic, data, scale and third-party behavior. **Shift-right** accepts that some failures can only be found in production, and makes them **cheap, small and quickly reversible** instead of trying to prevent every one. It complements shift-left and does not replace it.

Ground rules: the production check must be **safe** (no real money, no real customer impact), **observable** (you can tell it failed) and **reversible** (you can turn it off in seconds).

### 9.2 Techniques

| Technique | What it does | Typical tooling |
|---|---|---|
| **Feature flags** | Deploy code switched off, then enable for staff, a small percentage, then everyone; instant rollback by switching off | LaunchDarkly, Unleash, Flagsmith, the OpenFeature standard |
| **Dark launch / shadow traffic** | A new component receives a copy of real traffic but its responses are not returned to users; you compare results | Service mesh or proxy mirroring, custom comparison |
| **Canary release** | Send a small share of traffic to the new version and **automatically compare** error rate and latency with the old version before widening | Argo Rollouts, Flagger, cloud load balancers |
| **Blue-green** | Run old and new versions side by side and switch traffic at once; rollback is switching back, but it needs double capacity and a database schema both versions can use | Load balancer, Kubernetes |
| **A/B and experiments** | Compare variants on user behavior (a product measure, not a defect hunt) | Experimentation platforms |
| **Synthetic monitoring** | Scripted user journeys or API checks run on a schedule against production | Playwright scripts run by a monitoring service or scheduler, k6 checks |
| **Real user monitoring (RUM)** | Collects real page performance and errors from users' browsers | Browser SDKs, observability suites |
| **Observability** | Logs, metrics and traces answer questions you did not predict | OpenTelemetry with a backend of your choice |
| **Chaos engineering** | Deliberately injects failure to confirm resilience (see 9.6) | Chaos Mesh, Litmus, Gremlin, AWS Fault Injection Service |

### 9.3 Feature Flags and Testing

- **Test the default and the critical combinations,** not all of them. With *n* independent boolean flags there are 2ⁿ states, so you cannot test everything: test every flag on and off in isolation, the state you are about to release, and the combinations that interact.
- Flags are **code paths in production**. Put flag state into logs and traces so you can tell which path a failing request took.
- **Remove old flags.** A flag that has been on for everyone for months is dead code and a risk. Track flag age.
- Tests should **set flags explicitly** (through the flag provider's test mode or an override), never depend on whatever the environment has set.
- A kill switch needs a test: confirm that turning the flag off really restores the old behavior.

### 9.4 Canary Analysis: What the Automation Decides

A canary is only as good as its **pass or fail criteria**, written before release:

- Compare **canary vs baseline** (not canary vs last week), on error rate, latency (p95 and p99) and one or two business metrics (for example checkout success rate).
- Use **steps** (for example 1%, 5%, 25%, 100%) with a hold time at each step long enough to see enough traffic for statistical meaning. A 1% canary on a low-traffic service may take hours to give a signal.
- **Abort and roll back automatically** when a threshold is breached.
- Check **per segment** where it matters (region, device, tenant), because a defect affecting 3% of users can hide in an overall average.

### 9.5 Synthetic Monitoring and Safe Production Testing

- Run **a few critical journeys** (login, search, add to basket, the payment step up to the point of authorization) every minute or few minutes from several locations. Alert when they fail more than once, to avoid noise from one-off network errors.
- **Reuse your automated tests** as synthetic checks where it is safe, but design for production: stable test accounts, no destructive actions and short runtime.
- **Isolate test traffic:** use a dedicated test account or header, exclude it from business analytics, revenue reports and emails, and use a payment provider's test mode or a zero-amount authorization.
- **Never run load tests or destructive tests against production** without an agreed window, limits and an abort switch.
- **Clean up** anything a synthetic check creates.

### 9.6 Chaos and Resilience Testing

1. Define the **steady state** with a measurable signal (for example checkout success rate above 99.5%).
2. Form a **hypothesis**: "if one payment-service pod dies, the steady state holds".
3. Inject the failure with a **small blast radius** (one pod, one zone, a fraction of traffic) and a **stop condition**.
4. Observe, and **fix** what you learn. The finding, not the experiment, is the value.
5. Start in a pre-production environment, then move to production once the process is trusted.

Common experiments: kill an instance, add latency or errors to a dependency, exhaust a connection pool, fail over a database, block a third-party API. These verify the timeouts, retries, circuit breakers and fallbacks that the lower test levels assumed.

### 9.7 SLOs and What an SDET Contributes

- An **SLI** is a measurement (for example the share of successful checkout requests); an **SLO** is the target for it (99.9% over 30 days); the **error budget** is the allowed failure (0.1%). When the budget is spent, risky releases pause in favor of reliability work.
- The SDET's role: **choose and validate SLIs** that reflect user experience, write the synthetic journeys, define canary criteria, test the alerts (an alert that never fires in a drill is untrusted), and feed production findings back into pre-production tests.
- **Production defects become tests.** Each incident should produce a test at the cheapest level that would have caught it.
- Useful delivery metrics: **change failure rate** and **failed deployment recovery time** (formerly "time to restore service"), which shift-right is designed to improve.
- Burn-rate alerting, alert testing and debugging with traces are covered in [SDET_Observability.md section 7](SDET_Observability.md#7-slos-error-budgets-and-alerting).

### 9.8 Pitfalls

- Using production as an excuse to skip pre-production testing.
- Canary criteria written after the release, so the result is rationalized.
- Synthetic checks that alert on every blip, which trains people to ignore them.
- Test traffic mixed into real analytics or real orders.
- Flags that are never cleaned up.
- No tested rollback path.

### 9.9 Common Interview Questions

- *What is shift-right and how is it different from shift-left?* Shift-left prevents defects earlier. Shift-right limits the impact of the defects that escape, using flags, canaries, monitoring and fast rollback in production.
- *How do you test a feature flag rollout?* Test on and off, the release state and interacting combinations; log flag state; set flags explicitly in tests; verify the kill switch; plan flag removal.
- *Design a canary for a checkout change.* Step traffic up, compare canary to baseline on error rate, p95 latency and checkout success, segment by region, abort automatically on breach.
- *How do you run tests in production safely?* Dedicated test accounts, no real money, excluded from analytics, non-destructive, observable, with an off switch and cleanup.
- *What would you monitor for an AI chatbot in production?* Latency, error rate, refusal and fallback rate, user feedback and escalation to humans, sampled conversations scored by an evaluation pipeline (see [Automation Reference section 9](SDET_Automation_Reference.md#9-ai-and-llms-in-testing)).

---

## 10. Framework Design Principles (Lead SDET / Architect Level)

A framework for one team is a codebase. A framework for several teams is a **product with users**, and most of the design work is about boundaries, change and adoption. This section covers both, starting with the core principles.

### 10.1 Core Principles

- **Modularity:** core module (driver, config, reporting) separate from test modules (UI, API, DB).
- **Configuration hierarchy:** `default.properties` → `env-specific.properties` → system properties (CI); later overrides earlier.
- **Reporting strategy:** screenshots, logs and traces on failure; an Allure or ExtentReports dashboard integrated with CI.
- **Retry mechanism:** TestNG `IRetryAnalyzer` for known flaky scenarios, at most one retry, with every retry logged and counted (a retry that hides a flaky test is a defect, not a fix).
- **Fail-fast vs fail-safe:** for smoke tests, stop on the first failure; for regression, collect all failures.
- **Version control:** test code in the same repository as the application (shift-left, one pull request changes both) or a separate repository with an agreed contract (see 10.3).
- **Framework documentation:** onboarding guide, architecture diagram, contribution standards (see 10.10).

### 10.2 Layered Architecture

```
  ┌───────────────────────────────────────────────┐
  │ Tests            what to verify (scenarios)   │  owned by product teams
  ├───────────────────────────────────────────────┤
  │ Domain layer     page objects, API clients,   │  owned by product teams
  │                  business flows, data builders│  (some shared)
  ├───────────────────────────────────────────────┤
  │ Core layer       browser/driver, HTTP, DB     │  owned by the platform team
  │                  access, waits, auth          │
  ├───────────────────────────────────────────────┤
  │ Infrastructure   config, logging, reporting,  │  owned by the platform team
  │                  test data, CI integration    │
  └───────────────────────────────────────────────┘
        dependencies point DOWN only
```

For the code patterns used inside these layers (driver management, factories, builders, listeners, flows), see [SDET Java Reference section 10](SDET_Java_Reference.md#10-design-patterns-for-test-automation).

- **Dependency rule:** a layer may use the layers below it, never above. Tests never touch the driver directly; they call the domain layer, which calls the core layer.
- **Why it matters:** the technology (Selenium, Playwright, REST Assured) sits in the core layer, so a change of tool or a version upgrade stays out of thousands of tests.
- **Be honest about abstraction.** Wrapping a tool completely so you could swap it later usually produces a leaky lowest-common-denominator API that hides the tool's best features (Playwright's auto-waiting and tracing, for example) and costs more than a migration would. Isolate the tool **where it is used** (page objects and the core layer) and keep that surface small, instead of building a universal browser interface.
- **Enforce the rule with a test**, otherwise it erodes:

```java
// ArchUnit (archunit-junit5): the build fails if a test class imports Selenium directly
@AnalyzeClasses(packages = "com.acme")
class ArchitectureTest {
    @ArchTest
    static final ArchRule tests_do_not_use_selenium_directly =
        noClasses().that().resideInAPackage("..tests..")
                   .should().dependOnClassesThat().resideInAPackage("org.openqa.selenium..");
}
```

In TypeScript, an ESLint `no-restricted-imports` rule or the dependency-cruiser tool does the same job.

### 10.3 Repository Strategy

| Option | Strengths | Weaknesses | Fits |
|---|---|---|---|
| **Tests live with the application** | One pull request changes code and tests; owners are the same people; versions always match | Hard to share code across services; many copies of helpers | Service-level tests, unit and component tests |
| **One central test repository** | Easy sharing and consistent tooling | Tests lag the code they test; ownership blurs; one team becomes a bottleneck | End-to-end suites that span many services |
| **Monorepo for all code and tests** | Atomic changes, shared tooling, one version | Needs good build tooling (caching, affected-only runs) and access control | Large organizations that already use a monorepo |
| **Shared framework library plus tests in each repo** | Reuse with local ownership | You must version and release the library carefully (see 10.4) | The usual choice for several teams |

A common, practical arrangement is: **service tests next to the service, a shared framework library published as a versioned package, and a small separate repository for cross-service end-to-end tests.**

### 10.4 Designing a Shared Framework Library

**What goes in:** authentication helpers, configuration loading, HTTP and browser setup, waits and retries, data builders and data-service clients, reporting and logging, base fixtures, and CI helpers. These are needed by every team and have no product knowledge.

**What stays out:** product-specific page objects and flows. They belong to the team that owns the product; putting them in the shared library makes the platform team a bottleneck for every UI change.

**Treat it as a published API:**

| Practice | Detail |
|---|---|
| **Semantic versioning** | Breaking change means a major version; new features a minor; fixes a patch. Publish to your package registry (Maven repository, npm registry) |
| **Public vs internal** | Mark what consumers may use. In Java, keep implementation in non-exported packages or Java modules; in TypeScript, export only from the package entry point. Anything public becomes a promise |
| **Deprecation policy** | Deprecate first with a replacement and a migration note, keep the old API for an agreed number of releases, then remove |
| **Changelog and upgrade guides** | Each release says what changed and how to upgrade |
| **Compatibility checks** | A sample consumer project in the library's own CI proves that a release still works for typical use |
| **Automated upgrades** | Renovate or Dependabot opens upgrade pull requests in consuming repositories, so teams do not drift onto old versions |
| **Support rota and feedback channel** | Someone answers questions; recurring questions become documentation or API changes |
| **Contribution path** | Clear rules for adding a feature (see 10.10), so the library does not depend on one team |

**Avoid the dumping ground:** one `Utils` class that grows forever. Group by purpose (`auth`, `data`, `waits`, `reporting`) and give each module an owner.

### 10.5 Extension Points

The framework should let teams add behavior **without editing the framework**:

- **Interfaces plus discovery.** A Java service interface found through `ServiceLoader`, so a team can add a result publisher or data source by adding a jar:

```java
public interface ResultPublisher { void publish(TestResult result); }

// framework code: finds every implementation listed in META-INF/services
ServiceLoader.load(ResultPublisher.class).forEach(p -> p.publish(result));
```

- **Test framework hooks.** TestNG listeners, JUnit 5 extensions, Cucumber plugins and hooks.
- **Composable fixtures in Playwright.** Teams combine the shared fixtures with their own:

```ts
import { mergeTests } from '@playwright/test';
import { test as apiTest } from '@acme/test-core/api';     // shared: authenticated API client
import { test as uiTest }  from '@acme/test-core/ui';      // shared: logged-in page
import { test as shopTest } from './fixtures/shop';        // team-specific: shop data

export const test = mergeTests(apiTest, uiTest, shopTest);
```

- **Configuration, not code.** Behavior that varies per team or environment (base URLs, browser lists, timeouts, enabled reporters) comes from configuration.
- **Composition over inheritance.** A deep `BaseTest` hierarchy forces every team into one shape. Prefer small collaborating objects and fixtures that a test requests as needed.

### 10.6 Configuration Management

- Load configuration **once, at startup, into a typed object**, validate it and **fail immediately with a clear message** if a required value is missing, instead of failing later in a test with a null.
- Layer it: defaults, environment profile, then overrides from the CI environment or command line.
- **Secrets never live in configuration files**; read them from environment variables or the CI secret store (see [Automation Reference 7.6](SDET_Automation_Reference.md#76-environments-configuration-and-secrets)).
- **Do not read configuration from scattered places** (`System.getProperty` all over the codebase). One class owns it.
- Log the effective configuration (with secrets masked) at the start of a run so failures are reproducible.

### 10.7 Reporting and Test Analytics

For one team a report per run is enough. Across teams you want **history and trends**:

- Use **one result schema** across UI, API and performance suites (test identity, suite, environment, build, duration, status, failure category, links to traces and logs).
- Send results to a **central store or analytics tool** (ReportPortal, Allure TestOps, or a simple database with a dashboard) so you can compute flake rate, slowest tests, failure clusters and pass rate by team.
- **Classify failures automatically** where possible (environment, test code, product, unknown), so dashboards show where effort should go (see [Automation Reference 7.9](SDET_Automation_Reference.md#79-failure-analysis-workflow)).
- Attach evidence by default: logs with correlation IDs (section 4), screenshots, traces and API request/response pairs.

### 10.8 Execution Architecture

- **Isolation by design:** each test creates and owns its data, and nothing is shared across threads (see [SDET Java Reference section 2](SDET_Java_Reference.md#2-static-threadlocal--parallel-test-safety)). Parallelism is only possible if this is true.
- **Sharding and selection:** split the suite across runners, and select tests by tag, risk or the files a change touched, so the pull request stage stays fast.
- **Pinned, containerized runners:** one image with the browsers, drivers and tools at known versions, used on laptops and in CI, so results and visual baselines agree.
- **Retries as a policy:** configured centrally, at most one per test, visible in reports, and counted into the flake metric.
- **Timeouts and budgets** set centrally so that one slow test cannot stall a pipeline.
- **Remote execution:** grid or cloud selection is configuration (see [Automation Reference section 3](SDET_Automation_Reference.md#3-grid-cloud-and-mobile-testing)).

### 10.9 Testing the Framework Itself

A shared framework that breaks takes every team down, so it is held to production standards:

- **Unit tests** for utilities, configuration loading and data builders.
- A **sample application test suite** in the framework's own CI that exercises each feature end to end.
- **Compatibility matrix** for supported language, browser and tool versions.
- **Canary adoption:** release to one or two friendly teams first, then everyone.
- **Performance of the framework:** start-up time and overhead per test are measured, not assumed.

### 10.10 Governance and Documentation

- **Ownership:** a `CODEOWNERS` file and a named maintainer group for each module.
- **Decisions in writing:** significant changes go through a short RFC; the outcome is recorded as an **architecture decision record (ADR)**:

```markdown
# ADR-007: Use contract tests instead of cross-service E2E for service integration
Status: Accepted (2026-03)        Review date: 2027-03
Context:  E2E suite takes 90 minutes, fails for environment reasons, and does not show which change broke which team.
Decision: Consumer-driven contracts (Pact) gate deployments; E2E limited to five revenue-critical journeys.
Options considered: keep E2E only (rejected: slow, flaky); OpenAPI diff only (rejected: does not know consumers' usage).
Consequences: Each provider runs verification in CI; a Pact broker is required; teams need training.
```

- **Documentation set:** a short README with a five-minute quick start, an architecture overview with the layer diagram, how-to guides ("add a page object", "add an API client", "run against staging"), the contribution guide, the release and deprecation policy, and a troubleshooting page.
- **Adoption is measured:** teams using the framework, time to first merged test, support questions per month, and satisfaction. If teams fork or bypass it, treat that as feedback about the framework.

### 10.11 Anti-Patterns

| Anti-pattern | Why it hurts | Better |
|---|---|---|
| **God `BaseTest`** holding setup for everything | Every test inherits what it does not need; changes ripple everywhere | Composable fixtures or small helpers |
| **Static singletons** for driver, config or state | Breaks parallel runs | Per-test instances, `ThreadLocal` only at the boundary |
| **Utility dumping ground** | Nobody owns it, and it becomes a hidden dependency | Purpose-based modules with owners |
| **Over-abstraction** (wrapping the tool so completely nothing can be used directly) | Hides useful features and adds a layer to learn | Thin isolation at the page-object and core layers |
| **Framework as gatekeeper** (teams must ask the platform team for every change) | Bottleneck; teams route around it | Clear extension points and a contribution path |
| **Forked copies** of the framework per team | Fixes and upgrades never reach everyone | One library, versioned, with extension points |
| **One framework for every need** | UI, API and performance have different needs | A shared core with specialized modules |
| **No removal path** | Dead features accumulate | Deprecation policy and periodic cleanup |
| **Framework outlives its reason** | Cost continues after the value has gone | Review the framework against metrics and ADR review dates |

### 10.12 Common Interview Questions

- *Design a test framework that five teams will share.* Layered architecture with the tool isolated in the core layer; a shared, versioned library with a small public API and extension points; product-specific page objects owned by the product teams; typed, validated configuration; a central result schema and analytics; containerized runners; docs, ownership and a contribution path; measure adoption.
- *How do you version and release a shared test library?* Semantic versioning, a changelog, a deprecation policy, a sample consumer in the library's CI, canary release to one team, and automated upgrade pull requests.
- *Should I abstract Selenium so I can switch to Playwright later?* Not completely. A full abstraction is expensive and leaky. Isolate the tool in page objects and the core layer, enforce that boundary with an architecture test, and treat a migration as a planned project (see [SDET_Quality_Leadership.md 8.2](SDET_Quality_Leadership.md#82-migrating-a-framework-safely)).
- *Monorepo or multi-repo for tests?* Keep service tests with the service, publish the shared framework as a versioned package, and keep a small separate repository for cross-service end-to-end tests. A monorepo is fine if your organization already has the tooling.
- *Teams are not adopting the framework. Why, and what do you do?* Ask them. Usual causes: it is hard to extend, slow to start, poorly documented, or owned by a team that does not respond. Fix the experience, add extension points and docs, and measure time to first test. Mandating it without fixing the cause creates forks.
- *How do you stop a framework from becoming legacy?* Ownership, ADRs with review dates, deprecation and removal, metrics on cost and adoption, and regular upgrades.

### 10.13 Language Mapping: Where Each Principle Is Implemented

The principles in 10.1-10.12 are language-neutral. The language pages show them in code:

| Principle (this section) | Java | Python | TypeScript |
|---|---|---|---|
| Layered architecture (10.2) | [SDET Java Reference](SDET_Java_Reference.md) | [Python 11](Python_Reference.md#11-designing-a-python-test-framework-architect-view) | [TypeScript 5 and 12](TypeScript_Reference.md#5-page-objects-and-components) |
| Shared library and distribution (10.4) | Maven artifact | private index package + pytest plugin ([Python 8-9](Python_Reference.md#9-pytest-internals-hooks-plugins-and-fixtures)) | private npm package, `mergeTests` ([TypeScript 4](TypeScript_Reference.md#4-fixtures-typed-scoped-composable)) |
| Extension points (10.5) | interfaces, listeners | hooks, `Protocol`, entry-point plugins | fixtures, custom matchers, reporters |
| Configuration (10.6) | properties + profiles | `pydantic-settings` ([Python 5](Python_Reference.md#5-type-hints-mypy-and-pydantic)) | `projects` + validated env ([TypeScript 3](TypeScript_Reference.md#3-playwright-config-projects-environments-reporters)) |
| API contracts (7, 10.2) | POJOs, JSON Schema | pydantic | Zod, OpenAPI types ([TypeScript 6](TypeScript_Reference.md#6-api-contracts-zod-openapi-and-typed-clients)) |
| Reporting and analytics (10.7) | Allure, Extent | Allure, JUnit, failure-evidence hook | merged blob report, trace ([TypeScript 11](TypeScript_Reference.md#11-ci-sharding-merging-reports-caching)) |
| Execution architecture (10.8) | TestNG parallel, Grid | xdist, `pytest-split` | workers, shards |
| Testing the framework itself (10.9) | unit tests in the library | pytest + mypy + ruff gate | `fast-check`, `tsc`, ESLint ([TypeScript 10](TypeScript_Reference.md#10-property-based-and-unit-tests-for-helpers)) |

Share **contracts and practices** across languages, not test code.

### 10.14 Test Impact Analysis and Selective Execution

Running every test on every change does not scale. Once a regression suite passes about 20 minutes, selective execution is an architectural decision, not an optimization.

| Technique | How it chooses tests | Strength | Risk |
|---|---|---|---|
| **Path or tag mapping** | Changed folder or service maps to a test group (`/payments/**` runs `@payments`) | Simple, transparent, easy to audit | Mapping rots; shared code changes miss dependents |
| **Build-graph selection** | The build tool (Bazel, Nx, Gradle, Turborepo) computes which modules depend on the change | Accurate for compiled and package dependencies | Needs a monorepo or well-declared dependencies |
| **Coverage-based test impact analysis** | Record which tests execute which lines; on a change, run the tests that touched those lines | Precise, works inside one module | Coverage data must be refreshed; weak for config, data and cross-service behaviour |
| **Failure-history prioritisation** | Run recently failing and historically flaky-prone tests first | Fast feedback on likely failures | Does not reduce total cost, only reorders it |
| **Predictive selection (ML)** | A model scores tests by change features and past failures | Can cut runtime sharply | Hard to explain; needs data, monitoring and a fallback |

**Safe design rules:**
1. **Select on pull requests, run everything on a schedule.** Selection is allowed to miss something only if a nightly or pre-release full run catches it.
2. **Fail open.** If the mapping is missing or the selector errors, run the full suite for that change.
3. **Always include a small fixed smoke set** regardless of the diff.
4. **Treat shared code as high blast radius.** A change to the framework library, a base image, a schema or a config file runs everything.
5. **Measure the selector.** Track *escaped defects* (bugs the selected set missed but the full run found) and *time saved*. Review the mapping when escapes appear.
6. **Make the choice visible.** The pipeline prints which tests were selected and why, so a developer can trust or challenge it.

**Related techniques that reduce cost without selection:**
- Shard and run in parallel (see [10.8](#108-execution-architecture) and [Automation 7.5](SDET_Automation_Reference.md#75-parallel-execution-and-scaling)).
- Move checks down the pyramid ([1.1](#11-test-levels-pyramid-trophy-and-honeycomb)).
- Use **contract tests** so a service change does not need the whole system ([7](#7-contract-testing-with-pact)).
- Cache dependencies, browsers and build outputs, and reuse test data setup.

**Common interview question:** *"The suite takes 3 hours. How do you get a PR gate under 15 minutes without losing safety?"*
Aim for 10 minutes and treat 15 as the limit. Measure first (slowest tests, queue time, setup cost). Move the slow checks down the pyramid, shard what remains, and add selection on the PR path with a fail-open rule. Keep a full run on merge and nightly. Report escaped defects to prove the selector is safe, and keep flaky tests out of the gate (see [Quality Leadership 9.4](SDET_Quality_Leadership.md#94-your-regression-suite-takes-3-hours-get-it-to-under-20-minutes)).

### 10.15 Mutation Testing: Testing the Tests

Coverage says a line **ran**. It does not say a test would **notice** if the line were wrong. Mutation testing changes the production code in small ways (a *mutant*: `>` becomes `>=`, `+` becomes `-`, a condition is negated, a return value is removed) and re-runs the tests.

- A mutant **killed** by a failing test means the suite checks that behaviour.
- A mutant that **survives** means the code was exercised but nothing asserted on it. That is a real gap, such as a test with no assertion or a weak assertion.

**Mutation score = killed mutants ÷ total mutants (excluding equivalent ones).**

| Language | Tool |
|---|---|
| Java | PIT (Pitest), with Maven or Gradle plugins |
| JavaScript / TypeScript | StrykerJS |
| Python | mutmut, Cosmic Ray |
| C# | Stryker.NET |

```xml
<!-- Pitest: mutate one critical package. targetClasses is a fixed glob, it does not detect changes -->
<plugin>
  <groupId>org.pitest</groupId><artifactId>pitest-maven</artifactId>
  <version>1.31.1</version>
  <dependencies>
    <!-- needed for JUnit 5: without it the run fails -->
    <dependency>
      <groupId>org.pitest</groupId><artifactId>pitest-junit5-plugin</artifactId><version>1.2.3</version>
    </dependency>
  </dependencies>
  <configuration>
    <targetClasses><param>com.acme.payments.*</param></targetClasses>
    <mutationThreshold>70</mutationThreshold>
    <!-- incremental runs: cache this file between CI runs, or every run starts from zero -->
    <historyInputFile>${project.basedir}/.pitest/history.bin</historyInputFile>
    <historyOutputFile>${project.basedir}/.pitest/history.bin</historyOutputFile>
  </configuration>
</plugin>
```

**How to use it without drowning in cost:**
- It is **slow** (each mutant needs a test run). Run it **on the changed classes only** in pull requests (let the CI script build the list from the diff and pass it as `-DtargetClasses=...`), or nightly on critical modules, never on the whole repository per commit.
- Apply it to **business-critical logic** (pricing, eligibility, money, security checks), where weak assertions are most expensive.
- Use the **surviving mutants as a review list**, not the score as a target. A mandatory 90% score gets gamed with trivial assertions.
- **Equivalent mutants** (a change that does not alter behaviour) cause false alarms. Tools filter many, and you mark the rest as ignored.

**Where it sits next to other signals:**

| Signal | Answers |
|---|---|
| Line or branch coverage | Was the code executed? |
| Mutation score | Would a test fail if the code were wrong? |
| Property-based tests | Does the rule hold for inputs I did not think of? |
| Escaped-defect rate | Does the whole strategy work in production? |

**Common interview question:** *"Coverage is 85% but bugs keep escaping. What do you do?"*
Coverage measures execution, not verification. Run mutation testing on the modules behind the recent incidents to find tests without meaningful assertions, add property-based tests for rules with many inputs, and track escaped defects by component to see where the strategy is weakest (see [Quality Leadership 9.8](SDET_Quality_Leadership.md#98-test-coverage-is-85-but-production-incidents-are-rising-how-do-you-investigate)).

### 10.16 Flaky Test Management as a System

Individual fixes do not stop flakiness returning. Treat it as a pipeline with owners and numbers.

1. **Detect:** record every test result with test ID, commit, retry count and environment. Flag a test as flaky when it both passes and fails on the **same commit**, or when its pass rate over the last N runs falls between the thresholds (for example 2% to 98%).
2. **Triage:** classify the cause: timing and waits, shared state, test data collisions, environment instability, a real intermittent product bug, infrastructure. Many "flaky" tests are real race conditions.
3. **Quarantine:** move the test out of the blocking gate into a non-blocking job, with an **owner and an expiry date**. A quarantined test that nobody owns is a deleted test.
4. **Fix or delete:** fix within a service-level target (for example 14 days) or delete it. Do not let the quarantine grow.
5. **Prevent:** lint for `sleep`, enforce isolation (unique data, no shared mutable state), run new tests many times before merging (a "flake check" for tests added in the PR).
6. **Report:** publish the flake rate, quarantine size, time in quarantine and the top causes.

**Retries:** a retry hides a flaky test, so it is a stop-gap with a **visible** record. Report a test that needed a retry as "flaky pass", never as a clean pass. Allow at most one retry, only at the level of one test, and alert on any growth in retried tests.

Policy and metrics for this are in [Quality Leadership 2](SDET_Quality_Leadership.md#2-quality-metrics); tool-level fixes are in [Automation 1.7](SDET_Automation_Reference.md#17-flaky-tests) and [2.16](SDET_Automation_Reference.md#216-scaling-execution-and-fixing-flaky-tests).
