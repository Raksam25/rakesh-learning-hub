# JavaScript Reference for SDETs

*Last updated: 2026-12-03.*

> The JavaScript (and a little TypeScript) an SDET needs: language fundamentals, asynchronous code, and how JavaScript is
> used in test automation. Answers the JavaScript questions in [SDET_Interview_Questions.md](SDET_Interview_Questions.md)
> (Easy 1.11 and Hard 2.9). It is also the language background for the Playwright section of
> [SDET_Automation_Reference.md](SDET_Automation_Reference.md#2-playwright-typescript).

## Table of Contents
1. [Variables, Scope and Hoisting](#1-variables-scope-and-hoisting)
2. [Types, Equality and Truthiness](#2-types-equality-and-truthiness)
3. [Functions, `this` and Closures](#3-functions-this-and-closures)
4. [Objects, Prototypes and Copying](#4-objects-prototypes-and-copying)
5. [Asynchronous JavaScript](#5-asynchronous-javascript)
6. [JavaScript in Test Automation](#6-javascript-in-test-automation)
7. [TypeScript Essentials for Playwright](#7-typescript-essentials-for-playwright)
8. [Question Index](#8-question-index)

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

**Shadow DOM:** in Selenium 4 use `element.getShadowRoot()` and search inside it with CSS selectors. Playwright's locators pierce **open** shadow roots by default. A **closed** shadow root cannot be reached by WebDriver, and a JavaScript route works only if the page exposes a reference to it.

### 6.3 Playwright and Cypress Equivalents

```ts
const title = await page.evaluate(() => document.title);                // run JS in the page
await page.evaluate(el => el.scrollIntoView(), await locator.elementHandle());
await page.waitForLoadState('domcontentloaded');                        // page-load wait
await locator.scrollIntoViewIfNeeded();                                 // usually done for you
```

**Cypress vs Selenium JavaScript execution:** Selenium sends commands from **outside** the browser (separate process, WebDriver protocol), so page JavaScript is reached through `executeScript`. Cypress runs the test code **inside the browser, next to the app**, with direct access to the page's `window` and DOM, at the cost of being JavaScript-only and having a single-tab model. Playwright runs outside the browser like Selenium, over a faster, richer connection, and uses `evaluate` to run code in the page. See the comparison table in [Automation Reference 2.2](SDET_Automation_Reference.md#22-selenium-vs-playwright-vs-cypress).

---

## 7. TypeScript Essentials for Playwright

TypeScript is JavaScript plus **static types** that are checked before the code runs and then removed. Playwright tests are usually written in it.

```ts
interface User { id: number; email: string; role?: 'admin' | 'user' }   // optional + union of literals

async function fetchUser(id: number): Promise<User> {                  // an async function returns Promise<T>
  const res = await fetch(`/api/users/${id}`);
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

---

## 8. Question Index

| Interview section | Covered in |
|---|---|
| Easy 1.11: `var`/`let`/`const`, hoisting, `==` vs `===`, primitive vs non-primitive, scope, `NaN`, truthy and falsy, `null` vs `undefined`, strict mode | 1, 2 |
| Hard 2.9: closure, arrow functions and `this`, `this` in contexts, call/apply/bind, prototype and inheritance, shallow vs deep copy | 3, 4 |
| Hard 2.9: asynchronous JavaScript, callbacks vs promises, promise states, async/await, event loop, microtask queue, error handling, callback hell, race conditions | 5 |
| Hard 2.9, automation-specific: `executeScript`, when to use the JS executor, dynamic elements, scrolling, hidden elements, page-load waits, shadow DOM, Cypress vs Selenium | 6 |
| TypeScript for Playwright (supporting) | 7 |
