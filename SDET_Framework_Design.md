# SDET Framework Design

> Lead SDET / Test Architect topics: strategy, test data, containers, observability, code quality, microservices testing and framework design principles. Moved out of [SDET_Java_Reference.md](SDET_Java_Reference.md) §12.

## Table of Contents
1. [Test Pyramid & Strategy](#1-test-pyramid--strategy)
2. [Test Data Management](#2-test-data-management)
3. [Containerized Testing with Testcontainers](#3-containerized-testing-with-testcontainers)
4. [Observability & Logging in Tests](#4-observability--logging-in-tests)
5. [Test Code Quality (SOLID in Automation)](#5-test-code-quality-solid-in-automation)
6. [Microservices Testing Strategy](#6-microservices-testing-strategy)
7. [Framework Design Principles (Lead SDET / Architect Level)](#7-framework-design-principles-lead-sdet--architect-level)

---

## 1. Test Pyramid & Strategy
- **Unit Tests (70%):** Fast, isolated, developer-written. Mock all external dependencies.
- **Integration Tests (20%):** Verify components work together (DB + Service, Service + API). Use Testcontainers for real DB/Kafka in CI.
- **E2E Tests (10%):** Full user journey through UI or API. Slow, fragile — keep minimal, cover only critical flows.
- **Test Strategy Document:** Scope, risk assessment, entry/exit criteria, test types per layer, tooling decisions.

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
- **Consumer-Driven Contract Testing (Pact):** Consumer publishes contract; provider CI verifies it — decoupled from E2E
- **Component Testing:** Test each microservice in isolation with mocked dependencies (WireMock)
- **End-to-End Testing:** Full journey across services — Docker Compose to spin up all services
- **Chaos Engineering basics:** Simulate service failures to verify resilience (Resilience4j tests)

---

## 7. Framework Design Principles (Lead SDET / Architect Level)
- **Modularity:** Core module (driver, config, reporting) separate from test modules (UI, API, DB)
- **Configuration hierarchy:** `default.properties` → `env-specific.properties` → system properties (CI) — later overrides earlier
- **Reporting strategy:** Screenshots + logs + videos on failure; Allure/ExtentReports dashboard integrated with CI
- **Retry mechanism:** TestNG `IRetryAnalyzer` for known flaky scenarios — max 1 retry, log each retry
- **Fail-fast vs Fail-safe:** For smoke tests, fail suite on first failure; for regression, collect all failures
- **Version control:** Test code in same repo as application code (shift-left) OR separate repo with agreed contract
- **Framework documentation:** Onboarding guide, architecture diagram, contribution standards
