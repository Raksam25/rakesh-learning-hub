# SDET Python and TypeScript Examples

*Last updated: 2026-12-04.*

> The rest of this repository is Java-first. Many teams automate in **Python** (pytest) or **TypeScript** (Playwright Test), and interviews often allow either. This file maps the Java patterns to Python and TypeScript and gives working examples: project setup, pytest, API tests, UI tests, mocking, property-based testing, domain examples and CI. Java concepts are in [SDET_Java_Reference.md](SDET_Java_Reference.md) and [SDET_Automation_Reference.md](SDET_Automation_Reference.md); TypeScript fundamentals are in [JavaScript_Reference.md](JavaScript_Reference.md) and Playwright in [Automation 2](SDET_Automation_Reference.md#2-playwright-typescript).

## Table of Contents
1. [Java to Python to TypeScript: the Tool Map](#1-java-to-python-to-typescript-the-tool-map)
2. [Python Project Setup](#2-python-project-setup)
3. [pytest Essentials](#3-pytest-essentials)
4. [API Testing in Python](#4-api-testing-in-python)
5. [UI Testing in Python](#5-ui-testing-in-python)
6. [Mocking, Containers and Test Data](#6-mocking-containers-and-test-data)
7. [Property-Based Testing with Hypothesis](#7-property-based-testing-with-hypothesis)
8. [Domain Examples in Python](#8-domain-examples-in-python)
9. [TypeScript (Playwright Test) Equivalents](#9-typescript-playwright-test-equivalents)
10. [CI for Python and TypeScript Suites](#10-ci-for-python-and-typescript-suites)
11. [Interview Questions with Model Answers](#11-interview-questions-with-model-answers)

---

## 1. Java to Python to TypeScript: the Tool Map

| Need | Java | Python | TypeScript |
|---|---|---|---|
| Test runner | TestNG, JUnit 5 | **pytest** | **Playwright Test** (or Jest, Vitest) |
| Build and dependencies | Maven, Gradle | `pip` with a venv, **uv**, Poetry; `pyproject.toml` | npm, pnpm; `package.json` |
| Setup and teardown | `@BeforeMethod`, `@AfterMethod` | **fixtures** (`yield`) | fixtures (`test.extend`), hooks |
| Data-driven tests | `@DataProvider`, `@ParameterizedTest` | `@pytest.mark.parametrize` | loops over cases, `test.describe` |
| Grouping | TestNG groups, JUnit tags | **markers** (`@pytest.mark.smoke`) | tags (`@smoke` in the title, `--grep`) |
| Parallel runs | TestNG `parallel`, Surefire | **pytest-xdist** (`-n auto`) | `workers`, `--shard` |
| Retries | `IRetryAnalyzer` | **pytest-rerunfailures** | `retries` in config |
| HTTP client / API tests | REST Assured | **requests**, **httpx** | `request` fixture (APIRequestContext), `fetch` |
| Response validation | POJOs, JSON Schema | **pydantic**, `jsonschema` | `zod`, `ajv` |
| Browser automation | Selenium, Playwright (Java) | **Playwright for Python**, Selenium | **Playwright Test** |
| BDD | Cucumber | `behave`, `pytest-bdd` | `playwright-bdd`, Cucumber.js |
| Mocking | Mockito | `unittest.mock`, **pytest-mock** | `vi.fn()`, `jest.fn()`, `page.route` |
| HTTP stubs | WireMock | `responses`, `respx`, WireMock | `page.route`, MSW |
| Containers | Testcontainers | **testcontainers-python** | `testcontainers` (Node) |
| Test data | Builders, Faker | `factory_boy`, **Faker** | `@faker-js/faker`, factories |
| Coverage | JaCoCo | `coverage.py`, `pytest-cov` | `c8`, Istanbul |
| Mutation testing | PIT | `mutmut`, `cosmic-ray` | Stryker |
| Reporting | Allure, Extent | `allure-pytest`, `pytest-html` | HTML reporter, Allure |
| Load testing | JMeter | **Locust** | k6 |
| Linting and types | Checkstyle, Error Prone | **ruff**, **mypy** | ESLint, `tsc` |

**Why Python for test automation:** short, readable code; a very rich library ecosystem (data, APIs, ML evaluation); the same language as many backend and data teams; fast to write scripts. **Why not:** slower than Java for CPU-heavy work, weaker static guarantees (use type hints and mypy), and a global interpreter lock (GIL) that limits in-process CPU parallelism (see question 11.6).

---

## 2. Python Project Setup

```
qa-suite/
├── pyproject.toml            # dependencies, tool configuration
├── pytest.ini                # markers, default options
├── conftest.py               # shared fixtures
├── src/qa/                   # framework code: clients, pages, builders, settings
│   ├── api_client.py
│   ├── settings.py
│   └── pages/
└── tests/
    ├── api/
    ├── ui/
    └── domain/
```

```ini
# pytest.ini
[pytest]
testpaths = tests
addopts = -ra --strict-markers --strict-config
markers =
    smoke: fast critical checks
    regression: full suite
    slow: takes longer than 30 seconds
```

```bash
python -m venv .venv && source .venv/bin/activate     # isolated environment per project
pip install -e ".[dev]"                               # or: uv sync / poetry install
pytest -m smoke                                       # run a marker
pytest -n auto                                        # parallel (pytest-xdist)
pytest --alluredir=allure-results --cov=src/qa        # reports and coverage
ruff check . && mypy src                              # lint and types
```

- **Pin dependencies** (a lock file from uv, Poetry or `pip-compile`) so a green build does not turn red because a library changed.
- **Type-hint** the framework code and run `mypy`; it finds wrong arguments before a test run does.
- **Configuration and secrets:** read from environment variables through one settings class, never from source.

```python
# src/qa/settings.py
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="QA_", env_file=".env")
    base_url: str = "http://localhost:8080"
    api_token: SecretStr                      # required; printing it shows '**********'
    timeout_seconds: float = 10.0

settings = Settings()                         # QA_BASE_URL, QA_API_TOKEN from the environment
```

---

## 3. pytest Essentials

- **Plain `assert`:** pytest rewrites assertions to show both sides of a failed comparison; no `assertEquals` family.
- **Discovery:** files `test_*.py` or `*_test.py`, functions `test_*`, classes `Test*` without an `__init__`.

### 3.1 Fixtures

A **fixture** is a function that prepares something a test needs. A test asks for it by naming it as a parameter. Code after `yield` is teardown and runs even if the test failed.

```python
# conftest.py
import uuid
import pytest
from qa.api_client import ApiClient
from qa.settings import settings

@pytest.fixture(scope="session")             # created once per run
def api() -> ApiClient:
    return ApiClient(settings.base_url, token=settings.api_token.get_secret_value())

@pytest.fixture                               # created for each test (default scope: function)
def order(api):
    created = api.post("/orders", json={"sku": "SKU-1", "qty": 1}).json()
    yield created                             # the test runs here
    api.delete(f"/orders/{created['id']}")    # cleanup, even after a failure

@pytest.fixture
def make_user(api):                           # a "factory fixture": the test creates as many as it needs
    created_ids = []
    def _make(**overrides):
        payload = {"name": f"user-{uuid.uuid4().hex[:8]}", **overrides}
        user = api.post("/users", json=payload).json()
        created_ids.append(user["id"])
        return user
    yield _make
    for user_id in created_ids:
        api.delete(f"/users/{user_id}")
```

| Scope | Created | Use for |
|---|---|---|
| `function` (default) | Per test | Anything a test changes |
| `class`, `module` | Per class or file | Shared, read-only data |
| `session` | Once per run | Clients, containers, a logged-in session |

- **`conftest.py`** makes fixtures available to every test below it, with no import.
- **`autouse=True`** applies a fixture to every test (use sparingly, for logging or clean state).
- **Built-ins:** `tmp_path` (a temporary folder), `monkeypatch` (change environment variables or attributes for one test), `capsys` and `caplog` (capture output and logs), `request` (information about the running test), `worker_id` (the xdist worker).

### 3.2 Parametrize and markers

```python
from decimal import Decimal

import pytest

@pytest.mark.parametrize(
    "subtotal, coupons, expected",
    [
        pytest.param("100.00", ["SAVE10"], "90.00", id="ten-percent"),
        pytest.param("100.00", ["SAVE10", "FIVEOFF"], "85.00", id="both-percent-first"),
        pytest.param("20.00", ["SAVE10_MIN50"], "20.00", id="below-minimum-spend"),
        pytest.param("3.00", ["FIVEOFF"], "0.00", id="never-below-zero"),
    ],
)
def test_promotion_rules(cart_factory, subtotal, coupons, expected):
    cart = cart_factory(subtotal)
    for code in coupons:
        cart.apply(code)
    assert cart.total() == Decimal(expected)
```

- **`id=`** gives readable names in reports.
- **Markers:** `@pytest.mark.smoke`; run with `-m "smoke and not slow"`. Register them in `pytest.ini` and use `--strict-markers` so a typo fails the run.
- **Skip and expected failure:** `@pytest.mark.skip(reason=...)`, `@pytest.mark.skipif(condition, reason=...)`, `@pytest.mark.xfail(reason="BUG-123", strict=True)` (strict means an unexpected pass is reported, so the marker gets removed when the bug is fixed).
- **Exceptions:** `with pytest.raises(IllegalTransition, match="CANCELLED"):`.
- **Floats:** `pytest.approx(0.3)`; but for money use `Decimal`, not floats.

### 3.3 Parallel, flaky and slow tests

| Plugin | Use |
|---|---|
| **pytest-xdist** | `-n auto` runs tests in several processes; `--dist loadgroup` with `@pytest.mark.xdist_group("name")` keeps related tests on one worker |
| **pytest-rerunfailures** | `--reruns 2 --reruns-delay 1`, or `@pytest.mark.flaky(reruns=2)`; report reruns as flaky, do not hide them |
| **pytest-timeout** | `--timeout=60` fails a hung test instead of stalling the run |
| **pytest-randomly** | Shuffles test order to expose hidden order dependence |

**Parallel safety** is the same issue as in Java ([SDET_Java_Reference.md](SDET_Java_Reference.md) §2): no shared mutable state, unique test data per worker (use the `worker_id` fixture or a UUID), and a separate browser context or driver per test. Each xdist worker is a **separate process**, so module-level globals are not shared, but external resources such as a database are.

---

## 4. API Testing in Python

### 4.1 A small client

```python
# src/qa/api_client.py
import requests

class ApiClient:
    def __init__(self, base_url: str, token: str | None = None, timeout: float = 10.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()             # connection reuse and shared headers
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def request(self, method: str, path: str, **kwargs) -> requests.Response:
        kwargs.setdefault("timeout", self.timeout)    # requests has NO default timeout: always set one
        return self.session.request(method, f"{self.base_url}{path}", **kwargs)

    def get(self, path, **kw):    return self.request("GET", path, **kw)
    def post(self, path, **kw):   return self.request("POST", path, **kw)
    def delete(self, path, **kw): return self.request("DELETE", path, **kw)
```

`requests` is synchronous and everywhere; **httpx** has a near-identical API plus `async` support and HTTP/2.

### 4.2 Validate the shape, not just the status

```python
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class Order(BaseModel):
    model_config = ConfigDict(extra="forbid")          # an unexpected field fails the test: contract drift is caught
    id: str
    total: Decimal
    currency: str = Field(min_length=3, max_length=3)
    status: Literal["PLACED", "PAID", "SHIPPED"]

def test_get_order_matches_contract(api, order):
    response = api.get(f"/orders/{order['id']}")
    assert response.status_code == 200
    parsed = Order.model_validate(response.json())     # raises with a precise message when the shape is wrong
    assert parsed.status == "PLACED"
```

For an existing OpenAPI or JSON Schema document use `jsonschema.validate(instance, schema)`. Contract testing between services is in [Framework Design 7](SDET_Framework_Design.md#7-contract-testing-with-pact) (Pact has Python bindings).

### 4.3 Reliability: retries and polling

- **Retries for transient network errors** belong in the client (a `urllib3` `Retry` adapter or the `tenacity` library) and not in test bodies; never retry a non-idempotent request blindly.
- **Eventual consistency:** poll for the outcome with a deadline instead of `time.sleep`:

```python
import time

def wait_until(predicate, timeout=15.0, interval=0.5, message="condition"):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = predicate()
        if result:
            return result
        time.sleep(interval)
    raise AssertionError(f"timed out waiting for {message}")

def test_order_is_eventually_shipped(api, order):
    shipped = wait_until(lambda: api.get(f"/orders/{order['id']}").json()["status"] == "SHIPPED",
                         message="order to ship")
```

### 4.4 Correlation with logs and traces

Send an identifier on every request so the application's logs and traces can be found for a failed test (see [SDET_Observability.md](SDET_Observability.md#4-using-observability-inside-tests)):

```python
@pytest.fixture
def api(request):                                  # a function-scoped variant of the session-scoped `api` fixture above
    client = ApiClient(settings.base_url, token=settings.api_token.get_secret_value())
    client.session.headers["X-Test-Id"] = request.node.nodeid       # which test sent this request
    return client
```

---

## 5. UI Testing in Python

### 5.1 Playwright for Python (with pytest-playwright)

```bash
pip install pytest-playwright && playwright install --with-deps chromium
pytest --browser chromium --base-url https://staging.example.com \
       --tracing retain-on-failure --screenshot only-on-failure --video retain-on-failure
```

The plugin provides the `browser`, `context` and `page` fixtures; each test gets a **fresh context**, so tests are isolated and cheap.

```python
import os, re
from playwright.sync_api import Page, expect

def test_login_shows_dashboard(page: Page):
    page.goto("/login")                                              # resolved against --base-url
    page.get_by_label("Email").fill("qa@example.com")
    page.get_by_label("Password").fill(os.environ["QA_PASSWORD"])
    page.get_by_role("button", name="Sign in").click()

    expect(page).to_have_url(re.compile(r".*/dashboard"))            # web-first assertions auto-wait and retry
    expect(page.get_by_role("heading", name="Dashboard")).to_be_visible()
```

```python
# conftest.py: log in once, reuse the saved session in every test
import pytest

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "storage_state": "auth/state.json", "viewport": {"width": 1280, "height": 720}}
```

- **Locators:** prefer role, label and test-id locators (`get_by_role`, `get_by_label`, `get_by_test_id`); avoid long CSS and XPath chains.
- **No explicit waits:** locators and `expect(...)` auto-wait; do not add `time.sleep`.
- **Sync or async API:** the sync API (`playwright.sync_api`) fits pytest; the async API is for asyncio code.
- **Network control:** `page.route("**/api/prices", lambda route: route.fulfill(json={...}))` stubs a call; `page.expect_response(...)` waits for one. See [Automation 2](SDET_Automation_Reference.md#2-playwright-typescript) for the concepts (they are the same in every language binding).

### 5.2 Selenium in Python with a page object

```python
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    d = webdriver.Chrome(options=options)          # Selenium Manager downloads the driver
    yield d
    d.quit()                                       # always runs, so no leaked sessions

class LoginPage:
    EMAIL = (By.ID, "email")
    PASSWORD = (By.ID, "password")
    SUBMIT = (By.CSS_SELECTOR, "button[type=submit]")
    ERROR = (By.CSS_SELECTOR, "[role=alert]")

    def __init__(self, driver, base_url):
        self.driver, self.base_url = driver, base_url
        self.wait = WebDriverWait(driver, 10)

    def open(self):
        self.driver.get(f"{self.base_url}/login")
        return self

    def login_as(self, email, password):
        self.wait.until(EC.visibility_of_element_located(self.EMAIL)).send_keys(email)
        self.driver.find_element(*self.PASSWORD).send_keys(password)
        self.driver.find_element(*self.SUBMIT).click()

    def error_text(self):
        return self.wait.until(EC.visibility_of_element_located(self.ERROR)).text

def test_wrong_password_shows_error(driver):
    page = LoginPage(driver, "https://staging.example.com").open()
    page.login_as("qa@example.com", "wrong")
    assert "invalid" in page.error_text().lower()
```

The Selenium concepts (waits, locators, grid, parallel safety) are in [Automation 1](SDET_Automation_Reference.md#1-selenium-webdriver-java) and apply unchanged; the page object keeps locators in one place, as in Java.

---

## 6. Mocking, Containers and Test Data

**Mocking Python code:** `unittest.mock` or `pytest-mock` (the `mocker` fixture). Patch **where the name is looked up**, not where it is defined.

```python
def test_price_falls_back_to_cache_when_supplier_times_out(mocker):
    mocker.patch("qa.pricing.supplier_client.get_fare", side_effect=TimeoutError)
    assert pricing.quote("LHR-JFK").source == "cache"
```

**Stubbing HTTP:** `responses` (for `requests`) and `respx` (for `httpx`) replace the network inside the test.

```python
import requests, responses

@responses.activate
def test_supplier_timeout_is_retried_once():
    responses.add(responses.GET, "https://supplier.test/fares", body=requests.exceptions.ConnectTimeout())
    responses.add(responses.GET, "https://supplier.test/fares", json={"fare": "100.00"})

    assert client.get_fare()["fare"] == "100.00"
    assert len(responses.calls) == 2                   # one failure, one retry
```

**Real dependencies in containers:**

```python
import pytest
from testcontainers.postgres import PostgresContainer

@pytest.fixture(scope="session")
def postgres():
    with PostgresContainer("postgres:15-alpine") as pg:      # started once, removed at the end
        yield pg

def test_repository_saves_order(postgres):
    url = postgres.get_connection_url()
    ...
```

The lifecycle and clean-schema strategies in [Automation 7.12](SDET_Automation_Reference.md#712-testcontainers) apply here too.

**Test data:** `Faker` for realistic values, `factory_boy` or a hand-written **builder** for objects with sensible defaults and overrides (`make_user(role="ADMIN")`), unique values per test (UUID suffixes), and cleanup through fixtures.

---

## 7. Property-Based Testing with Hypothesis

Instead of choosing examples by hand, state a **property** that must hold for *all* inputs, and let **Hypothesis** generate hundreds of inputs, including awkward ones, then **shrink** a failure to the smallest example. It suits money, parsing, state machines, and round trips (see the invariants in the [domain guides](SDET_Domain_Playbook.md)).

```python
from hypothesis import given, strategies as st

def allocate(total_minor: int, parts: int) -> list[int]:
    base, remainder = divmod(total_minor, parts)
    return [base + 1 if i < remainder else base for i in range(parts)]

@given(total=st.integers(min_value=0, max_value=10**12), parts=st.integers(min_value=1, max_value=1000))
def test_allocation_never_loses_or_invents_a_cent(total, parts):
    shares = allocate(total, parts)
    assert sum(shares) == total                      # nothing lost or created
    assert max(shares) - min(shares) <= 1            # as even as possible

@given(st.text())
def test_serialization_round_trips(value):
    assert decode(encode(value)) == value
```

- **Seeds and reproducibility:** Hypothesis stores failing examples in `.hypothesis/` and replays them; commit the database or use `@example(...)` to pin a regression case.
- **Stateful testing:** `hypothesis.stateful.RuleBasedStateMachine` generates random *sequences* of actions (create, pay, refund) and checks invariants after each one; very effective for lifecycles.
- Keep generated tests fast (limit the sizes) and deterministic (no real network in properties).

---

## 8. Domain Examples in Python

The same patterns as the Java examples in the domain guides.

**Money with `Decimal`** ([Fintech guide](SDET_Domain_Fintech.md)):

```python
from decimal import Decimal, ROUND_HALF_EVEN

def test_rounding_follows_the_documented_rule():
    assert Decimal("19.995").quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN) == Decimal("20.00")

def test_floats_are_not_money():
    assert 0.1 + 0.2 != 0.3                                           # binary floating point
    assert Decimal("0.1") + Decimal("0.2") == Decimal("0.3")
```

**A state machine tested over every pair** ([Travel guide](SDET_Domain_Travel.md)):

```python
import itertools
from enum import Enum, auto
import pytest

class State(Enum):
    CREATED = auto(); HELD = auto(); TICKETED = auto(); CANCELLED = auto(); REFUNDED = auto(); VOIDED = auto()

ALLOWED = {
    State.CREATED:   {State.HELD, State.CANCELLED},
    State.HELD:      {State.TICKETED, State.CANCELLED},
    State.TICKETED:  {State.VOIDED, State.REFUNDED},
    State.CANCELLED: set(), State.REFUNDED: set(), State.VOIDED: set(),
}

@pytest.mark.parametrize("src, dst", list(itertools.product(State, State)), ids=lambda s: s.name)
def test_transitions_follow_the_model(booking_in, src, dst):
    booking = booking_in(src)
    if dst in ALLOWED[src]:
        booking.transition_to(dst)
        assert booking.state is dst
    else:
        with pytest.raises(IllegalTransition):
            booking.transition_to(dst)
```

**Idempotency** ([Fintech guide](SDET_Domain_Fintech.md)):

```python
import uuid

def test_same_idempotency_key_charges_once(api, psp):
    key = str(uuid.uuid4())
    body = {"amount": 5000, "currency": "EUR"}

    first = api.post("/payments", json=body, headers={"Idempotency-Key": key})
    second = api.post("/payments", json=body, headers={"Idempotency-Key": key})

    assert second.json()["payment_id"] == first.json()["payment_id"]
    assert len(psp.charges_for(key)) == 1

def test_same_key_with_a_different_body_is_rejected(api):
    key = str(uuid.uuid4())
    api.post("/payments", json={"amount": 5000, "currency": "EUR"}, headers={"Idempotency-Key": key})
    r = api.post("/payments", json={"amount": 7000, "currency": "EUR"}, headers={"Idempotency-Key": key})
    assert r.status_code == 422
```

**A conservation invariant under concurrency** ([Banking guide](SDET_Domain_Banking.md)):

```python
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

def test_parallel_transfers_neither_create_nor_destroy_money(bank):
    before = bank.total_of_all_accounts()

    with ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(lambda _: bank.transfer("A", "B", Decimal("1.00")), range(200)))   # list() surfaces exceptions

    assert bank.total_of_all_accounts() == before
    assert bank.balance("A") + bank.balance("B") == bank.initial("A") + bank.initial("B")
```

Threads are fine here because the work is I/O-bound (calls to a service); for CPU-bound work use processes.

---

## 9. TypeScript (Playwright Test) Equivalents

```ts
// playwright.config.ts (excerpt)
import { defineConfig } from '@playwright/test';
export default defineConfig({
  use: { baseURL: process.env.BASE_URL ?? 'http://localhost:8080', trace: 'retain-on-failure' },
  retries: process.env.CI ? 1 : 0,
  workers: process.env.CI ? 4 : undefined,
});
```

**Fixtures with cleanup** (the equivalent of a pytest factory fixture):

```ts
import { test as base, expect } from '@playwright/test';

type User = { id: string; name: string };

export const test = base.extend<{ makeUser: (overrides?: Partial<User>) => Promise<User> }>({
  makeUser: async ({ request }, use) => {
    const createdIds: string[] = [];
    await use(async (overrides = {}) => {
      const res = await request.post('/users', { data: { name: `user-${Date.now()}`, ...overrides } });
      const user = (await res.json()) as User;
      createdIds.push(user.id);
      return user;
    });
    for (const id of createdIds) await request.delete(`/users/${id}`);   // teardown after the test
  },
});
export { expect };
```

**Table-driven tests** (parametrize):

```ts
const cases = [
  { name: 'ten percent', subtotal: 10000, coupons: ['SAVE10'], expected: 9000 },     // money in minor units: integers, not floats
  { name: 'never below zero', subtotal: 300, coupons: ['FIVEOFF'], expected: 0 },
];
for (const c of cases) {
  test(`promotion: ${c.name}`, async ({ request }) => {
    const res = await request.post('/cart/price', { data: { subtotal: c.subtotal, coupons: c.coupons } });
    expect((await res.json()).total).toBe(c.expected);
  });
}
```

**Idempotency:**

```ts
import { randomUUID } from 'node:crypto';

test('same idempotency key charges once', async ({ request }) => {
  const key = randomUUID();
  const body = { amount: 5000, currency: 'EUR' };

  const a = await request.post('/payments', { data: body, headers: { 'Idempotency-Key': key } });
  const b = await request.post('/payments', { data: body, headers: { 'Idempotency-Key': key } });

  expect(b.status()).toBe(a.status());
  expect((await b.json()).paymentId).toBe((await a.json()).paymentId);
});
```

**Polling instead of sleeping** (`expect.poll`):

```ts
test('order is eventually shipped', async ({ request }) => {
  const { id } = await (await request.post('/orders', { data: { sku: 'SKU-1', qty: 1 } })).json();
  await expect
    .poll(async () => (await (await request.get(`/orders/${id}`)).json()).status, { timeout: 15_000 })
    .toBe('SHIPPED');
});
```

**Mocking the network in a UI test:**

```ts
test('shows a message when the price service fails', async ({ page }) => {
  await page.route('**/api/prices', (route) => route.fulfill({ status: 503, json: { error: 'unavailable' } }));
  await page.goto('/checkout');
  await expect(page.getByRole('alert')).toContainText('prices are unavailable');
});
```

**Property-based tests in TypeScript:** `fast-check` plays the role of Hypothesis (`fc.assert(fc.property(fc.integer(), ...))`).

---

## 10. CI for Python and TypeScript Suites

```yaml
name: tests
on: { pull_request: {}, schedule: [{ cron: '0 2 * * *' }] }

jobs:
  python:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.12', cache: pip }
      - run: pip install -e ".[dev]" && playwright install --with-deps chromium
      - run: ruff check . && mypy src
      - run: pytest -n auto -m "not slow" --alluredir=allure-results --cov=src/qa --cov-report=xml
        env:
          QA_BASE_URL: ${{ vars.STAGING_URL }}
          QA_API_TOKEN: ${{ secrets.QA_API_TOKEN }}
      - if: always()
        uses: actions/upload-artifact@v4
        with:
          name: python-results
          path: |
            allure-results
            coverage.xml

  typescript:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix: { shard: [1, 2, 3, 4] }
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: 20, cache: npm }
      - run: npm ci && npx playwright install --with-deps
      - run: npx playwright test --shard=${{ matrix.shard }}/4 --reporter=blob
      - if: always()
        uses: actions/upload-artifact@v4
        with: { name: blob-report-${{ matrix.shard }}, path: blob-report }
```

The patterns (sharding, merging reports, secrets, caching and gates) are explained in [Automation 7](SDET_Automation_Reference.md#7-cicd-integration). Python-specific points: cache pip (or uv) by lock file, run `ruff` and `mypy` before the tests, use `pytest-xdist` for parallelism inside a job and a matrix or `pytest-split` across jobs, and keep the Playwright browsers in a cache keyed by version.

---

## 11. Interview Questions with Model Answers

### 11.1 What is a pytest fixture, and how is it different from `setUp` and `tearDown` in xUnit or TestNG?
**Model answer:** A fixture is a function that provides something a test needs, requested by naming it as a parameter. Unlike `@BeforeMethod` it is explicit (you see what a test depends on), composable (fixtures can use other fixtures), scoped (function, class, module, session) and shared through `conftest.py` without inheritance. Setup and teardown live in one place using `yield`, and teardown runs even if the test failed. Factory fixtures let a test create several objects and have them all cleaned up.

### 11.2 How do you do data-driven testing in pytest?
**Model answer:** With `@pytest.mark.parametrize`, giving names and a list of cases, ideally with `pytest.param(..., id="...")` so reports are readable. Each case is a separate test with its own result. For large or external data I load it from CSV or JSON in a fixture or a `pytest_generate_tests` hook. For rules with many inputs I prefer a table of cases for the documented examples plus a Hypothesis property for the general rule.

### 11.3 How do you run pytest tests in parallel, and what can go wrong?
**Model answer:** `pytest-xdist` (`-n auto`) runs tests in separate worker processes. What goes wrong is shared external state: the same database rows, the same user account, a fixed file name or a port. I make tests independent, give each its own data (a UUID or the `worker_id`), use one browser context per test, and keep session fixtures read-only. `--dist loadgroup` with `xdist_group` keeps tests that must share a resource on one worker. Order-dependent tests show up when I add `pytest-randomly`.

### 11.4 How do you handle flaky tests in a Python suite?
**Model answer:** First find the cause: timing (replace sleeps with polling or web-first assertions), shared state, or an unstable dependency. Allow a bounded rerun (`pytest-rerunfailures`) but report reruns as flaky, tag or quarantine repeat offenders with an owner and an expiry, and track the flake rate. `pytest-timeout` stops a hung test from blocking the run. Details of the process are in [Automation 7.7](SDET_Automation_Reference.md#77-reporting-gates-and-flaky-tests).

### 11.5 requests versus httpx versus Playwright's request context for API tests?
**Model answer:** `requests` is synchronous, ubiquitous and enough for most suites. `httpx` has the same style with `async` support, HTTP/2 and better timeouts and transport control. Playwright's `request` fixture shares cookies and authentication state with browser contexts, which is useful when API calls set up or verify a UI test. In all cases I set explicit timeouts (`requests` has none by default), reuse a session, and validate responses against a schema.

### 11.6 What does the GIL mean for test automation?
**Model answer:** The global interpreter lock lets only one thread run Python bytecode at a time, so threads do not speed up CPU-bound work. Most test work is I/O-bound (HTTP calls, waiting for a browser), where threads and `asyncio` work well because the lock is released while waiting. For CPU-bound work, or to isolate state, use processes, which is what `pytest-xdist` does. Recent Python versions are adding optional free-threaded builds, but libraries need to support them.

### 11.7 How do you mock in Python, and where do people go wrong?
**Model answer:** `unittest.mock` or `pytest-mock`'s `mocker.patch`, and `responses` or `respx` for HTTP. The common mistake is patching where a function is defined instead of where it is **looked up** (patch `module_that_uses.func`, not `module_that_defines.func`). Another is over-mocking so the test only proves the mock works; I mock at the system boundary (network, clock, third-party services) and keep the rest real, with a contract test to stop the stub drifting from the real service.

### 11.8 What is property-based testing, and where would you use it?
**Model answer:** Instead of hand-picked examples, you state a property that must hold for all inputs (an allocation never loses a cent, decode of encode returns the original, a state machine never reaches an illegal state) and Hypothesis generates many inputs, including edge cases, then shrinks a failure to a minimal example. I use it for money and rounding, parsers and serializers, and stateful lifecycles, alongside a few example tests that document the rules.

### 11.9 How do you choose between Python and Java for a test framework?
**Model answer:** I follow the team and the system. If the developers and the platform are Java, a Java framework shares code, libraries and skills, and the language's static typing helps a large suite. Python is faster to write, strong for API, data and AI-evaluation work, and a good fit where the team already uses it. Either way, the design is the same: layered, thread-safe, configurable, and with the same CI practices. I avoid mixing languages in one suite without a reason, and I use type hints and a linter in Python to get some of the safety Java gives for free.

### 11.10 How would you test money-handling code in Python?
**Model answer:** Never `float`. Use `Decimal` (or integers in minor units) with an explicit rounding mode from the business rule, `ROUND_HALF_EVEN` or `ROUND_HALF_UP`. Table-driven tests for the documented cases, a Hypothesis property that allocation sums to the total and differs by at most one unit, tests for currency exponents (0, 2 and 3 decimals), and assertions on the ledger, not only on the response. See the [Fintech guide](SDET_Domain_Fintech.md).

### Practice prompts (answer aloud)
1. Port a TestNG page-object test with a `ThreadLocal` driver to pytest and explain how the lifecycle changes.
2. Design the fixtures for an API suite that needs an authenticated client, a cleaned-up order and a unique user per test, running with `-n 8`.
3. Write a Hypothesis property for a function that splits a bill between N people.
4. A Playwright test passes locally and fails in CI. List what you check, and which pytest-playwright options help.
5. Convert the idempotency test to TypeScript, and explain what is the same and what differs.
