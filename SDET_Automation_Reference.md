# SDET Automation Reference

> Tool-level automation topics. **Work in progress:** the sections below were moved from [SDET_Java_Reference.md](SDET_Java_Reference.md) §12 and will be expanded to cover Selenium, API testing, SQL, BDD, JMeter, CI/CD, Playwright and AI in testing, so every question in [SDET_Interview_Questions.md](SDET_Interview_Questions.md) has an answer here.

## Table of Contents
1. [BDD with Cucumber / Gherkin](#1-bdd-with-cucumber--gherkin)
2. [API Testing — REST Assured](#2-api-testing--rest-assured)
3. [CI/CD Integration](#3-cicd-integration)
4. [Cloud & Grid Testing](#4-cloud--grid-testing)
5. [Performance & Load Testing Basics](#5-performance--load-testing-basics)

---

## 1. BDD with Cucumber / Gherkin
```gherkin
Feature: User Login
  Scenario Outline: Valid login redirects to dashboard
    Given I am on the login page
    When I login with "<username>" and "<password>"
    Then I should see the "<page>" page

    Examples:
      | username         | password  | page      |
      | admin@test.com   | Admin@123 | Dashboard |
      | user@test.com    | User@123  | Home      |
```
- Step definitions in Java using `@Given`, `@When`, `@Then`
- Page Object pattern integrates naturally with Cucumber steps
- Hooks: `@Before`, `@After` per scenario for setup/teardown
- Tags: `@smoke`, `@regression`, `@P0` for selective execution

---

## 2. API Testing — REST Assured
```java
given()
    .baseUri("https://api.example.com")
    .header("Authorization", "Bearer " + token)
    .contentType(ContentType.JSON)
    .body(requestPayload)
.when()
    .post("/orders")
.then()
    .statusCode(201)
    .body("status", equalTo("PENDING"))
    .body("orderId", notNullValue())
    .time(lessThan(2000L));  // response time assertion
```
- Schema validation with JSON Schema: `.body(matchesJsonSchemaInClasspath("order-schema.json"))`
- Contract testing with Pact: consumer defines contract, provider verifies it in CI
- API versioning awareness (v1 vs v2) in test design

---

## 3. CI/CD Integration
```yaml
# GitHub Actions example
jobs:
  regression:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-java@v3
        with: { java-version: '17' }
      - name: Run tests
        run: mvn test -Pbrowser=CHROME -Dheadless=true -Denv=QA -Dgroups=regression
      - name: Publish Allure Report
        uses: simple-irobot/allure-report-action@v1
```
- Maven profiles for environment-specific config
- Parallel execution configuration in TestNG XML / Surefire plugin
- Test result gates: fail pipeline if pass rate drops below threshold
- Flaky test detection: retry plugin + tagging flaky tests

---

## 4. Cloud & Grid Testing
- **Selenium Grid:** Hub + Node architecture; Docker-based grid (`docker-compose up selenium-hub`)
- **Cloud providers:** BrowserStack, Sauce Labs, LambdaTest — cross-browser/OS matrix
- **Playwright / Cypress** awareness (modern alternatives to Selenium)
- **Appium** for mobile testing (iOS/Android)

---

## 5. Performance & Load Testing Basics
- **JMeter:** Thread groups, samplers, assertions, listeners, distributed load
- **Gatling (Scala/Java DSL):** Code-based load tests, integrated with CI
- **Key metrics:** Response time (p50, p95, p99), throughput (TPS), error rate, concurrent users
- **Non-functional test types:** Load, Stress, Soak, Spike testing
