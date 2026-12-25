# JavaScript Reference for SDETs

*Last updated: 2026-12-25.*

> The JavaScript (and a little TypeScript) an SDET needs: language fundamentals, asynchronous code, and how JavaScript is
> used in test automation. Answers the JavaScript questions in [SDET_Interview_Questions.md](SDET_Interview_Questions.md)
> (Easy 1.11 and Hard 2.9). It is also the language background for the Playwright section of
> [SDET_Automation_Reference.md](SDET_Automation_Reference.md#2-playwright-typescript).

> Next: [TypeScript_Reference.md](TypeScript_Reference.md) (types, fixtures, config, CI) and [Python_Reference.md](Python_Reference.md).

## Table of Contents
1. [Variables, Scope and Hoisting](#1-variables-scope-and-hoisting)
2. [Types, Equality and Truthiness](#2-types-equality-and-truthiness)
3. [Functions, `this` and Closures](#3-functions-this-and-closures)
4. [Objects, Prototypes and Copying](#4-objects-prototypes-and-copying)
5. [Asynchronous JavaScript](#5-asynchronous-javascript)
6. [JavaScript in Test Automation](#6-javascript-in-test-automation)
7. [TypeScript Essentials for Playwright](#7-typescript-essentials-for-playwright)
8. [Node.js for SDETs](#8-nodejs-for-sdets)
9. [Designing a JS/TS Test Framework (Architect View)](#9-designing-a-jsts-test-framework-architect-view)
10. [Question Index](#10-question-index)

---

## 1. Variables, Scope and Hoisting

| | `var` | `let` | `const` |
|---|---|---|---|
| Scope | **Function** (ignores blocks) | **Block** | **Block** |
| Re-declare in same scope | Allowed | Error | Error |
| Re-assign | Yes | Yes | **No** (the binding is fixed) |
| Hoisted | Yes, initialised to `undefined` | Yes, but in the **temporal dead zone** until the declaration | Same as `let` |

```js
if (true) { var a = 1; let b = 2; }
console.log(a);   // 1   (var leaks out of the block)
console.log(b);   // ReferenceError (let is block-scoped)

const user = { name: 'A' };
user.name = 'B';          // allowed: const protects the binding, not the object's contents
user = {};                // TypeError
```

Use `const` by default, `let` when you must re-assign, and avoid `var`.

**Scope** is where a name is visible: **global**, **function**, **block**, and **module** (each file in an ES module has its own scope). Inner scopes see outer variables, not the reverse; this lookup chain is the **scope chain**.

**Hoisting:** declarations are processed before the code runs, so they can be referenced earlier in their scope.

```js
console.log(x);   // undefined   (var is hoisted, value is not)
var x = 5;

console.log(y);   // ReferenceError: cannot access 'y' before initialization (TDZ)
let y = 5;

sayHi();                                  // works: function declarations are fully hoisted
function sayHi() { console.log('hi'); }

greet();                                  // TypeError: greet is not a function (only the var is hoisted)
var greet = function () {};
```

---

## 2. Types, Equality and Truthiness

- **Primitive types (7):** `string`, `number`, `bigint`, `boolean`, `undefined`, `null`, `symbol`. They are **immutable** and compared **by value**.
- **Non-primitive:** objects (including arrays, functions, dates, maps and sets). They are **mutable** and compared **by reference**, so `{} === {}` is `false`.
- `typeof` returns the type name, with two quirks: `typeof null === 'object'` (a historical bug) and `typeof function(){} === 'function'`. Use `Array.isArray(x)` for arrays.

**`==` vs `===`:** `===` (strict) compares value and type with no conversion. `==` (loose) **coerces** types first, with surprising results (`0 == ''` is `true`, `'1' == 1` is `true`, `null == undefined` is `true`). **Use `===`** (the one deliberate use of `== null` is to test for null or undefined in one check).

**Falsy values (exactly eight):** `false`, `0`, `-0`, `0n`, `''`, `null`, `undefined`, `NaN`. Everything else is **truthy**, including `'0'`, `'false'`, `[]` and `{}`.

**`NaN`:** "not a number", the result of an invalid numeric operation (`0 / 0`, `Number('abc')`). It is of type `number`, and it is **not equal to itself**: `NaN === NaN` is `false`. Test with `Number.isNaN(x)` (preferred over the global `isNaN`, which coerces first).

**`null` vs `undefined`:** `undefined` means "no value has been assigned" (an uninitialised variable, a missing property, a function with no return). `null` is an **explicit "no value"** that a developer sets on purpose. Use `??` (nullish coalescing) and `?.` (optional chaining) to handle both:

```js
const timeout = config.timeout ?? 5000;     // only null/undefined fall back (0 and '' are kept)
const city = user?.address?.city;           // undefined instead of a TypeError if a link is missing
```

**Strict mode** (`'use strict'` at the top of a file or function) turns silent mistakes into errors: assigning to an undeclared variable throws, `this` is `undefined` inside a plain function call, duplicate parameter names and assignments to read-only properties are errors. **ES modules and classes are strict automatically**, and TypeScript output normally is too.

---

## 3. Functions, `this` and Closures

**Function forms:** declaration (`function f() {}`, hoisted), expression (`const f = function () {}`), arrow (`const f = () => {}`), and methods.

**`this` depends on how a function is called:**

| Context | `this` is |
|---|---|
| Plain function call | `undefined` in strict mode (the global object in sloppy mode) |
| Method call `obj.m()` | `obj` |
| Constructor `new F()` | The new object |
| `call` / `apply` / `bind` | Whatever you pass |
| **Arrow function** | **Inherited from the enclosing scope** (lexical); it never has its own |
| DOM event handler (regular function) | The element |

**Arrow vs normal functions:** an arrow function has no `this`, `arguments` or `prototype` of its own and cannot be used with `new`. That makes it ideal for callbacks that need the outer `this`, and wrong for object methods that need their own.

```js
const page = {
  name: 'login',
  regular() { setTimeout(function () { console.log(this.name); }, 0); },   // undefined (this lost)
  arrow()   { setTimeout(() => { console.log(this.name); }, 0); },          // 'login'
};
```

**`call`, `apply`, `bind`** set `this` explicitly:

```js
function describe(greeting, punct) { return `${greeting}, ${this.name}${punct}`; }
describe.call(user, 'Hi', '!');        // arguments listed
describe.apply(user, ['Hi', '!']);     // arguments as an array
const f = describe.bind(user, 'Hi');   // returns a NEW function with this (and optionally args) fixed
f('!');
```

**Closure:** a function **remembers the variables of the scope where it was created**, even after that scope has finished. It is how private state, factories and callbacks work.

```js
function makeCounter() {
  let count = 0;                 // private, kept alive by the returned function
  return () => ++count;
}
const next = makeCounter();
next(); next();                  // 1, 2
```

**Automation example:** a retry helper that remembers its settings, or a locator factory.

```js
const byTestId = (id) => (page) => page.locator(`[data-testid="${id}"]`);   // closure over id
const checkout = byTestId('checkout');
await checkout(page).click();

function withRetry(fn, attempts) {
  return async (...args) => {
    for (let i = 1; ; i++) {
      try { return await fn(...args); }
      catch (e) { if (i >= attempts) throw e; }     // `attempts` and `fn` live in the closure
    }
  };
}
```

A classic trap: `for (var i = 0; i < 3; i++) setTimeout(() => console.log(i))` prints `3 3 3` because `var` shares one binding; with `let` each iteration has its own `i` and it prints `0 1 2`.

---

## 4. Objects, Prototypes and Copying

**Prototype and inheritance.** Every object has an internal link to a **prototype** object. When a property is not found on the object, the engine follows the **prototype chain** up until it finds it or reaches `null`. That is how JavaScript does inheritance; there are no classical classes underneath.

```js
const base = { greet() { return 'hi ' + this.name; } };
const child = Object.create(base);        // child's prototype is base
child.name = 'x';
child.greet();                            // 'hi x'  (found on base)
Object.getPrototypeOf(child) === base;    // true
```

The `class` keyword is **syntax over prototypes**: `class B extends A` links `B.prototype` to `A.prototype`, and `super` calls the parent. Methods live on the prototype and are shared by all instances.

```js
class BasePage { constructor(page) { this.page = page; } goto(url) { return this.page.goto(url); } }
class LoginPage extends BasePage { async login(u, p) { /* ... */ } }
```

**Copying objects**

| | Shallow copy | Deep copy |
|---|---|---|
| Copies | The top level only; nested objects are **shared** | Every level, so nothing is shared |
| Ways | `{ ...obj }`, `Object.assign({}, obj)`, `arr.slice()`, `[...arr]` | `structuredClone(obj)`, or a library (lodash `cloneDeep`) |

```js
const a = { n: 1, inner: { x: 1 } };
const s = { ...a };       s.inner.x = 99;    // a.inner.x is now 99 too
const d = structuredClone(a); d.inner.x = 5; // a is unaffected
```

`JSON.parse(JSON.stringify(obj))` is a common quick deep copy, but it **drops** `undefined`, functions and symbols, turns `Date` into a string, and fails on circular references. `structuredClone` handles dates, maps, sets and cycles, but cannot clone functions.

**Other essentials:** destructuring (`const { a, b } = obj`), spread (`...`), template literals, `Map`/`Set`, array methods (`map`, `filter`, `reduce`, `find`, `some`, `every`), modules (`import`/`export`), and `JSON.stringify`/`parse`.

---

## 5. Asynchronous JavaScript

JavaScript runs your code on **one thread**. Work that takes time (network, timers, file I/O, browser actions) is started and **finishes later**, so the code that depends on it must be organised to run when it is ready. This is **asynchronous** code: it does not block the thread while waiting.

**Callbacks.** Pass a function to be called when the work finishes. Simple, but nested dependent steps produce **callback hell** (a deep "pyramid" with scattered error handling).

```js
getUser(id, (err, user) => {
  if (err) return handle(err);
  getOrders(user, (err, orders) => {
    if (err) return handle(err);
    getItems(orders[0], (err, items) => { /* ... */ });   // ever deeper
  });
});
```

**Promises** represent a future value and fix this: they are **chainable**, errors **propagate** to one `.catch`, and they compose.

| State | Meaning |
|---|---|
| **pending** | Not finished yet |
| **fulfilled** | Finished with a value |
| **rejected** | Finished with an error |

A promise that is fulfilled or rejected is **settled**, and it never changes state again.

```js
getUser(id)
  .then(user => getOrders(user))
  .then(orders => getItems(orders[0]))
  .catch(err => handle(err))          // one place for any failure above
  .finally(() => cleanup());
```

**`async`/`await`** is syntax over promises. An `async` function **always returns a promise**; `await` pauses *that function* (not the thread) until the promise settles, so the code reads top to bottom.

```js
async function firstItem(id) {
  try {
    const user = await getUser(id);
    const orders = await getOrders(user);
    return (await getItems(orders[0]))[0];
  } catch (err) {
    handle(err);                       // errors surface as exceptions
  }
}
```

**Avoiding callback hell:** use promises or `async`/`await`, keep functions small and named, and use `Promise.all` for independent work.

**Running things together**

```js
const [user, products] = await Promise.all([getUser(), getProducts()]);   // parallel; rejects on the FIRST failure
const results = await Promise.allSettled(jobs);       // waits for all; reports each outcome, never throws
const fastest = await Promise.race([fetchA(), fetchB()]);   // first to settle
```

`await` in a loop runs the iterations **one after another**; use `Promise.all(items.map(...))` when they are independent.

**Error handling in async code**
- `try`/`catch` around `await`, or `.catch()` on the promise.
- A rejected promise nobody handles becomes an **unhandled rejection** (it can crash Node or fail a run), so every promise must be awaited or handled.
- **Forgetting `await` is the commonest bug in Playwright tests:** the action is started but not waited for, so the test continues too early or ends before the failure appears. Enable the lint rule `@typescript-eslint/no-floating-promises`.

**The event loop.** The engine runs the current synchronous code to completion (the **call stack**), then takes the next waiting task. Two queues feed it:

| Queue | Contains | When it runs |
|---|---|---|
| **Microtask queue** | Promise callbacks (`.then`, `.catch`, code after `await`), `queueMicrotask` | **After the current task, before anything else**; drained completely |
| **Macrotask (task) queue** | `setTimeout`, `setInterval`, I/O, UI events | One per loop turn, after the microtasks |

```js
console.log(1);
setTimeout(() => console.log(2), 0);          // macrotask
Promise.resolve().then(() => console.log(3)); // microtask
console.log(4);
// Output: 1 4 3 2
```

Order: all synchronous code first, then every queued microtask, then the next macrotask. A `setTimeout` delay is a **minimum**, not a guarantee.

**Race conditions in async code.** The code is single-threaded, but a function can be **interleaved at every `await`**, so two async operations can read and write shared state in the wrong order.

```js
let balance = 100;
async function withdraw(n) {
  const current = balance;                  // read
  await audit(n);                           // another call can run here
  balance = current - n;                    // write: may overwrite the other call's change
}
await Promise.all([withdraw(10), withdraw(20)]);   // balance ends 80 or 90, not 70
```

Avoid them by: not sharing mutable state between concurrent tasks, doing read-modify-write **without an `await` in between**, running the dependent steps **sequentially**, serialising access through a queue or lock, making operations idempotent, and in tests **waiting for a condition** (an assertion that retries) instead of a fixed delay.

### 5.1 Concurrency Control Patterns

`Promise.all` on 500 items fires 500 requests at once, which trips rate limits and exhausts connections. Senior test code **bounds** concurrency.

```ts
// Limit concurrency without a library: N workers pulling from a shared index
async function mapLimit<T, R>(items: T[], limit: number, fn: (x: T) => Promise<R>): Promise<R[]> {
  const out: R[] = new Array(items.length);
  let next = 0;
  const worker = async () => {
    while (next < items.length) {          // safe: no await between the check and the increment
      const i = next++;
      out[i] = await fn(items[i]);
    }
  };
  await Promise.all(Array.from({ length: Math.min(limit, items.length) }, worker));
  return out;
}
// In practice: `p-limit` or `p-queue` do this with queueing, priorities and pause/resume.
```

**Retry with exponential backoff and jitter.** Retry only **transient** failures (network error, 429, 502/503/504), never assertion failures or 4xx, otherwise retries hide real bugs.

```ts
async function retry<T>(fn: () => Promise<T>, { tries = 4, base = 200, retryable = isTransient } = {}): Promise<T> {
  for (let attempt = 1; ; attempt++) {
    try { return await fn(); }
    catch (e) {
      if (attempt >= tries || !retryable(e)) throw e;
      const delay = base * 2 ** (attempt - 1) * (0.5 + Math.random() / 2);   // jitter avoids synchronised retries
      await new Promise(r => setTimeout(r, delay));
    }
  }
}
```

**Timeout and cancellation.** A `Promise.race` timeout stops *waiting* but does **not** stop the work. Pass an `AbortSignal` so the underlying request is actually cancelled.

```ts
const res = await fetch(url, { signal: AbortSignal.timeout(5_000) });   // rejects with TimeoutError, aborts the request
// manual: const ac = new AbortController(); setTimeout(() => ac.abort(), 5000); fetch(url, { signal: ac.signal });
```

**Polling for a condition** (eventually-consistent systems, queues, async jobs): poll a function with an interval and an overall deadline, and report the **last observed value** on timeout.

```ts
await expect.poll(async () => (await api.getOrder(id)).status, { timeout: 30_000, intervals: [500, 1000, 2000] }).toBe('PAID');
await expect(async () => { /* several assertions */ }).toPass({ timeout: 15_000 });   // retries the whole block
```

**Other points a senior engineer should know**
- **`Promise.any`** resolves with the first **fulfilled** promise (rejects with `AggregateError` only if all reject). `race` settles on the first settle, success or failure.
- **`for await...of`** consumes async iterables (paged APIs, streams): `for await (const page of fetchPages()) { ... }`. An `async function*` yields values over time and gives natural back-pressure.
- **`Array.prototype.forEach` does not await** its callback. `items.forEach(async x => await f(x))` fires everything and returns immediately. Use `for...of` (sequential) or `Promise.all(map)` (parallel).
- **Fail-fast vs collect-all:** `Promise.all` rejects on the first failure but the *other promises keep running* (and their later rejections are swallowed). Use `allSettled` when cleanup must wait for everything.
- **Always clean up in `finally`**, and give teardown its own timeout so one hung cleanup does not hide the original failure.
- **Node event loop phases:** timers, pending callbacks, poll (I/O), `setImmediate` (check), close callbacks. `process.nextTick` callbacks run **before** promise microtasks in CommonJS; at the top level of an ES module, promise microtasks already queued run first. Either way, recursive `nextTick`/microtasks can **starve** I/O.
- **CPU-bound work blocks everything** (JSON-parsing a 200 MB HAR, hashing, image diffing). Move it to `worker_threads` or a child process, or the "async" test runner stalls and timeouts fire spuriously.

---

## 6. JavaScript in Test Automation

### 6.1 Running JavaScript from Selenium

Selenium drives the browser from outside, so to run code **inside the page** it uses the `JavascriptExecutor`:

```java
JavascriptExecutor js = (JavascriptExecutor) driver;
String title = (String) js.executeScript("return document.title;");
js.executeScript("arguments[0].scrollIntoView({block:'center'});", element);   // arguments[] carries Java values
```

`executeScript` runs synchronously and can **return** values (strings, numbers, booleans, elements, lists, maps). `executeAsyncScript` takes a callback as the last argument for work that finishes later.

**When to use it (as a fallback, not the first choice):**
- Reading values or state that WebDriver does not expose (computed styles, `localStorage`, `window` properties).
- **Scrolling:** `scrollIntoView`, `window.scrollTo(0, document.body.scrollHeight)`.
- **Clicking** an element the normal click cannot reach (covered by a sticky header, off-screen in a scroll container): `arguments[0].click()`.
- Setting a value on a field with a custom or masked input, triggering events, or removing an overlay in a test environment.
- Waiting on page state: `return document.readyState === 'complete'`.

**Be careful:** a JavaScript click **skips the checks a real user hits** (visible, enabled, not covered), so it can hide a genuine defect such as a button that is actually blocked. Prefer a proper wait or a scroll, and use JavaScript when the element is *legitimately* unreachable by normal interaction.

### 6.2 Common Recipes

```java
// Wait for the page to finish loading
new WebDriverWait(driver, Duration.ofSeconds(15)).until(d ->
    ((JavascriptExecutor) d).executeScript("return document.readyState").equals("complete"));

// Click a hidden or covered element (last resort)
js.executeScript("arguments[0].click();", element);

// Scroll to the bottom
js.executeScript("window.scrollTo(0, document.body.scrollHeight);");

// Handle a dynamic element: find it at call time, never cache it
WebElement el = (WebElement) js.executeScript("return document.querySelector('[data-testid=\"promo\"]');");
```

**Dynamic elements** are best handled by locating them **when needed** with a stable selector and an explicit wait, not by caching references (see [Selenium 1.4 and 1.7](SDET_Automation_Reference.md#1-selenium-webdriver-java)). A `MutationObserver` can watch the DOM for changes, but a framework wait is almost always simpler.

**Shadow DOM:** in Selenium 4 use `element.getShadowRoot()` and search inside it with CSS selectors. Playwright's locators pierce **open** shadow roots by default. A **closed** shadow root is hidden from page JavaScript (`element.shadowRoot` is `null`) and from Playwright's locators, but ChromeDriver's `getShadowRoot()` does return it. Check other drivers before relying on that.

### 6.3 Playwright and Cypress Equivalents

```ts
const title = await page.evaluate(() => document.title);                // run JS in the page
await locator.evaluate(el => el.scrollIntoView());                      // run JS on one element
await page.waitForLoadState('domcontentloaded');                        // page-load wait
await locator.scrollIntoViewIfNeeded();                                 // usually done for you
```

**Cypress vs Selenium JavaScript execution:** Selenium sends commands from **outside** the browser (separate process, WebDriver protocol), so page JavaScript is reached through `executeScript`. Cypress runs the test code **inside the browser, next to the app**, with direct access to the page's `window` and DOM, at the cost of being JavaScript-only and having a single-tab model. Playwright runs outside the browser like Selenium, over a faster, richer connection, and uses `evaluate` to run code in the page. See the comparison table in [Automation Reference 2.2](SDET_Automation_Reference.md#22-selenium-vs-playwright-vs-cypress).

### 6.4 How Playwright Works (Internals Worth Knowing)

- **Architecture:** your test process (Node) talks to the browser over a persistent connection (CDP for Chromium, patched protocols for Firefox and WebKit). Commands are **ordered and asynchronous**, which is why every call returns a promise.
- **Auto-waiting and actionability:** before `click` it waits until the element is **attached, visible, stable (not animating), enabled, and receives events** (not covered). This is the behaviour a JS-executor `click()` bypasses (see 6.1).
- **Locators are lazy and re-resolved on every action.** `page.locator(...)` finds nothing; the lookup happens at action time, so there is **no `StaleElementReferenceException`**. `ElementHandle` is a fixed reference and *can* go stale, so prefer locators.
- **Strict mode:** a locator matching more than one element **throws** on an action. That is a feature: it exposes ambiguous selectors instead of silently clicking the first one.
- **Web-first assertions** (`await expect(locator).toBeVisible()`) **retry** until a timeout. A plain `expect(await locator.isVisible()).toBe(true)` evaluates **once**, which is a classic source of flakiness. `expect.soft` records a failure and continues.
- **Isolation:** each test gets a fresh **BrowserContext** (cookies, storage, cache) in the same browser process. That is cheap (milliseconds), so tests do not share state and can run in parallel.
- **`page.evaluate` serialises** arguments and return values (JSON-like). The function cannot see closure variables, and class instances lose their methods; pass plain data as an argument. To work on an element, use `locator.evaluate(el => ...)`.
- **Network:** `page.route` intercepts and mocks, `waitForResponse` waits for a **specific** call. Prefer waiting on the response or on a UI state over `waitForLoadState('networkidle')`, which is discouraged because modern pages never go idle.
- **Debugging:** `trace: 'on-first-retry'` records DOM snapshots, network and console; open it with `npx playwright show-trace`. Retries are for **diagnosis and signal**, not for hiding flakiness: track the retry rate.

Deeper coverage: [Playwright Complete Guide](Playwright_Complete_Guide.md), [Automation Reference 2.4](SDET_Automation_Reference.md#24-locators-and-auto-waiting), [2.8](SDET_Automation_Reference.md#28-api-testing-and-network-control), [2.16](SDET_Automation_Reference.md#216-scaling-execution-and-fixing-flaky-tests).

---

## 7. TypeScript Essentials for Playwright

TypeScript is JavaScript plus **static types** that are checked before the code runs and then removed. Playwright tests are usually written in it.

```ts
interface User { id: number; email: string; role?: 'admin' | 'user' }   // optional + union of literals

async function fetchUser(id: number): Promise<User> {                  // an async function returns Promise<T>
  const res = await fetch(`https://api.example.com/users/${id}`);      // Node needs an absolute URL
  return (await res.json()) as User;                                   // `as` asserts a type (use sparingly)
}

function first<T>(items: T[]): T | undefined { return items[0]; }      // generics

const role = user.role ?? 'user';                                      // narrowing with ??
```

- **`interface` vs `type`:** both describe shapes; `interface` can be extended and merged, `type` also covers unions and intersections. Either works for most test code.
- **`strict: true`** in `tsconfig.json` turns on null checks and prevents a whole class of `undefined` errors. Keep it on, and run `tsc --noEmit` in CI as a type check.
- **`unknown` over `any`:** `any` switches checking off; `unknown` forces you to check the type before use.
- **Typing page objects:** class fields typed as `Locator` and `Page`, constructor parameter properties (`constructor(readonly page: Page) {}`), and methods returning `Promise<NextPage>`.
- **Modules:** `import { test, expect } from '@playwright/test'` and `export`. Use a `fixtures.ts` file to share typed fixtures.

### 7.1 Advanced TypeScript

Utility types, discriminated unions, `as const satisfies`, type guards, typed fixtures, runtime validation (Zod, OpenAPI), `tsconfig` strictness and lint rules now live in [TypeScript_Reference.md, section 1](TypeScript_Reference.md#1-the-type-system-you-use-in-test-code) and [section 2](TypeScript_Reference.md#2-project-setup-tsconfig-eslint-scripts).

---

## 8. Node.js for SDETs

- **ESM vs CommonJS:** `import/export` (ESM, `"type": "module"`) vs `require/module.exports`. They differ in loading (ESM is async, has no `__dirname`; use `import.meta.url` or `import.meta.dirname`), and **mixing them is a frequent source of "cannot use import outside a module" errors**. Pick one per repo.
- **`package.json` hygiene:** commit the **lockfile**, pin test-tooling versions (a browser or Playwright minor bump can change behaviour), use `npm ci` in CI (reproducible, fails if the lockfile is out of sync), and keep `scripts` as the single entry point (`test`, `test:smoke`, `lint`, `typecheck`).
- **Configuration and secrets:** layer config as **defaults, then environment file, then environment variables, then CLI flags**. Validate it at start-up (fail fast with a clear message). Never commit secrets: inject them from the CI secret store, and **mask them in logs, traces, HAR files and screenshots** (a trace can contain tokens in headers).
- **Files and streams:** use `fs/promises`. For large artifacts (logs, HAR, CSV fixtures) **stream** (`createReadStream`, `readline`, `stream/promises.pipeline`) instead of `readFile`, which loads everything into memory.
- **`child_process` and exit codes:** the process **exit code** is what CI reads. Node exits with 1 on an unhandled rejection by default, but a **swallowed** error (an empty `catch`, or an `unhandledRejection` handler that only logs) leaves exit code 0 and turns a broken run green. Set `process.exitCode = 1` when you catch and continue.
- **Memory leaks in long runs:** unbounded arrays or caches, listeners added and never removed (`emitter.on` in a loop), and unclosed browsers, pages or DB pools. Symptoms are workers killed with OOM late in a run. Diagnose with `--inspect`, heap snapshots, and `process.memoryUsage()`.
- **Time and randomness:** inject a **clock** and a **seeded random** so tests are reproducible. Log the seed on failure. Avoid `new Date()` and `Math.random()` directly in test logic. Use `page.clock` (Playwright) or fake timers.
- **Dependency risk:** audit with `npm audit`, prefer few, well-maintained dependencies, and review lockfile diffs. Test frameworks are part of your supply chain.

---

## 9. Designing a JS/TS Test Framework (Architect View)

The framework design guidance (layers, fixtures, data, auth, speed, reliability, reporting, governance, shared packages, contracts, trade-offs) is maintained in one place: [TypeScript_Reference.md, section 12](TypeScript_Reference.md#12-designing-a-typescript-test-framework-architect-view). The Python equivalent is [Python_Reference.md, section 11](Python_Reference.md#11-designing-a-python-test-framework-architect-view); shared architecture is in [SDET_Framework_Design.md](SDET_Framework_Design.md).

---

## 10. Question Index

| Interview section | Covered in |
|---|---|
| Easy 1.11: `var`/`let`/`const`, hoisting, `==` vs `===`, primitive vs non-primitive, scope, `NaN`, truthy and falsy, `null` vs `undefined`, strict mode | 1, 2 |
| Hard 2.9: closure, arrow functions and `this`, `this` in contexts, call/apply/bind, prototype and inheritance, shallow vs deep copy | 3, 4 |
| Hard 2.9: asynchronous JavaScript, callbacks vs promises, promise states, async/await, event loop, microtask queue, error handling, callback hell, race conditions | 5 |
| Hard 2.9, automation-specific: `executeScript`, when to use the JS executor, dynamic elements, scrolling, hidden elements, page-load waits, shadow DOM, Cypress vs Selenium | 6 |
| TypeScript for Playwright (supporting) | 7 |
| Lead/architect level: concurrency limiting, retry with backoff and jitter, timeouts and `AbortController`, polling, `forEach` + `async`, Node event loop phases, CPU-bound blocking | 5.1 |
| Lead/architect level: Playwright internals (actionability, lazy locators, strict mode, contexts, web-first assertions) | 6.4 |
| Lead/architect level: utility types, discriminated unions, runtime validation, typed fixtures, lint rules | [TypeScript Reference 1-2](TypeScript_Reference.md#1-the-type-system-you-use-in-test-code) |
| Lead/architect level: ESM vs CommonJS, lockfiles, config and secrets, streams, exit codes, memory leaks, deterministic time | 8 |
| Lead/architect level: framework layering, data, auth, sharding, flake policy, governance, shared packages, contract tests | 9, [TypeScript Reference 12](TypeScript_Reference.md#12-designing-a-typescript-test-framework-architect-view) |

### Staff-Level Scenario Questions (practise answering aloud)

1. **"Design a test framework that 50 teams will adopt."** Cover layers, shared versioned package, templates, lint gates, CODEOWNERS, upgrade and deprecation policy, support model (Section 9).
2. **"Cut a 90-minute suite to 15 minutes."** Measure first (slowest tests, setup cost); push checks down to API level; API-based data and auth; remove fixed waits; shard and parallelise; run only impacted tests on PRs; cache dependencies (5.1, 9).
3. **"A test fails only in CI."** Compare environment, resources, timing and parallelism; open the trace; check shared data and ordering; reproduce with the CI container, CPU limits and `--repeat-each`; look for missing `await` and race conditions (5, 6.4).
4. **"Flake rate is 8%. What do you do?"** Classify causes, quarantine with owners and deadlines, fix the top offenders, add lint rules to stop recurrence, track the rate as a metric; do not just raise retries (9).
5. **"Migrate Selenium/Java to Playwright/TypeScript across 3 teams."** Pilot on one critical flow; strangler approach, running both; shared fixtures and data layer first; training; decide per suite on rewrite vs retire; measure before and after ([Automation Reference 2.17](SDET_Automation_Reference.md#217-choosing-playwright-and-migrating-to-it)).
6. **"How do you test an eventually-consistent, event-driven system?"** Poll with deadlines and last-value reporting, assert on outcomes not timing, idempotent operations, correlation ids, contract tests at the boundaries (5.1, 9).
7. **"What is a good test, and what do you reject in review?"** One behaviour, deterministic, independent, readable failure message, no logic or sleeps, correct level of the pyramid.
8. **"How do you prove the test suite is trustworthy?"** Mutation testing or seeded defects, flake and escape-rate metrics, failure triage turnaround, coverage of risk rather than of lines.
