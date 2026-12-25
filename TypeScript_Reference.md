# TypeScript Reference for SDETs

*Last updated: 2026-12-25.*

> The TypeScript an SDET needs for Playwright and API automation: the type system used for test code, project and config setup, fixtures and page objects, validating API contracts at runtime, reliable waiting, network control, visual and accessibility checks, CI sharding and report merging, and how to design a TypeScript test framework. It builds on [JavaScript_Reference.md](JavaScript_Reference.md) (language, async, event loop, Node) and [Automation Reference 2](SDET_Automation_Reference.md#2-playwright-typescript) (Playwright in depth). The Python counterpart is [Python_Reference.md](Python_Reference.md); side-by-side examples are in [SDET_Python_Reference.md](SDET_Python_Reference.md).

## Table of Contents
1. [The Type System You Use in Test Code](#1-the-type-system-you-use-in-test-code)
2. [Project Setup: tsconfig, ESLint, Scripts](#2-project-setup-tsconfig-eslint-scripts)
3. [Playwright Config: Projects, Environments, Reporters](#3-playwright-config-projects-environments-reporters)
4. [Fixtures: Typed, Scoped, Composable](#4-fixtures-typed-scoped-composable)
5. [Page Objects and Components](#5-page-objects-and-components)
6. [API Contracts: Zod, OpenAPI and Typed Clients](#6-api-contracts-zod-openapi-and-typed-clients)
7. [Reliable Waiting and Assertions](#7-reliable-waiting-and-assertions)
8. [Network Control and Test Data](#8-network-control-and-test-data)
9. [Visual, Accessibility and Time Control](#9-visual-accessibility-and-time-control)
10. [Property-Based and Unit Tests for Helpers](#10-property-based-and-unit-tests-for-helpers)
11. [CI: Sharding, Merging Reports, Caching](#11-ci-sharding-merging-reports-caching)
12. [Designing a TypeScript Test Framework (Architect View)](#12-designing-a-typescript-test-framework-architect-view)
13. [Question Index](#13-question-index)

---

## 1. The Type System You Use in Test Code

TypeScript adds static types that are **checked before the code runs and erased afterwards**. The basics (`interface`, generics, `unknown`, `strict`) are in [JavaScript Reference 7](JavaScript_Reference.md#7-typescript-essentials-for-playwright); this is the next layer.

```ts
// Union + narrowing: the compiler tracks which case you are in
type Result<T> = { ok: true; data: T } | { ok: false; status: number; error: string };
function unwrap<T>(r: Result<T>): T {
  if (!r.ok) throw new Error(`${r.status}: ${r.error}`);    // narrowed by the `ok` tag
  return r.data;
}

// Exhaustive switch: adding a new status later becomes a compile error here
type Status = 'NEW' | 'PAID' | 'SHIPPED';
function label(s: Status): string {
  switch (s) {
    case 'NEW': return 'New';
    case 'PAID': return 'Paid';
    case 'SHIPPED': return 'Shipped';
    default: { const _never: never = s; throw new Error(`unhandled ${_never}`); }
  }
}

// Utility types: derive instead of duplicating
type NewOrder = Omit<Order, 'id' | 'status' | 'total' | 'createdAt'>;   // the server sets these (Order: section 6)
type OrderPatch = Partial<Pick<Order, 'qty' | 'coupons'>>;
type ByStatus = Record<Status, Order[]>;
type Created = Awaited<ReturnType<typeof createOrder>>;

// `as const` + `satisfies`: keep literal types AND validate the shape
const ENVS = {
  dev:   { baseURL: 'https://dev.example.com',   apiURL: 'https://api.dev.example.com' },
  stage: { baseURL: 'https://stage.example.com', apiURL: 'https://api.stage.example.com' },
} as const satisfies Record<string, { baseURL: string; apiURL: string }>;
type EnvName = keyof typeof ENVS;                          // 'dev' | 'stage'

// Constrained generic helper
function pluck<T, K extends keyof T>(items: T[], key: K): T[K][] { return items.map(i => i[key]); }

// Type guard for unknown input
function isOrder(x: unknown): x is Order {
  return typeof x === 'object' && x !== null && 'id' in x && 'status' in x;
}
```

**Points to be ready for**
- **Structural typing:** compatibility depends on **shape**, not declared name. A fake object with the right methods satisfies an interface (no `implements` needed), which makes test doubles easy.
- **`unknown` vs `any` vs `never`:** `any` disables checks, `unknown` forces narrowing, `never` means "cannot happen" (exhaustiveness checks).
- **`as` is an assertion, not a conversion.** `(await res.json()) as Order` validates nothing. A wrong response still crashes later with a confusing error: **validate at the boundary** (section 6).
- **Non-null `!` and optional chaining:** `user!.id` silences the compiler and can hide a real `undefined`; prefer a check or `?.` / `??`.
- **`interface` vs `type`:** both describe objects; `interface` supports declaration merging and `extends`, `type` also does unions, intersections and mapped types.
- **`enum` vs union of literals:** prefer unions (`'admin' | 'user'`); no runtime code, better narrowing.
- **Mapped and template-literal types** (`{ [K in keyof T]: ... }`, `` `on${Capitalize<E>}` ``) are useful for framework authors; keep them out of everyday tests.
- **Declaration merging** (`declare module`) extends third-party types, for example adding a custom matcher to `expect`.
- **Types do not catch async mistakes.** A missing `await` still type-checks in many places; the lint rule `@typescript-eslint/no-floating-promises` does the catching.

---

## 2. Project Setup: tsconfig, ESLint, Scripts

```json
// tsconfig.json
{
  "compilerOptions": {
    "target": "ES2022", "module": "ESNext", "moduleResolution": "Bundler",
    "strict": true,
    "noUncheckedIndexedAccess": true,       // arr[0] and record[key] become T | undefined
    "noImplicitOverride": true, "noFallthroughCasesInSwitch": true,
    "esModuleInterop": true, "resolveJsonModule": true, "skipLibCheck": true,
    "noEmit": true,                         // the runner transpiles; tsc is only a type check
    "types": ["node"],                      // TypeScript 6+ no longer loads @types packages by itself
    "paths": { "@pages/*": ["./src/pages/*"], "@api/*": ["./src/api/*"], "@fixtures/*": ["./src/fixtures/*"] }
  },
  "include": ["src", "tests", "playwright.config.ts"]
}
```

```json
// package.json (excerpt)
{
  "type": "module",
  "scripts": {
    "typecheck": "tsc --noEmit",
    "lint": "eslint . --max-warnings 0",
    "test": "playwright test",
    "test:smoke": "playwright test --grep @smoke",
    "ci": "npm run typecheck && npm run lint && playwright test"
  }
}
```

- **Playwright transpiles TypeScript itself** and does **not** type-check; run `tsc --noEmit` in CI or type errors are only found at runtime.
- **`baseUrl` is gone:** deprecated in TypeScript 6 and an error in 7. Write `paths` relative to `tsconfig.json`, starting with `./`.
- `paths` aliases are resolved by Playwright (it reads `tsconfig`), but other tools (a script run with plain `node`) need their own resolution.
- **ESLint** with `typescript-eslint` and `eslint-plugin-playwright`: `no-floating-promises`, `no-misused-promises`, `no-explicit-any`, `playwright/no-wait-for-timeout`, `playwright/no-focused-test`, `playwright/expect-expect`, `playwright/no-conditional-in-test`.
- **Lockfile committed**, `npm ci` in CI, test-tool versions **pinned**, and the Playwright browser version tied to the package version.
- See [JavaScript Reference 8](JavaScript_Reference.md#8-nodejs-for-sdets) for ESM vs CommonJS, secrets and config layering.

---

## 3. Playwright Config: Projects, Environments, Reporters

```ts
// playwright.config.ts
import { defineConfig, devices } from '@playwright/test';
import { ENVS, type EnvName } from './src/config/envs';

const env = (process.env.TEST_ENV ?? 'stage') as EnvName;       // validate this in real code
const { baseURL } = ENVS[env];

export default defineConfig({
  testDir: './tests',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,                                  // fail the build if test.only is committed
  retries: process.env.CI ? 1 : 0,
  workers: process.env.CI ? 4 : undefined,
  timeout: 30_000,
  expect: { timeout: 7_000 },
  reporter: process.env.CI ? [['blob'], ['junit', { outputFile: 'results/junit.xml' }]] : [['list'], ['html', { open: 'never' }]],
  use: { baseURL, trace: 'on-first-retry', screenshot: 'only-on-failure', video: 'retain-on-failure' },

  projects: [                                                    // browser projects skip tests/api, or those tests run twice
    { name: 'setup', testMatch: /.*\.setup\.ts/ },                                   // logs in, saves state
    { name: 'chromium', testIgnore: /tests\/api\//, use: { ...devices['Desktop Chrome'], storageState: '.auth/user.json' }, dependencies: ['setup'] },
    { name: 'webkit',   testIgnore: /tests\/api\//, use: { ...devices['Desktop Safari'], storageState: '.auth/user.json' }, dependencies: ['setup'], grep: /@cross-browser/ },
    { name: 'api',      testDir: './tests/api', use: { baseURL: ENVS[env].apiURL } },       // no browser needed
  ],
});
```

- **`projects`** run the same suite across browsers, roles or environments. `dependencies: ['setup']` makes the setup project run first, and its output is reused (this replaces the old `globalSetup` for most cases; `globalSetup` remains for one-time work such as seeding).
- **Workers vs shards:** *workers* are parallel processes on one machine; *shards* (`--shard=2/4`) split the suite across machines. `fullyParallel: true` also parallelises tests inside one file.
- **`retries` produce a "flaky" status** in reports: treat it as a signal, not a pass.
- **Tags:** `test('pays', { tag: '@smoke' }, ...)` and `--grep @smoke`; `test.skip(cond, reason)`, `test.fixme`, `test.slow()` for conditional control.
- **Environments:** one config reading `TEST_ENV`, never copy-pasted configs. Secrets only from environment variables.

---

## 4. Fixtures: Typed, Scoped, Composable

Fixtures replace `beforeEach`/`afterEach` and base classes. A test names what it needs; Playwright sets it up, injects it, and tears it down, only for tests that use it.

```ts
// src/fixtures/index.ts
import { test as base, expect, type APIRequestContext, type Page } from '@playwright/test';
import { OrdersApi, type NewOrder, type Order } from '@api/orders-api';
import { CheckoutPage } from '@pages/checkout-page';

type TestFixtures = {
  orders: OrdersApi;
  checkout: CheckoutPage;
  makeOrder: (overrides?: Partial<NewOrder>) => Promise<Order>;
};
type WorkerFixtures = { adminApi: APIRequestContext; tenant: { id: string } };

export const test = base.extend<TestFixtures, WorkerFixtures>({
  // worker scope: created once per worker process, shared by that worker's tests
  adminApi: [async ({ playwright }, use) => {
    const ctx = await playwright.request.newContext({ extraHTTPHeaders: { Authorization: `Bearer ${process.env.ADMIN_TOKEN}` } });
    await use(ctx);
    await ctx.dispose();
  }, { scope: 'worker' }],

  tenant: [async ({ adminApi }, use, workerInfo) => {                        // unique tenant per worker = isolated parallel data
    const t = await (await adminApi.post('/tenants', { data: { name: `qa-${workerInfo.workerIndex}-${Date.now()}` } })).json();
    await use(t);
    await adminApi.delete(`/tenants/${t.id}`);
  }, { scope: 'worker' }],

  // test scope: fresh for every test
  orders: async ({ request }, use) => await use(new OrdersApi(request)),
  checkout: async ({ page }, use) => await use(new CheckoutPage(page)),

  makeOrder: async ({ orders, tenant }, use) => {                            // factory fixture with tracked cleanup
    const created: string[] = [];
    await use(async (overrides = {}) => {
      const o = await orders.create({ tenantId: tenant.id, sku: 'SKU-1', qty: 1, ...overrides });
      created.push(o.id);
      return o;
    });
    for (const id of created) await orders.delete(id);                       // runs even when the test fails
  },
});
export { expect };
```

- **Test scope vs worker scope:** test-scoped fixtures give isolation; worker-scoped fixtures amortise expensive setup (a tenant, a DB pool, a login) but must be **safe to share** across that worker's tests.
- **Fixtures are lazy** (only built when requested) and **composable** (they can depend on other fixtures). `{ auto: true }` makes one run for every test: use sparingly.
- **`test.use({ ... })`** overrides options per file or describe block (`storageState`, `viewport`, `locale`), which is how you test different roles without duplicating tests.
- **`mergeTests(a, b)`** combines fixture sets from several modules, so a platform package can ship fixtures that product teams compose.
- **Multiple roles in one test:** create extra contexts (`browser.newContext({ storageState: '.auth/admin.json' })`) rather than logging in through the UI.
- **Login once:**

```ts
// tests/auth.setup.ts
import { test as setup, expect } from '@playwright/test';
setup('authenticate', async ({ request }) => {
  const res = await request.post('/api/login', { data: { user: process.env.QA_USER, password: process.env.QA_PASSWORD } });
  expect(res.ok()).toBeTruthy();
  await request.storageState({ path: '.auth/user.json' });                  // an API login saves cookies only, not localStorage
});
```

Add `.auth/` to `.gitignore`; the file holds live credentials. Test the login screen itself in **one** dedicated test.

---

## 5. Page Objects and Components

```ts
// src/pages/checkout-page.ts
import { expect, type Locator, type Page } from '@playwright/test';

export class CheckoutPage {
  private readonly total: Locator;
  private readonly payButton: Locator;

  constructor(private readonly page: Page) {                                 // parameter property
    this.total = page.getByTestId('order-total');
    this.payButton = page.getByRole('button', { name: 'Pay now' });
  }

  async open(): Promise<this> { await this.page.goto('/checkout'); return this; }

  async applyCoupon(code: string): Promise<void> {
    await this.page.getByLabel('Coupon').fill(code);
    await this.page.getByRole('button', { name: 'Apply' }).click();
  }

  async pay(): Promise<ConfirmationPage> {
    await this.payButton.click();
    const confirmation = new ConfirmationPage(this.page);
    await confirmation.waitUntilLoaded();                                     // the object knows when it is ready
    return confirmation;
  }

  async expectTotal(text: string): Promise<void> {                           // assertion helper, web-first and retrying
    await expect(this.total).toHaveText(text);
  }
}
```

- **Locators are lazy and re-resolved on each action**, so a page object can hold `Locator` fields safely (no stale elements). Prefer user-facing locators (`getByRole`, `getByLabel`, `getByText`), then `getByTestId`; avoid long CSS/XPath chains.
- **Methods express user intent** (`applyCoupon`), not clicks. **Navigation methods return the next page object**, which documents the flow and gives type-checked chaining.
- **Keep assertions mostly in tests**; allow narrow `expect...` helpers in the page object when they remove duplication. Never hide `waitForTimeout` in a page object.
- **Components** (a header, a date picker, a data grid) become their own classes built from a root `Locator`, reused across pages: `new DataGrid(page.getByRole('grid'))`.
- **Don't wrap Playwright**: thin objects over the real API are easier to maintain than a home-grown "click(element)" layer that re-implements waiting.
- **Alternatives to full POM:** for small suites, fixtures plus helper functions are enough; use POM where many tests share screens.

---

## 6. API Contracts: Zod, OpenAPI and Typed Clients

Types disappear at runtime, so a changed API response is not caught by TypeScript. **Validate at the boundary**, and derive the static type from the schema so there is one source of truth.

```ts
import { expect, type APIRequestContext } from '@playwright/test';
import { z } from 'zod';

export const OrderSchema = z.object({
  id: z.uuid(),                                    // Zod 4; z.string().uuid() is deprecated
  tenantId: z.string(),
  status: z.enum(['NEW', 'PAID', 'SHIPPED']),
  sku: z.string(),
  qty: z.number().int().positive(),
  coupons: z.array(z.string()).optional(),
  total: z.number().int().nonnegative(),           // money in minor units
  createdAt: z.iso.datetime(),
});
export type Order = z.infer<typeof OrderSchema>;
export type NewOrder = Omit<Order, 'id' | 'status' | 'total' | 'createdAt'>;

export class OrdersApi {
  constructor(private readonly request: APIRequestContext) {}

  async get(id: string): Promise<Order> {
    const res = await this.request.get(`/orders/${id}`);
    expect(res.status(), await res.text()).toBe(200);
    return OrderSchema.parse(await res.json());    // throws with the exact failing field if the contract drifted
  }

  async create(order: NewOrder): Promise<Order> {
    const res = await this.request.post('/orders', { data: order });
    expect(res.status(), await res.text()).toBe(201);
    return OrderSchema.parse(await res.json());
  }

  async delete(id: string): Promise<void> {
    await expect(await this.request.delete(`/orders/${id}`)).toBeOK();
  }
}
```

- A contract break now fails as *"Invalid input: expected number, received string"* at path `total` instead of an unrelated `undefined` later.
- **OpenAPI as the source:** generate types or clients (`openapi-typescript`, `orval`) from the service spec in CI, so tests break at compile time when the contract changes, and the same spec feeds Python (pydantic) and contract tests (Pact).
- **Typed API client layer:** one class per resource, methods returning parsed types, a single place for base URL, auth header, timeouts, and correlation id (`x-test-run-id`) so a failing test can be traced in backend logs.
- **Authorization and negative tests** belong at the API level: 401, 403, validation errors, idempotency (same `Idempotency-Key` twice charges once), rate limits.
- **Cookies:** `page.request` and `context.request` share cookies with the browser context; the `request` fixture has its **own** cookie jar. Use the first pair to act as the signed-in user, and the fixture for independent set-up and checks. Use `fetch`/`axios` only when Playwright's request context is not available.
- **Mask secrets** in logs, traces and HAR files (a trace can contain bearer tokens).

---

## 7. Reliable Waiting and Assertions

```ts
// Web-first assertions retry until the expect timeout
await expect(page.getByRole('status')).toHaveText('Payment received');
await expect(page.getByRole('row')).toHaveCount(5);

// WRONG: evaluates once, then fails (or passes) at the wrong moment
expect(await page.getByRole('status').isVisible()).toBe(true);

// Poll an API (eventually consistent systems)
await expect.poll(async () => (await orders.get(id)).status, { timeout: 30_000, intervals: [500, 1_000, 2_000] }).toBe('SHIPPED');

// Retry a whole block of assertions
await expect(async () => {
  const body = await (await request.get('/report')).json();
  expect(body.rows).toBeGreaterThan(0);
  expect(body.generatedAt).toBeTruthy();
}).toPass({ timeout: 20_000 });

// Wait for the response caused by an action (start waiting BEFORE the click)
const [response] = await Promise.all([
  page.waitForResponse(r => r.url().includes('/api/orders') && r.request().method() === 'POST'),
  page.getByRole('button', { name: 'Place order' }).click(),
]);
expect(response.status()).toBe(201);

// Group steps for readable reports; soft assertions report several failures at once
await test.step('apply coupon', async () => { await checkout.applyCoupon('SAVE10'); });
await expect.soft(page.getByTestId('discount')).toHaveText('-10.00');
```

- **No `waitForTimeout`** in committed tests (lint it). Fixed sleeps are slow when the system is fast and flaky when it is slow.
- **Avoid `networkidle`**: modern pages (analytics, websockets, polling) rarely go idle. Wait for a specific response or a visible UI state.
- **Custom matchers** (`expect.extend`) turn domain rules into readable assertions (`await expect(order).toBeInState('PAID')`), typed through declaration merging.
- **Timeouts are layered:** test timeout, `expect` timeout, action timeout, navigation timeout. Raise one on purpose, not all of them to hide a slow environment.
- **Retries, trace and flake triage:** `trace: 'on-first-retry'`, open with `npx playwright show-trace`; look at the action log, network and console to separate a test race from a product bug. Track flake rate per test.
- **Missing `await`** is the most common TypeScript test bug; the test continues before the action completes and may end before the failure appears. Enforce with `no-floating-promises`.

---

## 8. Network Control and Test Data

```ts
// Mock a failing dependency to test the error path deterministically
await page.route('**/api/prices', route => route.fulfill({ status: 503, json: { error: 'unavailable' } }));
await page.goto('/checkout');
await expect(page.getByRole('alert')).toContainText('prices are unavailable');

// Modify a real response instead of replacing it
await page.route('**/api/user', async route => {
  const res = await route.fetch();
  const body = await res.json();
  await route.fulfill({ response: res, json: { ...body, role: 'admin' } });
});

// Slow or aborted calls (timeouts, offline behaviour)
await page.route('**/api/search', route => route.abort('timedout'));

// Replay a recorded HAR for third parties you do not control
await page.routeFromHAR('fixtures/partner.har', { url: '**/partner/**', update: false });
```

- **Mock only what you do not own** (payment provider, maps, email) or what is impossible to trigger (503, timeouts). Keep your **own backend real** in end-to-end tests, and verify stubs against the real service with contract tests so they do not drift.
- **MSW** (Mock Service Worker) shares handlers between unit/component tests and local dev; Playwright's `route` is usually simpler for browser tests.
- **Test data:** builders and factories with unique values per test (`@faker-js/faker` with a logged seed), created through the **API**, cleaned up by owner tag or a disposable tenant (section 4). Never rely on data left behind by another test or a shared hard-coded account in parallel runs.
- **Idempotency and concurrency** are worth explicit tests: same key twice, two parallel requests for the last item in stock.

---

## 9. Visual, Accessibility and Time Control

```ts
// Visual regression: baseline images are committed, compared with a tolerance
await expect(page).toHaveScreenshot('checkout.png', { maxDiffPixelRatio: 0.01, mask: [page.getByTestId('timestamp')] });

// Accessibility: automated checks catch a real subset of WCAG issues
import AxeBuilder from '@axe-core/playwright';
const results = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa']).analyze();
expect(results.violations).toEqual([]);

// Control time: expiry, session timeout, month-end, DST
await page.clock.install({ time: new Date('2026-01-31T23:59:50Z') });
await page.goto('/subscription');
await page.clock.fastForward('00:20');                                   // advance 20 seconds without waiting
await expect(page.getByText('Renewed')).toBeVisible();
```

- **Visual tests are only stable** when rendering is deterministic: same OS and browser build (run them in the **same container image** locally and in CI), disabled animations, masked dynamic regions, fixed fonts and data. Update baselines in a reviewed change, never automatically.
- **Accessibility automation** finds roughly a third to half of issues; keep manual keyboard and screen-reader checks. Fail only on agreed rules, and baseline known violations so new ones fail the build ([NonFunctional Testing](SDET_NonFunctional_Testing.md)).
- **Inject a clock** for anything time-dependent. Real `Date.now()` in assertions is a future flaky test.

---

## 10. Property-Based and Unit Tests for Helpers

Framework helpers (money maths, retry logic, data builders) are code and deserve **unit tests**, which run in milliseconds, in the same Playwright runner or in Vitest.

```ts
import fc from 'fast-check';
import { test, expect } from '@playwright/test';
import { allocate } from '../src/money';

test('allocation never loses or creates a cent', () => {
  fc.assert(fc.property(
    fc.integer({ min: 0, max: 1_000_000 }),                 // total in minor units
    fc.integer({ min: 1, max: 20 }),                        // number of parties
    (total, n) => {
      const parts = allocate(total, n);
      expect(parts.reduce((a, b) => a + b, 0)).toBe(total);          // sums exactly to the total
      expect(Math.max(...parts) - Math.min(...parts)).toBeLessThanOrEqual(1);   // fair to within one unit
    },
  ));
});
```

`fast-check` generates many inputs including edge cases and **shrinks** a failure to a minimal example (the same idea as Hypothesis in Python). Use it for money, parsers, serialisers and state machines, next to a few example-based tests that document the rules.

---

## 11. CI: Sharding, Merging Reports, Caching

```yaml
name: e2e
on: { pull_request: {}, schedule: [{ cron: '0 2 * * *' }] }

jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15                                         # hard limit; aim for 10 on a pull request
    container: mcr.microsoft.com/playwright:v1.66.1-noble      # match @playwright/test; same image as local visual baselines
    strategy:
      fail-fast: false
      matrix: { shard: [1, 2, 3, 4] }
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with: { node-version: 22, cache: npm }
      - run: npm ci && npm run typecheck && npm run lint
      - run: npx playwright test --shard=${{ matrix.shard }}/4
        env: { TEST_ENV: stage, QA_PASSWORD: '${{ secrets.QA_PASSWORD }}' }
      - if: always()
        uses: actions/upload-artifact@v7
        with: { name: 'blob-report-${{ matrix.shard }}', path: blob-report, retention-days: 7 }

  report:
    if: always()
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with: { node-version: 22, cache: npm }
      - run: npm ci
      - uses: actions/download-artifact@v8
        with: { path: all-blob-reports, pattern: blob-report-*, merge-multiple: true }
      - run: npx playwright merge-reports --reporter html,junit ./all-blob-reports       # one report for all shards
        env: { PLAYWRIGHT_JUNIT_OUTPUT_FILE: results/junit.xml }                         # otherwise the XML goes to stdout
      - uses: actions/upload-artifact@v7
        with: { name: merged-report, path: "playwright-report\nresults/junit.xml", retention-days: 14 }
```

- **Sharding splits the suite across machines; `merge-reports` combines the blob reports** into one HTML/JUnit report so people read one result. Without the merge step each shard has its own partial report.
- **Gates:** typecheck + lint + a smoke subset on every PR; the full cross-browser suite on merge or nightly. `forbidOnly` blocks a committed `test.only`.
- **Cache** npm by lockfile; use the official Playwright image (or cache browsers keyed by the Playwright version) to avoid downloading browsers each run.
- **Retry only the failures** (`--last-failed`) on a rerun job, label retried passes **flaky**, and publish flake rate and slowest tests as metrics.
- **Secrets** come from the CI secret store, never the repository; mask them in traces.
- More on pipelines: [Automation Reference 7](SDET_Automation_Reference.md#7-cicd-integration) and [2.16](SDET_Automation_Reference.md#216-scaling-execution-and-fixing-flaky-tests).

---

## 12. Designing a TypeScript Test Framework (Architect View)

| Concern | Design guidance |
|---|---|
| **Layers** | Tests (intent) → page objects/components and API clients → Playwright. No selectors or raw HTTP in tests. Dependencies point downward. |
| **Types** | `strict` and `noUncheckedIndexedAccess`; Zod at API and config boundaries with `z.infer` types; `Result`/discriminated unions for outcomes; no `any` in framework code. |
| **Fixtures** | Typed `test.extend`; worker scope for expensive shared resources (tenant, token, DB pool), test scope for isolation; shared sets combined with `mergeTests`; no inheritance-based `BaseTest`. |
| **Config** | One `playwright.config.ts`, environment through `TEST_ENV` and validated settings, `projects` for browsers/roles/API, `forbidOnly` in CI. |
| **Data** | Builders and factories through the API, unique per test and per worker, tracked cleanup, seed logged on failure. |
| **Reliability** | Web-first assertions, `expect.poll`/`toPass`, no fixed waits, network mocks only for third parties, injected clock; retries labelled flaky, with quarantine, an owner and a deadline. |
| **Speed** | Pyramid (most at API/unit level, thin UI journeys), auth by `storageState`, `fullyParallel`, sharding, only impacted or smoke tests on PRs, cached dependencies; track time-to-feedback. |
| **Reporting** | Merged HTML + JUnit, trace/screenshot/video on failure, test-run id header for backend correlation, trends of flake rate, failure causes and duration. |
| **Governance** | `tsc`, ESLint (with `eslint-plugin-playwright`) and unit tests of helpers as a required gate; code review standards for test code; `CODEOWNERS`; template repo; clear contribution guide. |
| **Distribution** | Publish `@org/qa-core` (fixtures, API clients, config, custom matchers) to a private npm registry with semantic versioning, a changelog and a deprecation policy; product teams depend on a range. |
| **Polyglot** | Share **contracts**: OpenAPI/JSON Schema generate Zod and pydantic models; Pact verifies provider and consumer. Do not share test code across languages. |

**Trade-off to articulate:** TypeScript gives strong typing, one language with the front end, and first-class Playwright support, at the price of build/lint tooling and a smaller test-specific ecosystem than Java. A principal-level answer also states what is **deliberately not** tested through the UI and why.

General principles (language-neutral): [Framework Design 10](SDET_Framework_Design.md#10-framework-design-principles-lead-sdet--architect-level) and the language mapping in [10.13](SDET_Framework_Design.md#1013-language-mapping-where-each-principle-is-implemented). More on structure: [Automation Reference 2.6 and 2.17](SDET_Automation_Reference.md#26-fixtures-and-page-objects).

---

## 13. Question Index

| Topic | Covered in |
|---|---|
| Discriminated unions, exhaustive checks, utility types, `satisfies`, structural typing, `as` vs validation | 1 |
| `tsconfig` strictness, `noUncheckedIndexedAccess`, aliases, lint rules, type-check in CI | 2 |
| Projects, setup dependencies, workers vs shards, retries, tags, environments | 3 |
| Typed fixtures, test vs worker scope, factory fixtures, `mergeTests`, `storageState` login | 4 |
| Page objects vs components, locators as fields, returning the next page | 5 |
| Zod validation, `z.infer`, OpenAPI-generated types, typed API clients | 6 |
| Web-first assertions, `expect.poll`, `toPass`, `waitForResponse`, `networkidle`, soft assertions | 7 |
| `route`, mocking vs real backend, HAR, test data, idempotency | 8 |
| Visual snapshots, axe checks, `page.clock` | 9 |
| `fast-check` properties, unit tests for helpers | 10 |
| Sharding, `merge-reports`, caching, gates, flake metrics | 11 |
| Layering, shared package, governance, polyglot contracts | 12 |

### Staff-Level Scenario Questions (practise answering aloud)

1. **"Types pass but the test fails with `undefined` three steps later."** `as` hid a contract change; validate with Zod at the API boundary and generate types from OpenAPI (1, 6).
2. **"Run the same tests as admin, customer and guest without duplicating them."** Projects with `storageState` per role, or `test.use`, with login done once in a setup project (3, 4).
3. **"Parallel runs collide on data."** Worker-scoped tenant, unique data per test, factory fixtures with cleanup, no shared hard-coded accounts (4, 8).
4. **"A UI test passes locally and fails in CI."** Open the trace, compare container image and resources, look for missing `await` and `networkidle`, check shared data and the viewport/locale (7, 11).
5. **"Make 50 teams write tests the same way."** A versioned `@org/qa-core` package with typed fixtures, a template repo, lint rules as a CI gate and `CODEOWNERS` (12).
6. **"Visual tests fail only on CI."** Different OS or fonts; run baselines in the pinned Playwright container, mask dynamic regions, disable animations (9, 11).
7. **"Cut a 60-minute UI suite to 10."** Measure, push checks to API level, login by `storageState`, API test data, shard, run impacted/smoke on PRs, remove fixed waits (7, 11, 12).
8. **"Our API tests use `fetch` and `axios` in different styles."** Standardise on a typed client layer over Playwright's `request` with one timeout, auth and correlation-id policy (6).
