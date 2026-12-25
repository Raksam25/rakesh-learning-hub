# Python Reference for SDETs

*Last updated: 2026-12-25.*

> The Python an SDET needs: language fundamentals that cause real test bugs, functions and decorators, classes and typing, errors, concurrency, packaging, pytest internals (hooks and plugins), and how to design a Python test framework. It is the language background for [SDET_Python_Reference.md](SDET_Python_Reference.md) (working pytest, API, UI and CI examples). Java-side equivalents are in [SDET_Java_Reference.md](SDET_Java_Reference.md); the TypeScript counterpart is [TypeScript_Reference.md](TypeScript_Reference.md).

## Table of Contents
1. [Fundamentals That Cause Real Test Bugs](#1-fundamentals-that-cause-real-test-bugs)
2. [Functions, Closures, Decorators and Context Managers](#2-functions-closures-decorators-and-context-managers)
3. [Iterators, Generators and Comprehensions](#3-iterators-generators-and-comprehensions)
4. [Classes, Dataclasses and Protocols](#4-classes-dataclasses-and-protocols)
5. [Type Hints, mypy and pydantic](#5-type-hints-mypy-and-pydantic)
6. [Exceptions and Assertions](#6-exceptions-and-assertions)
7. [Concurrency: GIL, Threads, asyncio, Processes](#7-concurrency-gil-threads-asyncio-processes)
8. [Modules, Packaging and Environments](#8-modules-packaging-and-environments)
9. [pytest Internals: Hooks, Plugins and Fixtures](#9-pytest-internals-hooks-plugins-and-fixtures)
10. [Reliability Toolkit: Retry, Polling, Time and Logging](#10-reliability-toolkit-retry-polling-time-and-logging)
11. [Designing a Python Test Framework (Architect View)](#11-designing-a-python-test-framework-architect-view)
12. [Question Index](#12-question-index)

---

## 1. Fundamentals That Cause Real Test Bugs

**Everything is an object and names are references.** Assignment binds a name to an object; it never copies.

| | Mutable | Immutable |
|---|---|---|
| Types | `list`, `dict`, `set`, `bytearray`, most classes | `int`, `float`, `str`, `tuple`, `frozenset`, `bytes`, `bool`, `None` |

```python
a = [1, 2]
b = a                 # same object
b.append(3)           # a is now [1, 2, 3]
c = a.copy()          # shallow copy (a[:], list(a)); copy.deepcopy(a) for nested data
```

**`is` vs `==`:** `==` compares values, `is` compares **identity**. Use `is` only for `None` (`if x is None`). Small ints and some strings are cached, so `a is b` can be `True` by accident; never rely on it.

**Mutable default argument (the classic bug):** the default is created **once**, when the function is defined, and shared by every call.

```python
def add_item(item, items=[]):          # BUG: one list shared across calls
    items.append(item); return items

def add_item(item, items=None):        # fix
    items = [] if items is None else items
    items.append(item); return items
```

In tests this shows up as shared state between tests that "pass alone and fail together".

**Truthiness:** falsy values are `None`, `False`, `0`, `0.0`, `""`, `[]`, `{}`, `set()`, `()`. `if not items` is idiomatic, but `if not value` is wrong when `0` or `""` is valid, so compare against `None` explicitly.

**Scope (LEGB):** Local, Enclosing, Global, Built-in. Assigning to a name inside a function makes it local; use `nonlocal` (enclosing) or `global` to rebind. Closures in loops capture the **variable**, not its value (`[lambda: i for i in range(3)]` all return 2; bind with `lambda i=i: i`).

**Numbers:** `float` is binary: `0.1 + 0.2 != 0.3`. For money use `decimal.Decimal` built **from strings** (`Decimal("0.10")`) or integer minor units. For approximate checks use `pytest.approx` or `math.isclose`. `/` is true division, `//` floors (toward negative infinity: `-7 // 2 == -4`), and `round()` uses **banker's rounding** (`round(2.5) == 2`).

**Strings and bytes:** `str` is Unicode text and `bytes` is raw data; decode and encode explicitly (`.decode("utf-8")`). Open files with `encoding="utf-8"`. Prefer f-strings: `f"{name!r}: {total:,.2f}"`.

**Dictionaries** keep insertion order. Useful: `d.get(k, default)`, `setdefault`, `collections.defaultdict`, `Counter`, `{**a, **b}` and `a | b` (merge, right wins), `dict(zip(keys, values))`.

**Unpacking:** `first, *rest = items`, `a, b = b, a`, `def f(*args, **kwargs)`, `f(*list, **dict)`. Keyword-only parameters come after `*`: `def f(a, *, timeout=5)`.

**Copying:** `copy.copy` (shallow) vs `copy.deepcopy`. Test data templates should be deep-copied before modification, or built by a function each time.

**Equality of floats, order of sets:** sets and dict keys need **hashable** (immutable) items. Set iteration order is not guaranteed; sort before comparing or compare as sets.

---

## 2. Functions, Closures, Decorators and Context Managers

**First-class functions:** functions are objects, passed and returned like any value. A **closure** is a function that remembers variables from its enclosing scope.

```python
def make_prefixer(prefix):
    def add(text):                    # remembers `prefix`
        return f"{prefix}{text}"
    return add

user_id = make_prefixer("user-")
user_id("42")                          # 'user-42'
```

**Decorators** wrap a function to add behaviour. Always use `functools.wraps` so the name, docstring and signature survive (pytest relies on them).

```python
import functools, time, logging
import requests
log = logging.getLogger(__name__)

def timed(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            log.info("%s took %.3fs", fn.__name__, time.perf_counter() - start)
    return wrapper

# requests has its own exceptions: the built-in ConnectionError and TimeoutError do NOT catch them (same for httpx)
def retry(times=2, on=(requests.ConnectionError, requests.Timeout)):   # decorator WITH arguments: one more layer
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*a, **kw):
            for attempt in range(1, times + 1):
                try:
                    return fn(*a, **kw)
                except on:
                    if attempt == times:
                        raise
        return wrapper
    return deco

@retry(times=2)                                     # two attempts = one retry
@timed
def get_order(order_id): ...
```

Stacked decorators apply bottom-up. pytest's own `@pytest.fixture`, `@pytest.mark.*` and `@pytest.mark.parametrize` are decorators.

**Context managers** guarantee cleanup (the Python `try/finally` and Java's try-with-resources).

```python
from contextlib import contextmanager

@contextmanager
def temp_user(api):
    user = api.create_user()
    try:
        yield user                     # body of the `with` runs here
    finally:
        api.delete_user(user["id"])    # runs even if the test fails

with temp_user(api) as user:
    ...
```

Classes implement `__enter__`/`__exit__`. `contextlib.ExitStack` manages a **dynamic number** of resources, useful for cleanup of objects created in a loop. `pytest.raises`, `monkeypatch.context()` and `unittest.mock.patch` are context managers.

**Other function features:** `lambda` (one expression only), `functools.partial` (pre-fill arguments), `functools.lru_cache` (memoise pure functions; careful with mutable arguments and stale data), `*args`/`**kwargs`, keyword-only and positional-only (`/`) parameters, and `typing.Callable` for type hints.

---

## 3. Iterators, Generators and Comprehensions

**Comprehensions** are concise and fast for building collections:

```python
ids = [u["id"] for u in users if u["active"]]                 # list
by_id = {u["id"]: u for u in users}                           # dict
roles = {u["role"] for u in users}                            # set
total = sum(o["amount"] for o in orders)                      # generator expression (lazy, no list built)
```

Keep them readable: if it needs two nested loops and a condition, use a normal loop.

**Generators** produce values lazily with `yield`; memory use stays flat for huge data (a 2 GB log file, a paged API).

```python
def pages(client, url):
    page = 1
    while True:
        data = client.get(url, params={"page": page}).json()
        if not data["items"]:
            return
        yield from data["items"]
        page += 1

first_failed = next((o for o in pages(api, "/orders") if o["status"] == "FAILED"), None)
```

A generator is **single-use**: iterating twice yields nothing the second time (a common surprise when a fixture returns a generator expression). `yield` in a pytest fixture is a different use of the same idea: the code before `yield` is setup, after it is teardown.

**`itertools` and friends:** `itertools.product` (combinations of test inputs), `chain`, `islice`, `groupby` (input must be sorted), `zip_longest`; `enumerate`, `zip(strict=True)`, `any`/`all`, `sorted(key=...)`, `min`/`max(key=...)`, `operator.itemgetter`.

---

## 4. Classes, Dataclasses and Protocols

```python
class Account:
    def __init__(self, owner: str, balance: int = 0):
        self.owner = owner
        self._balance = balance           # underscore = "internal" by convention, not enforced

    @property
    def balance(self) -> int: return self._balance

    @classmethod
    def empty(cls, owner): return cls(owner)          # alternative constructor

    @staticmethod
    def valid_owner(name): return bool(name.strip())

    def __repr__(self): return f"Account({self.owner!r}, {self._balance})"
    def __eq__(self, other): return isinstance(other, Account) and (self.owner, self._balance) == (other.owner, other._balance)
    __hash__ = None                        # defining __eq__ without __hash__ makes it unhashable
```

**`dataclass`** removes the boilerplate (`__init__`, `__repr__`, `__eq__`) and is the standard shape for **test data objects and builders**:

```python
from dataclasses import dataclass, replace

@dataclass(frozen=True)                    # immutable; hashable as long as every field is hashable
class Order:
    sku: str
    qty: int = 1
    coupons: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()              # a tuple, not a list: see below

base = Order(sku="SKU-1")
bulk = replace(base, qty=100)               # copy with one change: a tiny "builder"
```

A **mutable** field needs `tags: list[str] = field(default_factory=list)`, never `= []` (the same shared-default bug; `dataclass` rejects it). Avoid it in a frozen class: hashing the object then raises `TypeError`, and `replace()` gives both copies the **same** list.

**Composition over inheritance:** a `CheckoutPage` should *have* a `Page`, not extend a base class with 40 methods. Use inheritance for real "is-a" relationships only.

**Duck typing and `Protocol`:** Python does not need an interface keyword, but a `typing.Protocol` documents and type-checks the expected shape without forcing inheritance, ideal for swappable clients and fakes.

```python
from typing import Protocol

class PaymentGateway(Protocol):
    def charge(self, amount: int, currency: str) -> str: ...

class FakeGateway:                           # no inheritance needed; mypy checks the shape
    def charge(self, amount, currency): return "pay_1"

def checkout(gw: PaymentGateway): ...
```

`abc.ABC` with `@abstractmethod` is the stricter alternative when you want instantiation of an incomplete subclass to fail.

**Dunder methods worth knowing:** `__repr__` (readable failures; pytest shows it in assertion diffs), `__eq__`/`__hash__`, `__len__`, `__iter__`, `__getitem__`, `__enter__`/`__exit__`, `__call__`, `__post_init__` (dataclass validation).

**Class vs instance attributes:** a mutable class attribute (`items = []` in the class body) is **shared by all instances**, the class-level twin of the mutable default bug.

**`__slots__`, descriptors, metaclasses** are rarely needed in test code; know they exist and avoid cleverness.

---

## 5. Type Hints, mypy and pydantic

Type hints are **not enforced at runtime**. They document intent and let **mypy** (or pyright) catch errors before the tests run.

```python
from typing import Any, Literal, TypedDict, Optional

def total(orders: list[dict[str, Any]], currency: str = "EUR") -> int: ...
def find(users: list[User], id: str) -> User | None: ...        # 3.10+ union syntax

Env = Literal["dev", "stage", "prod"]

class OrderJson(TypedDict):          # shape of a dict (e.g. a JSON response)
    id: str
    status: str
```

Use `mypy --strict` on the framework code (not necessarily on every test). Prefer `object` or a concrete type over `Any`; `Any` switches checking off.

**pydantic** validates data **at runtime** at the boundary (API responses, configuration), which is where type hints alone cannot help:

```python
from pydantic import BaseModel, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class OrderResponse(BaseModel):
    id: str
    status: Literal["NEW", "PAID", "SHIPPED"]
    total: int = Field(ge=0)

order = OrderResponse.model_validate(resp.json())        # raises a precise error if the contract is broken

class Settings(BaseSettings):                             # environment-driven config, validated at start-up
    model_config = SettingsConfigDict(env_prefix="QA_", env_file=".env")
    base_url: str
    api_token: SecretStr                                  # printed as '**********'; read it with get_secret_value()
    timeout_s: float = 10
```

A contract change then fails with *"field `total`: Input should be greater than or equal to 0"* rather than a vague `KeyError` deep in a test. `SecretStr` keeps **secrets** out of repr and logs.

---

## 6. Exceptions and Assertions

```python
try:
    res = client.get("/orders/1", timeout=5)
    res.raise_for_status()
except requests.Timeout:
    ...                                   # catch the most specific type
except requests.HTTPError as e:
    raise OrderLookupError("order 1") from e      # chain: keeps the original cause in the traceback
else:
    ...                                   # runs only when no exception
finally:
    ...                                   # always runs
```

- **Never use a bare `except:` or `except Exception: pass`.** It swallows `AssertionError` and real failures, and turns a broken test green. Catch what you can handle, and re-raise the rest.
- **Define a small exception hierarchy** for the framework (`FrameworkError` → `ConfigError`, `ApiError`, `ElementNotReady`) so callers can catch by category and failures are readable.
- `raise ... from e` preserves the cause; a plain `raise` inside `except` re-raises unchanged.
- **`assert` in pytest** is rewritten to show detailed diffs of both sides. Add a message for context: `assert resp.status_code == 201, resp.text`. In normal code, `assert` is **removed with `python -O`**, so never use it for runtime validation.
- **`pytest.raises`** checks an expected exception, and `match=` checks the message: `with pytest.raises(ValueError, match="negative"): ...`. `pytest.approx` for floats, `pytest.warns` for warnings.
- **Soft assertions:** pytest stops at the first failed `assert`. Use `pytest-check` (`check.equal(...)`) or collect errors in a list and assert once, when a test genuinely needs to report several independent problems.
- **Assertion helpers** that wrap `assert` should use `__tracebackhide__ = True` so the failure points at the test line, not the helper.

---

## 7. Concurrency: GIL, Threads, asyncio, Processes

| Model | Good for | Notes |
|---|---|---|
| **Threads** (`threading`, `ThreadPoolExecutor`) | I/O-bound work (HTTP calls, waiting) | The GIL lets only one thread run Python bytecode at a time, but it is released during I/O |
| **`asyncio`** | Many concurrent I/O tasks in one thread | Cooperative: switches only at `await`; needs async libraries (`httpx.AsyncClient`, Playwright async API) |
| **Processes** (`multiprocessing`, **pytest-xdist**) | CPU-bound work and isolation | Separate memory, so no shared state; arguments must be picklable |

```python
from concurrent.futures import ThreadPoolExecutor, as_completed

with ThreadPoolExecutor(max_workers=8) as pool:                       # bounded concurrency
    futures = {pool.submit(client.get, f"/items/{i}"): i for i in ids}
    results = {futures[f]: f.result() for f in as_completed(futures)}   # f.result() re-raises the task's exception
```

```python
import asyncio, httpx

async def fetch_all(urls):
    sem = asyncio.Semaphore(10)                                       # limit concurrency
    async with httpx.AsyncClient(timeout=10) as client:
        async def one(u):
            async with sem:
                return (await client.get(u)).status_code
        return await asyncio.gather(*(one(u) for u in urls))          # gather(return_exceptions=True) collects failures
```

**Gotchas**
- A blocking call (`time.sleep`, `requests.get`) inside `async` code **blocks the whole event loop**; use `await asyncio.sleep` or an async client, or `await asyncio.to_thread(fn)`.
- **Forgetting `await`** returns a coroutine that never runs (Python warns *"coroutine was never awaited"*), the same bug as a missing `await` in Playwright TypeScript.
- **Event loops in tests:** `pytest-asyncio` with `asyncio_mode = "auto"` runs `async` tests without a marker, but still gives **each test its own loop**. To share a session-scoped async client, use one loop for everything: set `asyncio_default_fixture_loop_scope` and `asyncio_default_test_loop_scope` to `"session"`. `anyio` is an alternative. Do not call `asyncio.run` inside a running loop.
- **Thread safety:** shared mutable state needs a `Lock`. Better is to share nothing: per-thread clients and per-test data. Selenium `WebDriver` and `requests.Session` are **not** safe to share across threads.
- **pytest-xdist** runs workers as separate processes, so session fixtures run once **per worker**. Use `worker_id` for unique ports, schemas and users, and a file lock (`filelock`) for truly one-time setup.
- Free-threaded (no-GIL) builds are becoming available (3.13+), but many libraries do not support them yet; do not assume them.

---

## 8. Modules, Packaging and Environments

- **Virtual environment per project** (`python -m venv .venv`, or **uv**, Poetry, PDM). Never install test dependencies globally.
- **`pyproject.toml`** is the single configuration file: dependencies, optional dependency groups (`dev`, `test`), tool config (`[tool.pytest.ini_options]`, `[tool.ruff]`, `[tool.mypy]`). Commit a **lock file** (`uv.lock`, `poetry.lock`) and install from it in CI for reproducible runs; pin the Python minor version.
- **`src/` layout** (`src/qa/...`) with `pip install -e .` prevents tests accidentally importing the working directory instead of the installed package.
- **Imports:** absolute imports (`from qa.pages import LoginPage`) over relative ones; avoid **circular imports** by moving shared types into a lower layer or importing inside the function. `__init__.py` marks a package; keep it light (no side effects like starting a browser).
- **Import-time side effects** (reading env vars, opening connections) break test collection. Do the work in functions and fixtures.
- **`if __name__ == "__main__":`** guards script entry points; expose CLIs with `[project.scripts]`.
- **Tooling baseline:** `ruff` (lint and format), `mypy`, `pytest`, `pre-commit` hooks, and the same commands in CI.
- **Dependency hygiene:** pin or constrain versions, run `pip-audit`, review lock-file diffs, and upgrade on a schedule (a Selenium or Playwright bump can change behaviour).
- **Distribution:** shared fixtures, clients and utilities become an **internal package** on a private index (versioned, with a changelog) instead of being copied between repos.

---

## 9. pytest Internals: Hooks, Plugins and Fixtures

**Fixture mechanics worth knowing**
- **Resolution:** a test names fixtures as parameters; pytest builds a dependency graph and resolves them by **scope** (`function` < `class` < `module` < `package` < `session`). A fixture can only depend on fixtures of **equal or wider** scope.
- **Lookup order:** closest `conftest.py` wins, so a deeper directory can override a fixture; test modules can override too.
- **`autouse=True`** runs without being requested: use sparingly (logging, clock freeze), because hidden setup is hard to debug.
- **Factory fixtures** return a function so a test can create several objects, with cleanup tracked in the fixture.
- **`request`** gives a fixture access to the requesting test (`request.node`, `request.param` for parametrized fixtures, `request.addfinalizer`).
- **Built-ins:** `tmp_path`, `monkeypatch`, `capsys`/`caplog`, `request`, `pytestconfig`, `record_property`.
- Inspect it: `pytest --fixtures`, `--setup-show` (see the order of setup and teardown), `--collect-only`.

**Hooks** let you change pytest itself. Put them in `conftest.py` or a plugin.

```python
# conftest.py
import pytest

def pytest_addoption(parser):                                   # custom CLI option
    parser.addoption("--env", default="stage", choices=["dev", "stage", "prod"], help="target environment")

@pytest.fixture(scope="session")
def env(pytestconfig):
    return pytestconfig.getoption("--env")

def pytest_collection_modifyitems(config, items):               # skip or reorder tests after collection
    if config.getoption("--env") == "prod":
        skip_prod = pytest.mark.skip(reason="not safe for prod")
        for item in items:
            if "destructive" in item.keywords:
                item.add_marker(skip_prod)

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):                      # evidence on failure (screenshot, page source)
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed and "page" in item.funcargs:
        path = f"artifacts/{item.nodeid.replace('/', '_').replace('::', '__')}.png"
        item.funcargs["page"].screenshot(path=path)
        report.sections.append(("screenshot", path))
```

Other useful hooks: `pytest_generate_tests` (dynamic parametrization from a file or an API), `pytest_configure` (register markers), `pytest_sessionstart`/`pytest_sessionfinish` (one-time setup, publish results), `pytest_terminal_summary`.

**Markers:** register them (`markers =` in config) and run with `--strict-markers`, so a typo like `@pytest.mark.smok` is an error rather than a silently unselected test. Select with `-m "smoke and not slow"`.

**Plugins:** a plugin is a module with hooks and fixtures, shipped as a package with an **entry point** (`[project.entry-points.pytest11]`), and loaded automatically on install. This is how a platform team gives 50 teams the same fixtures, markers, reporting and failure evidence by adding one dependency.

**Useful ecosystem:** `pytest-xdist` (parallel), `pytest-rerunfailures` and `pytest-timeout`, `pytest-randomly` (finds order dependence), `pytest-repeat` (reproduce flakes), `pytest-check` (soft assertions), `pytest-mock`, `pytest-cov`, `pytest-html` / `allure-pytest`, `pytest-bdd`, `pytest-playwright`, `pytest-split` (shard by duration), `pytest-asyncio`.

**Diagnosing a slow or flaky suite:** `--durations=20` (slowest tests and setups), `-p no:randomly` vs random order, `--lf` / `--ff` (last failed first), `-x --pdb` (debug the first failure), `-k` (select by name), and `pytest -n 0` (turn xdist off to separate a parallelism problem from a test problem).

---

## 10. Reliability Toolkit: Retry, Polling, Time and Logging

**Retry only transient failures, with backoff and jitter** (`tenacity` is the standard library for it):

```python
import requests
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential_jitter

# for httpx, use httpx.TransportError; never retry AssertionError or 4xx
@retry(retry=retry_if_exception_type((requests.ConnectionError, requests.Timeout)),
       stop=stop_after_attempt(2), wait=wait_exponential_jitter(initial=0.2, max=5), reraise=True)
def call_service(): ...
```

**Poll for a condition with a deadline** and report the last value on failure:

```python
import time

def wait_until(fn, *, timeout=30, interval=0.5, desc="condition"):
    deadline, last = time.monotonic() + timeout, None
    while time.monotonic() < deadline:
        last = fn()
        if last: return last
        time.sleep(interval)
    raise TimeoutError(f"{desc} not met within {timeout}s; last value: {last!r}")

wait_until(lambda: api.get_order(oid)["status"] == "PAID", desc=f"order {oid} paid")
```

Use `time.monotonic()` (not `time.time()`) for durations: it never goes backwards.

**Control time and randomness.** Use `freezegun` or `time-machine` to freeze the clock (`@freeze_time("2026-01-31")`) for expiry, month-end and DST tests; seed random data (`Faker.seed(1234)`, `random.Random(seed)`), and **print the seed on failure** so a failing run can be reproduced.

**Logging, not `print`:** use the `logging` module with a named logger per module, `caplog` to assert on log output, and structured fields (test id, correlation id). pytest captures logs and shows them for failed tests only (`log_cli = true` for live output). Never log secrets, tokens or full card numbers.

**Isolation helpers:** `tmp_path` for files, `monkeypatch.setenv` and `monkeypatch.setattr` (undone automatically), `responses`/`respx` for HTTP stubs, `unittest.mock.patch` **where the name is looked up** (see question 11.7 in the examples file).

---

## 11. Designing a Python Test Framework (Architect View)

| Concern | Design guidance |
|---|---|
| **Layers** | Tests (intent) → page objects, API clients and domain helpers → drivers (Playwright/Selenium, `httpx`). Tests hold no selectors and no raw HTTP. Dependencies point downward only. |
| **Fixtures** | Small, composable, typed. Function scope for isolation, session scope only for read-only or expensive-and-safe resources. No `BaseTest` inheritance; a platform **plugin** provides shared fixtures and hooks. |
| **Typing** | `mypy --strict` on the framework package; `Protocol` for swappable clients; `pydantic` models for API contracts and config. Validate at the boundary. |
| **Config** | `pydantic-settings`: defaults → env file → environment variables → CLI option. Fail fast on bad config. Secrets from the CI secret store, masked in logs and reports. |
| **Test data** | Factories and builders (`dataclass` + `replace`, `factory_boy`, Faker with a logged seed). Create through the **API**, clean up by owner tag, unique data per test and per xdist worker. |
| **Parallelism** | `pytest-xdist` inside a job, `pytest-split` or a CI matrix across jobs; tests independent; `pytest-randomly` in CI to catch order dependence (with `pytest-split`, add `--splitting-algorithm least_duration`, or tests are skipped: [CI example](SDET_Python_Reference.md#102-ci)). |
| **Reliability** | No fixed sleeps (`wait_until`, web-first assertions); retries only on transient errors; rerun results labelled **flaky** with an owner and expiry; `pytest-timeout` on every test. |
| **Reporting** | JUnit XML for CI, Allure or HTML for people; screenshot/trace/log on failure through a hook; link a failure to the build, commit and owner; track flake rate and duration trend. |
| **Governance** | `ruff`, `mypy` and tests of the framework itself are a **required CI gate**; a template repo or cookiecutter; `CODEOWNERS`; a contribution guide; semantic versioning and a deprecation policy for the shared package. |
| **Distribution** | Publish `qa-core` (fixtures, clients, plugin) to a private index; product teams depend on a version range and upgrade on a schedule. |
| **Polyglot** | Share **contracts**, not code: OpenAPI and JSON Schema generate Python (pydantic) and TypeScript (Zod) models, and Pact verifies both. |

**Trade-off to articulate:** Python gives fast authoring and a strong data/API/AI ecosystem, at the cost of weaker compile-time guarantees (mitigated by typing and linting) and GIL limits (mitigated by processes). State why you chose it for **this** team, not in general.

General principles (language-neutral): [Framework Design 10](SDET_Framework_Design.md#10-framework-design-principles-lead-sdet--architect-level) and the language mapping in [10.13](SDET_Framework_Design.md#1013-language-mapping-where-each-principle-is-implemented). More on structure: [Automation Reference 1.9](SDET_Automation_Reference.md#19-page-object-model-and-framework-design). Working examples: [SDET_Python_Reference.md](SDET_Python_Reference.md).

---

## 12. Question Index

| Topic | Covered in |
|---|---|
| Mutable vs immutable, `is` vs `==`, mutable default arguments, truthiness, scope (LEGB), float and `Decimal` | 1 |
| Closures, decorators (with arguments), `functools.wraps`, context managers, `ExitStack` | 2 |
| Generators, comprehensions, `itertools`, single-use iterators | 3 |
| Dataclasses, `Protocol` vs `ABC`, composition, dunder methods, shared class attributes | 4 |
| Type hints, mypy, `TypedDict`, pydantic validation and settings | 5 |
| Exception design, bare `except`, `raise from`, `pytest.raises`, soft assertions | 6 |
| GIL, threads vs `asyncio` vs processes, blocking the event loop, xdist worker state | 7 |
| `pyproject.toml`, lock files, `src` layout, imports, internal packages | 8 |
| Fixture scopes and lookup, hooks (`addoption`, `makereport`, `collection_modifyitems`), plugins, diagnosing slow suites | 9 |
| Retry with backoff, polling, frozen time, seeds, logging | 10 |
| Framework layering, config, data, reporting, governance, polyglot contracts | 11 |

### Staff-Level Scenario Questions (practise answering aloud)

1. **"Two tests pass alone and fail together."** Shared mutable default or class attribute, a module-level cache, session-scoped fixtures mutated by tests, shared external data; confirm with `pytest-randomly` and `-p no:randomly`, `--setup-show` (1, 4, 9).
2. **"Add a screenshot and the browser console log to every failing UI test across 30 repos."** A `pytest_runtest_makereport` hook inside a shared plugin, shipped as a versioned package with an entry point (9, 11).
3. **"Our async API suite is slower than the sync one."** A blocking call inside the event loop, no concurrency limit or too much of it, one client per request, or CPU-bound parsing; use `to_thread`, a semaphore and a shared client (7).
4. **"Design the fixtures for an API suite that needs an authenticated client, a cleaned-up order and a unique user per test, at `-n 8`."** Session token per worker, factory fixtures with cleanup, `worker_id`-based data (9, 11).
5. **"A date-dependent test fails on the last day of the month."** Freeze time, parametrize month-end, leap-year and DST cases; never use real "now" in assertions (10).
6. **"Python or Java for a new org-wide framework?"** Follow the team and system, weigh typing and ecosystem, and share contracts rather than code if both exist (11).
7. **"How do you stop the framework from rotting?"** Typed and linted, tested like product code, owned, versioned, with deprecation and a public changelog (8, 11).
