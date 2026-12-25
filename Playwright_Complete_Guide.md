# Playwright Complete Guide (TypeScript)

*Last updated: 2026-12-25.* · Playwright 1.66.1 · Node.js 22+
> Covers day-to-day Playwright commands (what each call does, what it sends and what to watch for) and the high-level and low-level design of the library and test runner — for SDET / Senior SDET / Lead SDET roles.
>
> For setup, framework layout and Selenium comparison in prose, see [SDET Automation Reference](SDET_Automation_Reference.md#2-playwright-typescript). The Selenium counterpart of this page is the [Selenium Complete Guide](Selenium_Complete_Guide.md).

---

## Table of Contents
1. [Command Tree: What You Can Call](#1-command-tree-what-you-can-call)
2. [Start and Stop](#2-start-and-stop)
3. [Page and Navigation](#3-page-and-navigation)
4. [Frames, Tabs, Popups and Dialogs](#4-frames-tabs-popups-and-dialogs)
5. [Browser Context: Cookies, Storage and Emulation](#5-browser-context-cookies-storage-and-emulation)
6. [Finding Elements: Locators](#6-finding-elements-locators)
7. [Narrowing Locators](#7-narrowing-locators)
8. [Element Actions](#8-element-actions)
9. [Element Reading](#9-element-reading)
10. [Waits and Timeouts](#10-waits-and-timeouts)
11. [Assertions](#11-assertions)
12. [Mouse, Keyboard and Touch](#12-mouse-keyboard-and-touch)
13. [Dropdowns, Checkboxes, Files and Downloads](#13-dropdowns-checkboxes-files-and-downloads)
14. [JavaScript in the Page](#14-javascript-in-the-page)
15. [Network and API](#15-network-and-api)
16. [Screenshots, Video, Trace and PDF](#16-screenshots-video-trace-and-pdf)
17. [Test Runner](#17-test-runner)
18. [Configuration, Projects and CI](#18-configuration-projects-and-ci)
19. [Debugging](#19-debugging)
20. [AI Tooling](#20-ai-tooling)
21. [End-to-end Example](#21-end-to-end-example)
22. [Errors You Will Meet](#22-errors-you-will-meet)
23. [Selenium to Playwright](#23-selenium-to-playwright)
24. [High-level Design (HLD)](#24-high-level-design-hld)
25. [Low-level Design (LLD)](#25-low-level-design-lld)

---

## 1. Command Tree: What You Can Call

```text
Start & stop
├── chromium / firefox / webkit .launch(options)
├── chromium.launchPersistentContext(userDataDir)
├── chromium.connect(wsEndpoint) / connectOverCDP(url)
├── browser.newContext(options) / browser.newPage()
├── context.newPage()
└── page.close() / context.close() / browser.close()

page
├── goto(url) / reload() / goBack() / goForward()
├── url() / title() / content() / setContent(html)
└── setViewportSize() / bringToFront() / emulateMedia()

Frames, tabs, dialogs
├── page.frameLocator(selector) / locator.contentFrame()
├── page.frame({ name }) / page.frames() / page.mainFrame()
├── page.waitForEvent('popup') / context.waitForEvent('page')
├── context.pages() / page.opener()
└── page.on('dialog') / page.once('dialog')

context
├── addCookies() / cookies() / clearCookies()
├── storageState() / setStorageState()
├── page.localStorage / page.sessionStorage
├── credentials (virtual passkeys) / setHTTPCredentials()
├── grantPermissions() / clearPermissions()
├── setGeolocation() / setOffline() / setExtraHTTPHeaders()
└── addInitScript() / exposeFunction()

Find elements
├── getByRole / getByLabel / getByPlaceholder / getByText
├── getByAltText / getByTitle / getByTestId
├── locator(css | xpath)
└── filter() / first() / last() / nth() / and() / or() / within()

locator (actions)
├── click() / dblclick() / hover() / tap()
├── fill() / clear() / pressSequentially() / press()
├── check() / uncheck() / setChecked() / selectOption()
├── setInputFiles() / dragTo() / drop()
└── focus() / blur() / scrollIntoViewIfNeeded() / dispatchEvent()

locator (reading)
├── textContent() / innerText() / innerHTML() / inputValue()
├── getAttribute() / boundingBox() / ariaSnapshot()
├── isVisible() / isHidden() / isEnabled() / isDisabled()
├── isEditable() / isChecked()
└── count() / all() / allInnerTexts() / allTextContents()

Waits
├── locator.waitFor()
├── page.waitForURL() / waitForLoadState()
├── page.waitForResponse() / waitForRequest() / waitForEvent()
└── page.waitForFunction() / waitForTimeout()

expect
├── expect(locator)…  / expect(page)… / expect(apiResponse).toBeOK()
├── expect.soft() / expect.poll()
└── expect(async () => {}).toPass()

Input devices
├── page.keyboard  down / up / press / type / insertText
├── page.mouse     move / down / up / click / dblclick / wheel
└── page.touchscreen  tap

JavaScript
├── page.evaluate() / evaluateHandle()
└── locator.evaluate() / evaluateAll()

Network & API
├── page.route() / context.route() / routeFromHAR() / routeWebSocket()
├── route.fulfill() / continue() / abort() / fallback() / fetch()
└── request.get() / post() / put() / patch() / delete() / newContext()

Evidence
├── page.screenshot() / locator.screenshot() / page.pdf()
├── context.tracing.start() / stop()
└── page.video() / consoleMessages() / pageErrors() / requests()

Test runner
├── test() / test.describe() / test.step()
├── test.beforeEach() / afterEach() / beforeAll() / afterAll()
├── test.extend() / test.use()
├── test.skip() / fixme() / fail() / slow() / only()
├── expect.extend() / mergeTests()
└── { lock } / retryStrategy / workerInfo.parallelIndex

Debugging
└── page.pause() / --debug / --ui / show-trace / trace
```

---

> Unless a block has its own `import`, the TypeScript snippets run inside a test, where `page`, `context`, `browser`, `request`, `testInfo` and `expect` are available. Selectors and URLs are placeholders for your own app. Each block stands on its own.

## 2. Start and Stop

**Flow:** `launch()` → `browser process starts` → `newContext()` → `newPage()` → `page ready` → `close()`

In **Sends**, `Object.method` is the message the client sends to the Playwright server (see [section 25.6](#256-the-client-server-protocol)).

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `chromium.launch(options)` | Start a local browser (also `firefox`, `webkit`) | `BrowserType.launch` | Headless by default; `channel: 'chrome'` or `'msedge'` uses a branded browser |
| `chromium.launchPersistentContext(dir)` | Browser with a real profile directory | `BrowserType.launchPersistentContext` | Returns a context, not a browser; one launch per directory |
| `chromium.connect(wsEndpoint)` | Use a remote Playwright browser server | `WebSocket connection` | Client and server versions must match on major and minor |
| `chromium.connectOverCDP(url)` | Attach to a running Chromium | `BrowserType.connectOverCDP` | Chromium only, with fewer guarantees than `connect` |
| `browser.newContext(options)` | Isolated profile: own cookies and storage | `Browser.newContext` | Cheap; one per test or per user |
| `context.newPage()` | New tab in that context | `BrowserContext.newPage` | |
| `page.close()` | Close the tab | `Page.close` | `runBeforeUnload: true` to fire unload handlers |
| `context.close()` | Close the context and its pages | `BrowserContext.close` | Flushes videos and HAR files to disk |
| `browser.close()` | Close the browser | `Browser.close` | For a connected browser this disconnects and closes its contexts |

```ts
import { chromium, devices } from '@playwright/test';

// Local browser
const browser = await chromium.launch({ headless: false, slowMo: 100 });
try {
  const context = await browser.newContext({ viewport: { width: 1920, height: 1080 } });
  const page = await context.newPage();
  await page.goto('https://example.com');
  await page.close({ runBeforeUnload: true });
  await context.close();
} finally {
  await browser.close();
}

// Persistent profile: returns a context
const profile = await chromium.launchPersistentContext('.profile');
await profile.close();

// Remote Playwright browser server
const remote = await chromium.connect('ws://localhost:3000/');
await remote.close();

// Running Chromium started with --remote-debugging-port=9222
const attached = await chromium.connectOverCDP('http://localhost:9222');
await attached.close();
```

Inside `@playwright/test` you do not write this: the `browser`, `context` and `page` fixtures do it (see [section 17](#17-test-runner)).

---

## 3. Page and Navigation

**Flow:** `page.goto(url)` → `Frame.goto` → `browser navigates` → `returns at waitUntil`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `page.goto(url, { waitUntil })` | Open a URL; returns the main `Response` | `Frame.goto` | `load` by default; also `domcontentloaded`, `commit`, `networkidle` (discouraged) |
| `page.reload()` | Reload | `Page.reload` | Locators keep working; old `ElementHandle`s do not |
| `page.goBack()` / `page.goForward()` | History | `Page.goBack`, `Page.goForward` | Resolves to `null` if there is no history entry |
| `page.url()` | Current address | `(cached in client)` | Synchronous, no `await` |
| `page.title()` | Page title | `Frame.title` | For checks use `expect(page).toHaveTitle()` |
| `page.content()` | Full HTML | `Frame.content` | |
| `page.setContent(html)` | Load HTML directly | `Frame.setContent` | Good for isolated component checks |
| `page.setViewportSize({ width, height })` | Resize | `Page.setViewportSize` | Responsive checks |
| `page.emulateMedia({ colorScheme })` | Dark mode, print media, reduced motion | `Page.emulateMedia` | |
| `page.bringToFront()` | Focus the tab | `Page.bringToFront` | Rarely needed: background pages accept input |

```ts
const response = await page.goto('/', { waitUntil: 'domcontentloaded' });
console.log(response?.status());

await page.goto('/terms');
await page.goBack();                                   // null if there is no history
await page.goForward();
await page.reload();

const url = page.url();                                // no await
const title = await page.title();
const html = await page.content();

await page.setContent('<h1>Component check</h1>');
await page.setViewportSize({ width: 390, height: 844 });
await page.emulateMedia({ colorScheme: 'dark', reducedMotion: 'reduce' });
await page.bringToFront();
```

---

## 4. Frames, Tabs, Popups and Dialogs

**There is no `switchTo()`.** You hold a reference to the frame or page you want and call it directly. Nothing to switch back.

**Flow (new tab):** `start waiting` → `click` → `'popup' event` → `use the new Page`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `page.frameLocator('#pay')` | Locate inside an iframe | `(client side)` | Resolved at action time, survives frame reloads |
| `locator.contentFrame()` | Turn an iframe locator into a `FrameLocator` | `(client side)` | |
| `page.frame({ name })` / `page.frame({ url })` | A `Frame` object, or `null` | `(client side)` | Snapshot of now; it does not wait |
| `page.frames()` / `page.mainFrame()` | Frame tree | `(client side)` | |
| `page.waitForEvent('popup')` | New tab opened by this page | `event from server` | Start waiting **before** the click |
| `context.waitForEvent('page')` | Any new page in the context | `event from server` | |
| `context.pages()` / `page.opener()` | Open tabs, and who opened one | `(client side)` | |
| `page.on('dialog', handler)` | Handle alert, confirm, prompt, beforeunload | `event from server` | With no handler, dialogs are **dismissed** automatically |
| `dialog.accept(text)` / `dialog.dismiss()` | OK or Cancel | `Dialog.accept`, `Dialog.dismiss` | A registered handler must do one of them or the page stays blocked |
| `dialog.message()` / `dialog.type()` | Read the dialog | `(client side)` | |

```ts
// Frames
await page.frameLocator('#pay-frame').getByLabel('Card number').fill('4111111111111111');
const inner = page.locator('#pay-frame').contentFrame();
await expect(inner.getByLabel('Card number')).toHaveValue('4111111111111111');
const byName = page.frame({ name: 'pay-frame' });      // Frame or null, no waiting
const byUrl = page.frame({ url: /frame/ });
const frames = page.frames();
const top = page.mainFrame();

// New tab opened by a click: start waiting first
const popupPromise = page.waitForEvent('popup');
await page.getByRole('link', { name: 'Terms' }).click();
const terms = await popupPromise;
await expect(terms).toHaveTitle(/Terms/);
console.log(context.pages().length, await terms.opener() === page);
await terms.close();

// The same, waiting at context level
const pagePromise = context.waitForEvent('page');
await page.getByRole('link', { name: 'Terms' }).click();
await (await pagePromise).close();

// Dialogs: register the handler first
page.once('dialog', async dialog => {
  console.log(dialog.type(), dialog.message());
  await dialog.accept();
});
await page.getByRole('button', { name: 'Delete' }).click();

page.once('dialog', dialog => dialog.dismiss());       // Cancel
await page.getByRole('button', { name: 'Delete' }).click();

page.once('dialog', dialog => dialog.accept('abc'));   // text for a prompt
await page.getByRole('button', { name: 'Rename' }).click();
```

---

## 5. Browser Context: Cookies, Storage and Emulation

**Flow:** `browser.newContext(options)` → `set cookies / permissions / routes` → `every page in it inherits`

**`storageState()` does not save `sessionStorage`.** An app that keeps its token there looks signed out in the new context. Save it yourself and restore it with `addInitScript` (example below). Passkeys are saved only with `storageState({ credentials: true })`, and IndexedDB only with `indexedDB: true`.

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `context.addCookies([{ name, value, url }])` | Add cookies | `BrowserContext.addCookies` | Needs `url`, or `domain` and `path`; no need to open the site first |
| `context.cookies(urls?)` | Read cookies | `BrowserContext.cookies` | |
| `context.clearCookies({ name })` | Delete all, or matching | `BrowserContext.clearCookies` | |
| `context.storageState({ path })` | Save cookies and local storage | `BrowserContext.storageState` | `indexedDB: true` to include IndexedDB; keep the file out of git |
| `context.setStorageState(path)` | Replace state in an existing context | `BrowserContext.setStorageState` | |
| `newContext({ storageState })` | Start already signed in | `Browser.newContext` | The usual way to skip UI login |
| `context.grantPermissions(['geolocation'])` | Grant browser permissions | `BrowserContext.grantPermissions` | Names differ between browsers |
| `context.setGeolocation({ latitude, longitude })` | Fake location | `BrowserContext.setGeolocation` | Grant the permission too |
| `context.setOffline(true)` | Cut the network | `BrowserContext.setOffline` | |
| `context.setExtraHTTPHeaders(headers)` | Header on every request | `BrowserContext.setExtraHTTPHeaders` | |
| `context.addInitScript(fn)` | Script that runs before page scripts | `BrowserContext.addInitScript` | Runs on every navigation |
| `page.clock.install()` / `runFor()` / `setFixedTime()` | Control time | `BrowserContext.clockInstall` and related | Install before the app reads the time |
| `newContext({ ...devices['iPhone 14'] })` | Mobile emulation | `Browser.newContext` | Emulation, not a real device |
| `page.localStorage`, `page.sessionStorage` | `getItem`, `setItem`, `items`, `removeItem`, `clear` | `webStorage…` | For the current page's origin |
| `context.credentials` | Virtual WebAuthn authenticator for passkeys | `credentials…` | `install()` before the page uses `navigator.credentials` |
| `httpCredentials` option | Basic and other HTTP auth | `Browser.newContext` | Or `setHTTPCredentials()` |
| `clientCertificates` option | Mutual TLS | `Browser.newContext` | One entry per `origin`, PEM or PFX |
| `proxy` option | Route traffic through a proxy | `Browser.newContext` | `server`, `bypass`, `username`, `password` |
| `timezoneId`, `userAgent`, `locale` options | Regional and client variations | `Browser.newContext` | All can be set in `use` |

```ts
// Cookies
await context.addCookies([{ name: 'token', value: 'abc123', url: page.url() }]);
const cookies = await context.cookies();
await context.clearCookies({ name: 'token' });
await context.clearCookies();

// Saved sign-in state
await context.storageState({ path: 'auth/admin.json' });
await context.setStorageState('auth/admin.json');

// Two users in one test
const admin = await browser.newContext({ storageState: 'auth/admin.json' });
const buyer = await browser.newContext({ storageState: 'auth/buyer.json' });
const adminPage = await admin.newPage();
const buyerPage = await buyer.newPage();
await admin.close();
await buyer.close();

// Permissions, location, network, headers
await context.grantPermissions(['geolocation']);
await context.setGeolocation({ latitude: 56.95, longitude: 24.11 });
await context.setOffline(true);
await context.setOffline(false);
await context.setExtraHTTPHeaders({ 'x-test-run': '1' });
await context.addInitScript(() => localStorage.setItem('flag', 'on'));

// Web storage of the current origin
await page.localStorage.setItem('theme', 'dark');
const theme = await page.localStorage.getItem('theme');
await page.sessionStorage.setItem('step', '2');
const stored = await page.sessionStorage.items();      // [{ name, value }]

// Time
await page.clock.install({ time: new Date('2026-01-01T10:00:00') });
await page.goto('/');
await page.clock.runFor(5000);
await page.clock.setFixedTime(new Date('2026-06-01T10:00:00'));

// Mobile emulation: import { devices } from '@playwright/test'
const phone = await browser.newContext({ ...devices['iPhone 14'] });
await phone.close();
```

```ts
// Carry sessionStorage into another context
const saved = JSON.stringify(await page.sessionStorage.items());
const next = await browser.newContext({ storageState: await context.storageState() });
await next.addInitScript(json => {
  if (sessionStorage.length) return;                    // do not overwrite later changes
  for (const { name, value } of JSON.parse(json)) sessionStorage.setItem(name, value);
}, saved);
await next.close();
```

```ts
// Context options: HTTP auth, mutual TLS, proxy, region
const secured = await browser.newContext({
  httpCredentials: { username: 'qa', password: process.env.QA_PASSWORD ?? '' },
  clientCertificates: [{ origin: 'https://mtls.example.com', certPath: 'certs/qa.pem', keyPath: 'certs/qa.key' }],
  proxy: { server: 'http://proxy.internal:3128', bypass: 'localhost' },
  timezoneId: 'Europe/Riga',
  locale: 'lv-LV',
  userAgent: 'qa-bot',
});
await secured.close();
```

```ts
// Passkeys: register and sign in without a real authenticator
await context.credentials.install();                   // before the app touches navigator.credentials
await page.goto('/security');
await page.getByRole('button', { name: 'Add passkey' }).click();
await expect(page.getByText('Passkey added')).toBeVisible();
const [passkey] = await context.credentials.get();     // keys included: store safely to re-seed with create()

await page.getByRole('button', { name: 'Sign in with passkey' }).click();
await expect(page.getByText('Signed in')).toBeVisible();
await context.credentials.delete(passkey.id);
```

---

## 6. Finding Elements: Locators

**Flow:** `page.getByRole(…)` → `Locator (a description, nothing searched yet)` → `action or assertion` → `resolved then, retried until ready`

A locator sends **nothing** when you create it. It is resolved every time you use it, so there is no stale element.

| Call | Finds by | Prefer it for | Watch for |
|---|---|---|---|
| `getByRole('button', { name: 'Save' })` | ARIA role and accessible name | Most controls (first choice) | `name` matches substrings, ignoring case; add `exact: true` if needed |
| `getByLabel('Email')` | Associated label | Form fields | |
| `getByPlaceholder('Search')` | Placeholder | Fields without a label | |
| `getByText('Order confirmed')` | Text content | Non-interactive content | Normalises whitespace |
| `getByAltText('Logo')` | `alt` | Images | |
| `getByTitle('Close')` | `title` | Icon buttons | |
| `getByTestId('checkout')` | `data-testid` | No user-facing handle | Attribute set by `testIdAttribute` |
| `locator('#id')` / `locator('.a > b')` | CSS | Last resort | Pierces open shadow roots, not closed ones |
| `locator('xpath=//div')` | XPath | Legacy pages | Does **not** pierce shadow roots |

**Strictness:** an action or single-element read on a locator that matches several elements throws `strict mode violation`. Narrow the locator instead of adding `.first()` by habit.

```ts
await page.getByRole('button', { name: 'Save', exact: true }).click();
await page.getByLabel('Email').fill('qa@example.com');
await page.getByPlaceholder('Search').fill('iMac');
await expect(page.getByText('Order confirmed')).toBeVisible();
await expect(page.getByAltText('Logo')).toBeVisible();
await page.getByTitle('Close').click();
await page.getByTestId('checkout').click();
await page.locator('#status').click();                 // CSS id
await page.locator('.a > b').click();                  // CSS
await expect(page.locator('xpath=//h1')).toHaveText('Shop');
await page.locator('my-widget button').click();        // CSS goes into the shadow root
```

---

## 7. Narrowing Locators

**Flow:** `base locator` → `filter / chain / pick` → `new Locator`

| Call | Does | Watch for |
|---|---|---|
| `locator.locator(sel)` / `locator.getByRole(…)` | Search inside | Chaining reads like the page structure |
| `locator.filter({ hasText })` / `filter({ hasNotText })` | Keep by text | |
| `locator.filter({ has })` / `filter({ hasNot })` | Keep by a child locator | The inner locator is relative to the outer one |
| `locator.filter({ visible: true })` | Keep visible matches | |
| `locator.first()` / `last()` / `nth(i)` | Pick by position | Fragile if order changes |
| `locator.and(other)` | Matches both | |
| `locator.or(other)` | Matches either | Throws on strictness if both are present |
| `locator.describe('Cart row')` | Readable name in traces and errors | |
| `locator.within(parent)` | Matches inside each `parent` | `nth()` counts inside each parent: a whole column of a table |

```ts
// Chain and filter
const cart = page.locator('#cart');
const rows = cart.getByRole('row');
const imac = rows.filter({ hasText: 'iMac' });
const others = rows.filter({ hasNotText: 'iMac' });
const byChild = rows.filter({ has: page.getByText('iMac') });
const without = rows.filter({ hasNot: page.getByText('iMac') });
const shown = rows.filter({ visible: true });

// By position
await expect(rows.first()).toContainText('iMac');
await expect(rows.last()).toContainText('Mouse');
await expect(rows.nth(1)).toContainText('Mouse');

// Combine
const save = page.getByRole('button').and(page.getByText('Save', { exact: true }));
const done = page.getByText('Order confirmed').or(page.getByText('Order failed'));
await expect(done).toBeVisible();

// Second cell of every row
const prices = page.getByRole('cell').nth(1).within(page.getByRole('row'));

// Readable name in traces
const row = imac.describe('Cart row');
await row.getByRole('button', { name: 'Remove' }).click();
```

---

## 8. Element Actions

**Flow:** `locator.click()` → `resolve` → `actionability checks` → `scroll into view` → `hit-target check` → `real input` → `wait for navigation to start`

The **Checks** column lists what Playwright auto-waits for: V visible, S stable, R receives events, E enabled, Ed editable. Actions with V also need the element not to be inert, except `hover`, `dragTo` and `selectText`.

| Call | Does | Checks | Sends | Watch for |
|---|---|---|---|---|
| `click(options)` | Click the centre | V S R E | `Frame.click` | `button`, `modifiers`, `position`, `trial: true` |
| `dblclick()` | Double-click | V S R E | `Frame.dblclick` | |
| `hover()` | Move the mouse over | V S R | `Frame.hover` | |
| `tap()` | Touch tap | V S R E | `Frame.tap` | Context needs `hasTouch: true` |
| `fill(text)` | Set the value of an input | V E Ed | `Frame.fill` | Replaces the value; one `input` event, no key events |
| `clear()` | Empty the field | V E Ed | `Frame.fill` | |
| `pressSequentially(text, { delay })` | Type key by key | none | `Frame.type` | Only when the app needs key events (autocomplete) |
| `press('Control+A')` | Key or shortcut | none | `Frame.press` | |
| `check()` / `uncheck()` / `setChecked(bool)` | Checkbox, radio | V S R E | `Frame.check`, `Frame.uncheck` | Verifies the state changed |
| `selectOption(value)` | Native `<select>` | V E | `Frame.selectOption` | |
| `setInputFiles(path)` | Attach files | none | `Frame.setInputFiles` | |
| `dragTo(target)` | Drag and drop | V S R | `Frame.dragAndDrop` | |
| `drop({ files })` | Drop files or data from outside the page | see API docs | `Frame.drop` | Newer API |
| `focus()` / `blur()` | Focus control | none | `Frame.focus`, `Frame.blur` | |
| `scrollIntoViewIfNeeded()` | Scroll to it | S | `ElementHandle.scrollIntoViewIfNeeded` | Actions already scroll |
| `dispatchEvent('click')` | Fire a DOM event | none | `Frame.dispatchEvent` | Bypasses user-like behaviour |

`force: true` skips the non-essential checks. It usually hides a real defect, such as an overlay covering the button.

```ts
const box = page.locator('#box');
await box.click();
await box.click({ button: 'right', modifiers: ['Shift'], position: { x: 5, y: 5 } });
await box.click({ trial: true });                      // checks only, no click
await box.dblclick();
await box.hover();
// tap() needs hasTouch: true
const touch = await browser.newContext({ hasTouch: true });
const touchPage = await touch.newPage();
await touchPage.goto(page.url());
await touchPage.locator('#box').tap();
await touch.close();

const email = page.getByLabel('Email');
await email.fill('qa@example.com');
await email.clear();
await email.pressSequentially('qa@example.com', { delay: 50 });
await email.press('Control+A');

const agree = page.getByLabel('I agree');
await agree.check();
await agree.uncheck();
await agree.setChecked(true);

await page.getByLabel('Country').selectOption('IN');
await page.getByLabel('Attachment').setInputFiles({
  name: 'a.txt', mimeType: 'text/plain', buffer: Buffer.from('hi'),
});
await box.dragTo(page.locator('#bin'));
await page.locator('#bin').drop({ files: { name: 'a.txt', mimeType: 'text/plain', buffer: Buffer.from('hi') } });

await email.focus();
await email.blur();
await page.locator('#footer').scrollIntoViewIfNeeded();
await box.dispatchEvent('click');
```

---

## 9. Element Reading

**Flow:** `locator.textContent()` → `wait for the element` → `read once` → `value`

| Call | Returns | Waits for the element? | Watch for |
|---|---|---|---|
| `textContent()` | All text, including hidden | Yes | |
| `innerText()` | Rendered text | Yes | Affected by CSS |
| `innerHTML()` | Inner markup | Yes | |
| `inputValue()` | Value of input, textarea, select | Yes | `textContent()` does not give it |
| `getAttribute(name)` | Attribute or `null` | Yes | |
| `boundingBox()` | Position and size, or `null` | Yes | Relative to the main frame viewport |
| `ariaSnapshot()` | Accessibility tree as YAML | Yes | |
| `isVisible()` / `isHidden()` | Boolean, **right now** | No | No retry: assert with `toBeVisible()` instead |
| `isEnabled()` / `isDisabled()` / `isEditable()` / `isChecked()` | Boolean | Yes, then reads once | |
| `count()` | Number of matches now | No | Use `toHaveCount()` for checks |
| `all()` | One locator per match now | No | Wait for the list first |
| `allInnerTexts()` / `allTextContents()` | Text of every match | No | Same caution |

**Read for data, assert for checks.** `expect(await el.textContent()).toBe('Paid')` checks once; `await expect(el).toHaveText('Paid')` retries.

```ts
const total = page.getByTestId('total');
const all = await total.textContent();
const rendered = await total.innerText();
const markup = await page.locator('#cart').innerHTML();

const email = page.getByLabel('Email');
await email.fill('qa@example.com');
const value = await email.inputValue();
const type = await email.getAttribute('type');         // null if missing
const rect = await email.boundingBox();
const tree = await page.locator('form').ariaSnapshot();

// Right now, no retry
const visible = await total.isVisible();
const hidden = await total.isHidden();

// Wait for the element, then read once
const enabled = await email.isEnabled();
const disabled = await email.isDisabled();
const editable = await email.isEditable();
const checked = await page.getByLabel('I agree').isChecked();

// Lists: wait first
const rows = page.locator('#cart tr');
await expect(rows).toHaveCount(2);
const count = await rows.count();
for (const row of await rows.all()) console.log(await row.innerText());
const inner = await rows.allInnerTexts();
const texts = await rows.allTextContents();
```

---

## 10. Waits and Timeouts

**Flow:** `condition` → `watched or polled` → `met or TimeoutError`

| Call | Waits for | Watch for |
|---|---|---|
| `locator.waitFor({ state })` | `visible`, `hidden`, `attached`, `detached` | Default `visible` |
| `page.waitForURL(pattern)` | Navigation to a matching URL | |
| `page.waitForLoadState(state)` | `load`, `domcontentloaded`, `networkidle` | Does not mean an SPA has finished rendering |
| `page.waitForResponse(predicateOrUrl)` | A response | Start waiting **before** the trigger |
| `page.waitForRequest(predicateOrUrl)` | A request | Same |
| `page.waitForEvent(name)` | `download`, `popup`, `filechooser`, `console` and more | Same |
| `page.waitForFunction(fn)` | A JavaScript condition in the page | |
| `page.waitForTimeout(ms)` | Fixed sleep | Debugging only |
| `page.addLocatorHandler(locator, fn)` | Not a wait: closes an overlay when it appears | For random cookie banners and popups |

| Timeout | Default | Set with |
|---|---|---|
| Test | 30 s | `timeout`, `test.setTimeout()`, `test.slow()` (triples it) |
| Assertion | 5 s | `expect.timeout`, or `{ timeout }` on the assertion |
| Action | none (bounded by the test) | `use.actionTimeout`, `page.setDefaultTimeout()` |
| Navigation | none (bounded by the test) | `use.navigationTimeout`, `page.setDefaultNavigationTimeout()` |
| Whole run | none | `globalTimeout` |

```ts
await page.locator('#status').waitFor({ state: 'visible' });
await page.locator('#spinner').waitFor({ state: 'detached' });
await page.waitForURL('**/');
await page.waitForLoadState('load');

// Start waiting before the trigger
const requestPromise = page.waitForRequest('**/api/orders');
const responsePromise = page.waitForResponse(r => r.url().includes('/api/orders') && r.ok());
await page.getByRole('button', { name: 'Pay' }).click();
await requestPromise;
const order = await (await responsePromise).json();

const downloadPromise = page.waitForEvent('download');
await page.getByRole('link', { name: 'Export' }).click();
await downloadPromise;

await page.waitForFunction(() => document.readyState === 'complete');
await page.waitForTimeout(500);                        // debugging only

// Close an overlay whenever it gets in the way
await page.addLocatorHandler(page.locator('#banner'), async () => {
  await page.getByRole('button', { name: 'Accept cookies' }).click();
});
await page.getByRole('button', { name: 'Show banner' }).click();
await page.getByTestId('checkout').click();
```

```ts
// playwright.config.ts
import { defineConfig } from '@playwright/test';

export default defineConfig({
  timeout: 30_000,                      // per test
  expect: { timeout: 5_000 },           // per assertion
  globalTimeout: 60 * 60_000,           // whole run
  use: {
    actionTimeout: 10_000,
    navigationTimeout: 15_000,
  },
});
```

```ts
// Per test or per page
test.setTimeout(60_000);
test.slow();                            // triples the timeout
page.setDefaultTimeout(10_000);
page.setDefaultNavigationTimeout(15_000);
await expect(page.locator('#status')).toBeVisible({ timeout: 10_000 });
```

---

## 11. Assertions

**Flow:** `await expect(locator).toHaveText('Paid')` → `Frame.expect` → `server checks, retries` → `pass or fail at timeout`

| Assertion | Checks |
|---|---|
| `toBeVisible()` / `toBeHidden()` / `toBeAttached()` | Presence |
| `toBeEnabled()` / `toBeDisabled()` / `toBeEditable()` / `toBeChecked()` / `toBeFocused()` | State |
| `toBeEmpty()` / `toBeInViewport()` | Content, position |
| `toHaveText()` / `toContainText()` | Exact or partial text; an array checks a list |
| `toHaveValue()` / `toHaveValues()` | Form values |
| `toHaveAttribute()` / `toHaveClass()` / `toContainClass()` / `toHaveId()` | DOM attributes |
| `toHaveCSS()` / `toHaveJSProperty()` | Style, JS property |
| `toHaveCount(n)` | Number of matches |
| `toHaveAccessibleName()` / `toHaveAccessibleDescription()` / `toHaveRole()` | Accessibility |
| `toMatchAriaSnapshot()` | Accessibility tree shape |
| `toHaveScreenshot()` | Visual comparison against a baseline |
| `expect(page).toHaveURL()` / `toHaveTitle()` | Page |
| `expect(response).toBeOK()` | API status 200–299 |

| Form | Behaviour |
|---|---|
| `expect(locator).not.toBeVisible()` | Retries until the condition is false |
| `expect.soft(…)` | Records the failure and continues |
| `expect.poll(fn).toBe(x)` | Retries a function that returns a value |
| `expect(async () => {…}).toPass({ timeout })` | Retries a whole block until it stops throwing |
| `expect(value).toBe(x)` | Plain value check, **no retry**, no `await` |

```ts
const save = page.getByRole('button', { name: 'Save', exact: true });
const email = page.getByLabel('Email');
const status = page.locator('#status');

// Presence and state
await expect(save).toBeVisible();
await expect(page.locator('#spinner')).toBeHidden();
await expect(save).toBeAttached();
await expect(save).toBeEnabled();
await expect(page.locator('#off')).toBeDisabled();
await expect(email).toBeEditable();
await page.getByLabel('I agree').check();
await expect(page.getByLabel('I agree')).toBeChecked();
await email.focus();
await expect(email).toBeFocused();
await expect(email).toBeEmpty();
await expect(email).toBeInViewport();

// Text and values
await expect(page.getByRole('alert')).toContainText('Payment received');
await expect(status).toHaveText('ok');
await expect(page.locator('#cart tr td:first-child')).toHaveText(['iMac', 'Mouse']);
await email.fill('qa@example.com');
await expect(email).toHaveValue('qa@example.com');
await page.getByLabel('Tags').selectOption(['a', 'b']);
await expect(page.getByLabel('Tags')).toHaveValues(['a', 'b']);

// DOM, style, accessibility
await expect(save).toHaveAttribute('type', 'button');
await expect(save).toHaveClass('primary big');
await expect(save).toContainClass('primary');
await expect(save).toHaveId('save');
await expect(status).toHaveCSS('display', 'block');
await expect(save).toHaveJSProperty('disabled', false);
await expect(page.locator('#cart tr')).toHaveCount(2);
await expect(save).toHaveAccessibleName('Save');
await expect(save).toHaveAccessibleDescription('Saves the order');
await expect(save).toHaveRole('button');
await expect(page.locator('#cart')).toMatchAriaSnapshot(`
  - table:
    - rowgroup:
      - row /iMac/
      - row /Mouse/
`);
await expect(page).toHaveScreenshot('home.png');       // first run writes the baseline and fails

// Page and API
await expect(page).toHaveURL('/');
await expect(page).toHaveTitle('Shop');
await expect(await request.get('/api/orders/42')).toBeOK();

// Other forms
await expect(page.locator('#spinner')).not.toBeVisible();
await expect.soft(page.getByTestId('total')).toHaveText('$120.00');
await expect.poll(async () => (await request.get('/api/orders/42')).status()).toBe(200);
await expect(async () => {
  const res = await request.get('/api/orders/42');
  expect(res.status()).toBe(200);
}).toPass({ timeout: 10_000 });
expect(1 + 1).toBe(2);                                 // plain value, no retry
```

A missing `await` on a web assertion is a common cause of false passes. Lint with `@typescript-eslint/no-floating-promises`.

Two more traps:
- **`not.toBeVisible()` and `toBeHidden()` pass when the element does not exist**, so a mistyped locator passes. Prove the locator first (assert it visible before the action that hides it), or assert what should be there instead.
- **`toPass()` ignores `expect.timeout`.** Its own default timeout is 0, so without `{ timeout }` it retries until the test times out.

### Visual comparison

```ts
await expect(page).toHaveScreenshot('cart.png', {
  maxDiffPixelRatio: 0.01,                   // or maxDiffPixels
  mask: [page.getByTestId('total')],         // hide changing data
  animations: 'disabled',
});
```

Baselines differ by browser and operating system, so create them where CI runs (the Docker image in [section 18](#18-configuration-projects-and-ci)). Accept intended changes with `npx playwright test --update-snapshots`, then review the image diff like code. Project-wide limits go in `expect.toHaveScreenshot` in the config.

### Custom matchers

```ts
import { test, expect as baseExpect, type Locator } from '@playwright/test';

export const expect = baseExpect.extend({
  async toHaveAmount(locator: Locator, amount: number, options?: { timeout?: number }) {
    const expected = `$${amount.toFixed(2)}`;
    let pass = true;
    let message = '';
    try {
      // Reuse a web-first assertion so it still retries
      await baseExpect(locator).toHaveText(expected, options);
    } catch (e) {
      pass = false;
      message = (e as Error).message;
    }
    return { pass, name: 'toHaveAmount', message: () => message || `expected not to show ${expected}` };
  },
});

test('total', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByTestId('total')).toHaveAmount(120);
});
```

This short form is for positive use. For `.not`, run the inner assertion with `this.isNot` taken into account.

---

## 12. Mouse, Keyboard and Touch

**Flow:** `page.keyboard / mouse / touchscreen` → `raw input at the focused element or coordinates` → `no auto-wait`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `keyboard.press('Shift+Tab')` | Press and release | `Page.keyboardPress` | |
| `keyboard.down('Shift')` / `up('Shift')` | Hold and release | `Page.keyboardDown`, `Page.keyboardUp` | Always release |
| `keyboard.type(text)` | Key events per character | `Page.keyboardType` | |
| `keyboard.insertText(text)` | Insert without key events | `Page.keyboardInsertText` | |
| `mouse.move(x, y, { steps })` | Move | `Page.mouseMove` | |
| `mouse.down()` / `mouse.up()` | Button press and release | `Page.mouseDown`, `Page.mouseUp` | Manual drag and drop |
| `mouse.click(x, y)` / `dblclick(x, y)` | Click at coordinates | `Page.mouseClick` | For canvas and maps |
| `mouse.wheel(dx, dy)` | Scroll | `Page.mouseWheel` | Does not wait for scrolling to finish |
| `touchscreen.tap(x, y)` | Tap | `Page.touchscreenTap` | Needs `hasTouch: true` |

```ts
await page.getByLabel('Email').focus();
await page.keyboard.press('Shift+Tab');
await page.getByLabel('Email').focus();
await page.keyboard.down('Shift');
await page.keyboard.press('KeyA');
await page.keyboard.up('Shift');                       // always release
await page.keyboard.type('bc');
await page.keyboard.insertText(' pasted');

// Coordinates, for canvas and maps
const box = (await page.locator('#box').boundingBox())!;
const x = box.x + box.width / 2;
const y = box.y + box.height / 2;
await page.mouse.move(x, y, { steps: 5 });
await page.mouse.down();
await page.mouse.move(x, y + 40);
await page.mouse.up();
await page.mouse.click(x, y);
await page.mouse.dblclick(x, y);
await page.mouse.wheel(0, 600);

// Touch needs hasTouch: true
const touch = await browser.newContext({ hasTouch: true });
const touchPage = await touch.newPage();
await touchPage.goto(page.url());
await touchPage.touchscreen.tap(20, 20);
await touch.close();
```

---

## 13. Dropdowns, Checkboxes, Files and Downloads

| Need | Call | Watch for |
|---|---|---|
| Native `<select>` by value or label | `selectOption('IN')`, `selectOption({ label: 'India' })` | Value or label both work as a plain string |
| Native `<select>` by position | `selectOption({ index: 2 })` | |
| Multi-select | `selectOption(['a', 'b'])` | |
| Custom dropdown (divs) | `click()` the box, then `getByRole('option', { name }).click()` | `selectOption` will not work |
| Checkbox or radio | `check()`, `uncheck()`, `setChecked(flag)` | |
| Upload to an input | `setInputFiles('a.pdf')`, `setInputFiles([])` to clear | Also accepts `{ name, mimeType, buffer }` |
| Upload via a native chooser | `page.waitForEvent('filechooser')`, then `chooser.setFiles()` | Register before the click |
| Download | `page.waitForEvent('download')`, then `download.saveAs()` | Files are deleted when the context closes |

```ts
// Native <select>
const country = page.getByLabel('Country');
await country.selectOption('IN');                      // value or label
await country.selectOption({ label: 'India' });
await country.selectOption({ index: 2 });
await page.getByLabel('Tags').selectOption(['a', 'b']);

// Custom dropdown (divs)
await page.getByRole('button', { name: 'Choose size' }).click();
await page.getByRole('option', { name: 'Large' }).click();

// Checkbox and radio
await page.getByLabel('I agree').check();
await page.getByLabel('I agree').uncheck();
await page.getByLabel('Express').setChecked(true);

// Upload: the file must exist
const fs = await import('fs');
fs.writeFileSync('a.pdf', 'demo');
const attachment = page.getByLabel('Attachment');
await attachment.setInputFiles('a.pdf');
await attachment.setInputFiles([]);                    // clear

const chooserPromise = page.waitForEvent('filechooser');
await page.getByRole('button', { name: 'Upload' }).click();
const chooser = await chooserPromise;
await chooser.setFiles('a.pdf');

// Download
const downloadPromise = page.waitForEvent('download');
await page.getByRole('link', { name: 'Export' }).click();
const download = await downloadPromise;
await download.saveAs(`out/${download.suggestedFilename()}`);
```

---

## 14. JavaScript in the Page

**Flow:** `page.evaluate(fn, arg)` → `function source and argument serialised` → `runs in the browser` → `result serialised back`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `page.evaluate(fn, arg)` | Run code, return a value | `Frame.evaluateExpression` | The function cannot see Node variables: pass them as `arg` |
| `page.evaluateHandle(fn)` | Keep a reference to a page object | `Frame.evaluateExpressionHandle` | Dispose it when done |
| `locator.evaluate(fn)` | Run with the element as the first argument | `ElementHandle.evaluateExpression` and related | Waits for the element |
| `locator.evaluateAll(fn)` | Run with all matches | `Frame.evalOnSelectorAll` | No waiting |
| `page.exposeFunction(name, fn)` | Let the page call Node | `Page.exposeBinding` | |

```ts
const key = 'cartId';
await page.evaluate(k => localStorage.setItem(k, 'c-7'), key);
const cartId = await page.evaluate(k => localStorage.getItem(k), key);

const handle = await page.evaluateHandle(() => document.body);
await handle.dispose();

const tag = await page.locator('#save').evaluate(el => el.tagName);
const names = await page.locator('#cart td:first-child')
  .evaluateAll(cells => cells.map(c => c.textContent));

// Let the page call Node
await page.exposeFunction('double', (n: number) => n * 2);
const four = await page.evaluate(() => (window as any).double(2));
```

---

## 15. Network and API

**Flow:** `page.route(pattern, handler)` → `browser pauses the request` → `handler decides` → `fulfill / continue / abort`

| Call | Does | Sends | Watch for |
|---|---|---|---|
| `page.route(url, handler)` | Intercept for one page | `Page.setNetworkInterceptionPatterns` | Register before navigating |
| `context.route(url, handler)` | Intercept for all pages | `BrowserContext.setNetworkInterceptionPatterns` | Page routes take priority |
| `route.fulfill({ status, json })` | Return a mock | `Route.fulfill` | |
| `route.continue({ headers })` | Send, optionally changed | `Route.continue` | Skips other handlers |
| `route.fallback()` | Pass to the next handler | `(client side)` | |
| `route.fetch()` | Call the real server, then modify | `APIRequestContext.fetch` | |
| `route.abort()` | Fail the request | `Route.abort` | Block ads or analytics |
| `page.routeFromHAR(file)` | Replay recorded traffic | `(client side, HAR reading in server)` | `update: true` records |
| `page.routeWebSocket(url, handler)` | Mock WebSockets | `Page.setWebSocketInterceptionPatterns` | |
| `page.on('request' / 'response')` | Observe traffic | `event from server` | |
| `request.get/post/put/patch/delete` | HTTP from the test, no browser | `APIRequestContext.fetch` | `page.request` shares cookies with the context; the `request` fixture does not |

Service workers can swallow requests before `route` sees them: set `serviceWorkers: 'block'` in the context.

**Routes mock only the browser's traffic.** Calls made with `request` or `page.request` are not intercepted and reach the real server.

```ts
// Observe
page.on('request', r => console.log('>', r.method(), r.url()));
page.on('response', r => console.log('<', r.status(), r.url()));

// Modify a real response
await page.route('**/api/flights', async route => {
  const response = await route.fetch();
  const body = await response.json();
  body.flights = [];
  await route.fulfill({ response, json: body });
});

// Mock, change the request, block, pass on
await context.route('**/api/user', route => route.fulfill({ status: 200, json: { name: 'QA' } }));
await page.route('**/api/orders', route =>
  route.continue({ headers: { ...route.request().headers(), 'x-test': '1' } }));
await page.route('**/*.png', route => route.abort());
await page.route('**/api/**', route => route.fallback());   // newest route runs first

// Replay a HAR file (record one with update: true)
await page.routeFromHAR('traffic.har', { url: '**/replay/**', update: true });

// Mock a WebSocket
await page.routeWebSocket(/\/live$/, ws => ws.onMessage(() => ws.send('pong')));

await page.goto('/');

// HTTP without the browser
await expect(await request.get('/api/orders/42')).toBeOK();
const created = await request.post('/api/orders', { data: { sku: 'A1', qty: 1 } });
await expect(created).toBeOK();
await request.put('/api/orders/42', { data: { qty: 2 } });
await request.patch('/api/orders/42', { data: { qty: 3 } });
await request.delete('/api/orders/42');
```

`request.newContext()` builds an API client with its own base URL and headers, for another service or another user. Dispose it when done.

```ts
import { test, expect, request as playwrightRequest } from '@playwright/test';

test('order through the admin API', async () => {
  const api = await playwrightRequest.newContext({
    baseURL: process.env.API_URL,
    extraHTTPHeaders: { Authorization: `Bearer ${process.env.API_TOKEN}` },
  });
  await expect(await api.get('/api/orders/42')).toBeOK();
  await api.dispose();
});
```

---

## 16. Screenshots, Video, Trace and PDF

| Call / setting | Does | Watch for |
|---|---|---|
| `page.screenshot({ path, fullPage })` | Page image | `mask: [locator]` hides changing or private data |
| `locator.screenshot()` | One element | |
| `use: { screenshot: 'only-on-failure' }` | Automatic evidence | |
| `use: { video: 'retain-on-failure' }` | Video per test | Written when the context closes |
| `use: { trace: 'on-first-retry' }` | Trace: actions, DOM snapshots, network, console | The main debugging tool; `retain-on-failure` if retries are 0 |
| `context.tracing.start()` / `stop({ path })` | Manual trace (outside the runner) | |
| `npx playwright show-trace trace.zip` | Open a trace | Traces can hold tokens and personal data |
| `page.pdf({ path })` | Print to PDF | Chromium only |
| `page.consoleMessages()` / `pageErrors()` / `requests()` | Recent activity | Keeps only recent entries (about 200 console messages); use `page.on(…)` to collect everything |
| `testInfo.attach(name, { body, contentType })` | Add a file to the report | |

```ts
await page.screenshot({ path: 'out/page.png', fullPage: true, mask: [page.getByTestId('total')] });
await page.locator('#save').screenshot({ path: 'out/button.png' });
await page.pdf({ path: 'out/page.pdf' });              // Chromium only

console.log((await page.consoleMessages()).map(m => m.text()));
console.log(await page.pageErrors());
console.log((await page.requests()).map(r => r.url()));

await testInfo.attach('state', { body: await page.content(), contentType: 'text/html' });
```

```ts
// playwright.config.ts: automatic evidence
import { defineConfig } from '@playwright/test';

export default defineConfig({
  retries: 1,
  use: {
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    trace: 'on-first-retry',
  },
});
```

```ts
// Manual trace, outside the runner (the runner manages tracing itself)
import { chromium } from '@playwright/test';

const browser = await chromium.launch();
const context = await browser.newContext();
await context.tracing.start({ screenshots: true, snapshots: true });
const page = await context.newPage();
await page.goto('https://example.com');
await context.tracing.stop({ path: 'out/trace.zip' });   // npx playwright show-trace out/trace.zip
await browser.close();
```

---

## 17. Test Runner

**Flow:** `load config` → `collect tests` → `start workers` → `set up fixtures` → `test` → `tear down` → `reporters`

| Call | Does | Watch for |
|---|---|---|
| `test(title, { tag, annotation }, fn)` | Declare a test | |
| `test.describe()` / `describe.configure({ mode })` | Group; `parallel` or `serial` | `serial` couples tests together |
| `test.step(title, fn)` | Named step in report and trace | |
| `beforeEach` / `afterEach` | Per test | Fixtures are usually cleaner |
| `beforeAll` / `afterAll` | Once **per worker** per file | Runs again after a worker restarts |
| `test.extend({ name: async ({}, use) => {} })` | Custom fixtures | Code after `use` is teardown |
| `test.use({ locale, storageState })` | Override options for a file or block | |
| `test.skip()` / `fixme()` / `fail()` / `slow()` / `only()` | Control | `forbidOnly` in CI |

| Built-in fixture | Scope | Gives |
|---|---|---|
| `page` | Test | A new page in `context` |
| `context` | Test | A new isolated context |
| `browser` | Worker | Shared browser |
| `browserName` | Worker | `chromium`, `firefox` or `webkit` |
| `request` | Test | API request context |

| Command | Does |
|---|---|
| `npx playwright test` | Run everything |
| `npx playwright test login.spec.ts:12` | One test by line |
| `-g "checkout"` / `--grep @smoke` | Filter by title or tag |
| `--project=webkit` | One project |
| `--workers=4` / `--shard=1/3` | Parallelism |
| `--retries=1` / `--repeat-each=20` | Flake handling and hunting |
| `--last-failed` / `--only-changed` | Faster feedback |
| `--headed` / `--debug` / `--ui` | Watch and debug |
| `npx playwright codegen <url>` | Record actions and locators |
| `npx playwright show-report` | HTML report |
| `npx playwright install --with-deps` | Browsers and OS packages |

```ts
import { test as base, expect, type Page } from '@playwright/test';

class LoginPage {
  constructor(private readonly page: Page) {}
  async login(user: string, password: string) {
    await this.page.goto('/login');
    await this.page.getByLabel('Email').fill(user);
    await this.page.getByLabel('Password').fill(password);
    await this.page.getByRole('button', { name: 'Sign in' }).click();
  }
}

export const test = base.extend<{ loginPage: LoginPage }>({
  loginPage: async ({ page }, use) => {
    await use(new LoginPage(page));
  },
});

test('user can sign in', { tag: '@smoke' }, async ({ loginPage, page }) => {
  await loginPage.login('qa@example.com', process.env.QA_PASSWORD ?? '');
  await expect(page).toHaveURL(/dashboard/);
});
```

```ts
import { test, expect } from '@playwright/test';

test.describe('cart', () => {
  test.describe.configure({ mode: 'parallel' });
  test.use({ locale: 'en-GB' });

  test.beforeAll(async () => { /* once per worker */ });
  test.beforeEach(async ({ page }) => { await page.goto('/'); });
  test.afterEach(async ({ page }, testInfo) => { console.log(testInfo.title, testInfo.status); });
  test.afterAll(async () => { /* once per worker */ });

  test('total is shown', { tag: '@smoke', annotation: { type: 'issue', description: 'ABC-1' } },
    async ({ page, context, browser, browserName, request }) => {
      await test.step('check total', async () => {
        await expect(page.getByTestId('total')).toHaveText('$120.00');
      });
    });

  test.skip('not on this environment', async () => {});
  test.fixme('broken, to be fixed', async () => {});
  test('known bug', async () => { test.fail(); expect(1).toBe(2); });
  test('long flow', async () => { test.slow(); });
  // test.only('debug this one', async () => {});        // forbidOnly in CI
});
```

### Data-driven tests

```ts
import { test, expect } from '@playwright/test';

for (const { sku, price } of [{ sku: 'imac', price: '$100.00' }, { sku: 'mouse', price: '$20.00' }]) {
  test(`price of ${sku}`, async ({ page }) => {          // titles must be unique
    await page.goto(`/item/${sku}`);
    await expect(page.getByTestId('price')).toHaveText(price);
  });
}
```

### Parallel-safe data

Tests that share one account or record collide once they run in parallel. Give each worker its own with a worker-scoped fixture. `parallelIndex` runs from 0 to `workers - 1` and stays the same when a worker is restarted.

```ts
import { test as base, expect } from '@playwright/test';

export const test = base.extend<{}, { account: { email: string } }>({
  account: [async ({}, use, workerInfo) => {
    const account = { email: `qa+${workerInfo.parallelIndex}@example.com` };
    // create the account through your API here
    await use(account);
    // and delete it here
  }, { scope: 'worker' }],
});
```

Sharded machines each count from 0, so add the shard number to the name if they share a backend.

### Combining fixtures

```ts
import { mergeTests, mergeExpects } from '@playwright/test';
import { test as apiTest, expect as apiExpect } from './api-fixtures';
import { test as pageTest, expect as pageExpect } from './page-fixtures';

export const test = mergeTests(apiTest, pageTest);
export const expect = mergeExpects(apiExpect, pageExpect);
```

### Locks and retries

| Setting | Does | Watch for |
|---|---|---|
| `test(title, { lock: 'user-settings' }, fn)` | Tests sharing a lock name never run at the same time | Also on `describe`; `'-exclusive-'` runs a test alone |
| `retryStrategy: 'isolated'` | Retries run last, one at a time in one worker | Also `'immediate'` (default) and `'deferred'` |
| `--fail-on-flaky-tests` | A pass-on-retry fails the run | Good for a release gate |

```ts
test('change the shop currency', { lock: 'shop-settings' }, async ({ page }) => {
  await page.goto('/settings');
});
```

---

## 18. Configuration, Projects and CI

**Flow:** `playwright.config.ts` → `webServer starts` → `setup project` → `browser projects` → `reporters`

```ts
// playwright.config.ts
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  fullyParallel: true,                        // tests inside a file run in parallel too
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,            // one retry marks a flaky test; more hides it
  workers: process.env.CI ? 4 : undefined,
  reporter: process.env.CI ? [['blob'], ['junit', { outputFile: 'results.xml' }]] : [['html']],
  use: {
    baseURL: process.env.BASE_URL ?? 'http://localhost:3000',   // makes goto('/') work
    testIdAttribute: 'data-testid',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  },
  projects: [
    { name: 'setup', testMatch: /auth\.setup\.ts/ },
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'], storageState: '.auth/user.json' },
      dependencies: ['setup'],                // runs first
    },
    {
      name: 'firefox',
      use: { ...devices['Desktop Firefox'], storageState: '.auth/user.json' },
      dependencies: ['setup'],
    },
  ],
  webServer: {                                // start the app for the run
    command: 'npm run start',
    url: 'http://localhost:3000',
    reuseExistingServer: !process.env.CI,
    timeout: 120_000,
  },
});
```

| Setting | Does | Watch for |
|---|---|---|
| `baseURL` | Prefix for relative URLs in `goto`, `request` and `toHaveURL` | |
| `projects` | Same tests with different browsers, devices or environments | `--project` picks one |
| `dependencies` / `teardown` | Projects that run before or after | Shown in the report, with traces, unlike `globalSetup` |
| `webServer` | Start the app and wait for its URL | Not needed against a deployed environment |
| `fullyParallel` | Parallel within a file | Needs independent tests |
| `use` | Default fixture options | Override per file with `test.use()` |

### Sign in once

```ts
// tests/auth.setup.ts
import { test as setup, expect } from '@playwright/test';

setup('authenticate', async ({ page }) => {
  await page.goto('/login');
  await page.getByLabel('Email').fill(process.env.TEST_USER!);
  await page.getByLabel('Password').fill(process.env.TEST_PASSWORD!);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(page).toHaveURL(/dashboard/);              // wait before saving
  await page.context().storageState({ path: '.auth/user.json' });
});
```

Add `.auth/` to `.gitignore`: it holds live session tokens. A test of the login page itself starts clean with `test.use({ storageState: { cookies: [], origins: [] } })`. For API sign-in and one account per worker, see [SDET Automation Reference](SDET_Automation_Reference.md#214-authentication-state-and-fixtures-in-depth).

### CI with sharding and Docker

```yaml
# .github/workflows/e2e.yml
name: e2e
on: [pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15                       # hard limit; aim for 10 on a pull request
    container: mcr.microsoft.com/playwright:v1.66.1-noble   # match your @playwright/test version
    strategy:
      fail-fast: false
      matrix:
        shard: [1, 2, 3, 4]
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with: { node-version: 22 }
      - run: npm ci
      - run: npx playwright test --shard=${{ matrix.shard }}/4
        env:
          HOME: /root                                       # Firefox needs this inside the container
          TEST_USER: ${{ secrets.TEST_USER }}
          TEST_PASSWORD: ${{ secrets.TEST_PASSWORD }}
      - uses: actions/upload-artifact@v7
        if: ${{ !cancelled() }}
        with:
          name: blob-report-${{ matrix.shard }}
          path: blob-report
  report:
    needs: test
    if: ${{ !cancelled() }}
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with: { node-version: 22 }
      - run: npm ci
      - uses: actions/download-artifact@v8
        with: { path: all-blob-reports, pattern: blob-report-*, merge-multiple: true }
      - run: npx playwright merge-reports --reporter html all-blob-reports
      - uses: actions/upload-artifact@v7
        with: { name: html-report, path: playwright-report }
```

More on reports and caching: [TypeScript Reference](TypeScript_Reference.md#11-ci-sharding-merging-reports-caching).

---

## 19. Debugging

**Flow:** `read the error and call log` → `open the trace` → `reproduce with --debug or --ui` → `fix the locator, wait or data`

| Tool | Command | Use it for |
|---|---|---|
| Inspector | `npx playwright test login.spec.ts --debug` | Step through, try locators live |
| Pause | `await page.pause()` | Stop at one point; needs `--headed` |
| UI mode | `npx playwright test --ui` | Watch mode with a timeline of every step |
| Env var | `PWDEBUG=1` | Same as `--debug`, for scripts outside the runner |
| Protocol log | `DEBUG=pw:api npx playwright test` | Every call and its retries, in the terminal |
| Trace viewer | `npx playwright show-trace trace.zip` | A failure that happened on CI |
| Trace in terminal | `npx playwright trace open trace.zip`, then `trace actions`, `trace errors` | Headless machines and AI agents |

```ts
await page.goto('/');
await page.pause();                                    // remove before committing
await page.getByRole('button', { name: 'Save' }).highlight();   // outline what a locator matches
```

**Reading a trace:** start at the red action. The **Call** tab shows the locator and the call log, **Before / After** snapshots show the page at that moment, and **Network** and **Console** show what failed around it. The snapshot is live DOM, so you can test a new locator against it.

---

## 20. AI Tooling

| Command | Does | Watch for |
|---|---|---|
| `npx playwright mcp` | MCP server: an agent drives a browser through accessibility snapshots | The agent can do anything the signed-in user can: use test accounts |
| `npx playwright init-agents --loop=claude` | Adds planner, generator and healer agent definitions to the repo | Also `codex`, `copilot`, `opencode`, `vscode` |
| `locator.ariaSnapshot()` | Compact page description to give a model | |
| `npx playwright codegen <url>` | Records actions and locators (no AI) | A starting point, not a finished test |

Review generated tests and "healed" locators like any other change: a healed locator can make a test pass against a real defect.

---

## 21. End-to-end Example

Page object, fixture, API set-up and UI check together. It relies on `baseURL` from [section 18](#18-configuration-projects-and-ci).

```ts
// tests/fixtures.ts
import { test as base, expect, type Page } from '@playwright/test';

export class OrdersPage {
  constructor(private readonly page: Page) {}
  async open() { await this.page.goto('/orders'); }
  row(id: string) { return this.page.getByRole('row').filter({ hasText: id }); }
  async cancel(id: string) {
    await this.row(id).getByRole('button', { name: 'Cancel' }).click();
  }
}

type Fixtures = { ordersPage: OrdersPage; orderId: string };

export const test = base.extend<Fixtures>({
  ordersPage: async ({ page }, use) => {
    await use(new OrdersPage(page));
  },
  orderId: async ({ request }, use) => {
    const res = await request.post('/api/orders', { data: { sku: 'A1', qty: 1 } });
    await expect(res).toBeOK();
    const { id } = await res.json();
    await use(String(id));
    await request.delete(`/api/orders/${id}`);           // runs even when the test fails
  },
});
export { expect };
```

```ts
// tests/orders.spec.ts
import { test, expect } from './fixtures';

test('user can cancel an order', { tag: '@smoke' }, async ({ ordersPage, orderId }) => {
  await ordersPage.open();
  await expect(ordersPage.row(orderId)).toContainText('New');
  await ordersPage.cancel(orderId);
  await expect(ordersPage.row(orderId)).toContainText('Cancelled');
});
```

- The test creates its own data, so it is safe in parallel.
- The API does the set-up; the UI is used only for what is under test.
- Locators live in the page object; assertions stay in the test.

---

## 22. Errors You Will Meet

| Error text | Usual cause | Fix |
|---|---|---|
| `TimeoutError: locator.click: Timeout … exceeded` | Element never became actionable | Read the call log: it names the failing check |
| `strict mode violation: … resolved to N elements` | Ambiguous locator | Narrow with role, name or `filter` |
| `… intercepts pointer events` | Overlay, spinner, sticky header | Wait for it to go, or use `addLocatorHandler` |
| `element was detached from the DOM, retrying` | Page re-rendered (log line, retried for you) | Only matters if it never settles |
| `Target page, context or browser has been closed` | Page closed early, or a missing `await` | Check every promise is awaited |
| `Execution context was destroyed` | `evaluate` during a navigation | Wait for the URL or element first |
| `Test timeout of 30000ms exceeded` | Slow test or a wait that never ends | Open the trace; `test.slow()` only if it is truly slow |
| `net::ERR_…` from `goto` | Server, DNS or certificate problem | `ignoreHTTPSErrors: true` on test environments only |
| `Executable doesn't exist at …` | Browsers not installed for this version | `npx playwright install` |

**Common causes of flakiness:** missing `await`; one-time checks (`isVisible`, `count`) used as assertions; `waitForEvent` registered after the click; shared accounts or data across parallel workers; `waitForTimeout`.

```ts
// Each line provokes the error and checks its text
await expect(page.locator('#missing').click({ timeout: 1000 }))
  .rejects.toThrow(/Timeout 1000ms exceeded/);

await expect(page.getByRole('button').click())
  .rejects.toThrow(/strict mode violation/);

await page.getByRole('button', { name: 'Show overlay' }).click();
await expect(page.locator('#save').click({ timeout: 500 }))
  .rejects.toThrow(/intercepts pointer events/);

const other = await context.newPage();
await other.close();
await expect(other.title()).rejects.toThrow(/has been closed/);

await expect(page.goto('http://localhost:1/')).rejects.toThrow(/net::ERR_/);
```

---

## 23. Selenium to Playwright

| Selenium | Playwright |
|---|---|
| `new ChromeDriver()` | `chromium.launch()` then `newContext()` and `newPage()` |
| `driver.get(url)` | `page.goto(url)` |
| `driver.quit()` | `browser.close()` |
| `findElement(By.…)` | `page.getByRole(…)` / `page.locator(…)` |
| `findElements(…)` | `locator.all()` / `count()` |
| `sendKeys()` | `fill()` or `pressSequentially()` |
| `getText()` | `innerText()`, or assert with `toHaveText()` |
| `WebDriverWait` + `ExpectedConditions` | Auto-waiting and web-first assertions |
| `implicitlyWait` | No equivalent needed |
| `switchTo().frame()` | `frameLocator()` |
| `switchTo().window()` | Hold the `Page` from `waitForEvent('popup')` |
| `switchTo().alert()` | `page.on('dialog')` |
| `Actions` | `hover()`, `dragTo()`, `keyboard`, `mouse` |
| `Select` | `selectOption()` |
| `executeScript` | `evaluate()` |
| `TakesScreenshot` | `page.screenshot()` |
| Grid | Sharding and workers; `connect()` or `PW_TEST_CONNECT_WS_ENDPOINT` for remote browsers |

---

## 24. High-level Design (HLD)

### 24.1 System context

```mermaid
flowchart LR
    Dev["SDET writes specs"] --> Runner["Playwright Test runner"]
    CI["CI pipeline"] --> Runner
    Runner --> Lib["playwright-core"]
    Lib --> CR["Chromium"]
    Lib --> FF["Firefox (patched build)"]
    Lib --> WK["WebKit (patched build)"]
    CR --> AUT["Application under test"]
    FF --> AUT
    WK --> AUT
    Runner --> Rep["Reports, traces, videos"]
```

### 24.2 Library layers

Client and server live in one repository. In Node.js they run in the **same process** and exchange messages in memory. The Python, Java and .NET libraries drive the same server running as a separate Node.js process.

```mermaid
flowchart TD
    Test["Test code"] --> Client["Client API: Page, Locator, BrowserContext"]
    Client --> Conn["Connection: message with id, guid, method, params"]
    Conn --> DC["DispatcherConnection"]
    DC --> Disp["Dispatchers: PageDispatcher, FrameDispatcher ..."]
    Disp --> Core["Server objects: Browser, BrowserContext, Page, Frame"]
    Core --> Del["PageDelegate: CRPage, FFPage, WKPage"]
    Core --> Inj["InjectedScript running inside the page"]
    Del --> Br["Browser process"]
    Inj --> Br
```

### 24.3 Local and remote deployment

```mermaid
flowchart LR
    subgraph Local["Local run"]
        T1["Worker: client and server"] -->|"pipe"| B1["Browser"]
    end
    subgraph Remote["Remote run"]
        T2["Worker: client"] -->|"WebSocket, Playwright protocol"| S["Browser server (run-server)"]
        S -->|"pipe"| B2["Browser"]
    end
    subgraph Attach["Attach to Chromium"]
        T3["Worker: client and server"] -->|"CDP over WebSocket"| B3["Running Chromium"]
    end
```

| Browser | Protocol | Launched with |
|---|---|---|
| Chromium | Chrome DevTools Protocol (CDP) | `--remote-debugging-pipe` |
| Firefox | Juggler (Playwright's own) | `-juggler-pipe` |
| WebKit | WebKit inspector protocol | `--inspector-pipe` |

### 24.4 Test runner processes

```mermaid
flowchart TD
    CLI["npx playwright test"] --> Cfg["Load playwright.config.ts"]
    Cfg --> Run["Runner process: collect tests, build test groups"]
    Run --> Disp["Dispatcher: hand groups to workers"]
    Disp --> W1["Worker 1: own Node process and browser"]
    Disp --> W2["Worker 2: own Node process and browser"]
    W1 --> Res["Results"]
    W2 --> Res
    Res --> Rep["Reporters: list, html, junit, blob"]
```

A worker is restarted after a test failure, so later tests start clean. Sharding splits the test groups across machines; `blob` reports are merged with `npx playwright merge-reports`.

---

## 25. Low-level Design (LLD)

### 25.1 Public object model

```mermaid
classDiagram
    class Playwright {
        +BrowserType chromium
        +BrowserType firefox
        +BrowserType webkit
    }
    class BrowserType {
        +launch() Browser
        +connect() Browser
        +connectOverCDP() Browser
        +launchPersistentContext() BrowserContext
    }
    class Browser {
        +newContext() BrowserContext
        +contexts() BrowserContext[]
        +close()
    }
    class BrowserContext {
        +Tracing tracing
        +APIRequestContext request
        +newPage() Page
        +addCookies()
        +route()
        +storageState()
    }
    class Page {
        +Keyboard keyboard
        +Mouse mouse
        +Touchscreen touchscreen
        +mainFrame() Frame
        +goto()
        +locator() Locator
    }
    class Frame {
        +locator() Locator
        +frameLocator() FrameLocator
        +childFrames() Frame[]
    }
    class Locator {
        +filter() Locator
        +click()
        +fill()
    }
    class FrameLocator {
        +locator() Locator
    }
    Playwright "1" --> "3" BrowserType
    BrowserType --> Browser : creates
    Browser "1" *-- "many" BrowserContext
    BrowserContext "1" *-- "many" Page
    Page "1" *-- "many" Frame
    Frame --> Locator : creates
    Frame --> FrameLocator : creates
    Page --> Locator : delegates to mainFrame
```

### 25.2 Client, dispatcher and server classes

```mermaid
classDiagram
    class ChannelOwner {
        <<abstract>>
        +_guid
        +_channel
        +_connection
    }
    class Connection {
        +Map _objects
        +sendMessageToServer()
        +dispatch()
    }
    class DispatcherConnection {
        +dispatch()
    }
    class Dispatcher {
        +_object
        +_dispatchEvent()
    }
    class SdkObject {
        +guid
        +attribution
        +instrumentation
    }
    class PageDelegate {
        <<interface>>
        +rawMouse
        +rawKeyboard
        +reload()
        +goBack()
    }
    class CRPage
    class FFPage
    class WKPage
    ChannelOwner <|-- ClientPage
    ChannelOwner <|-- ClientFrame
    ClientPage --> Connection : channel calls
    Connection --> DispatcherConnection : JSON messages
    DispatcherConnection --> Dispatcher : by guid
    Dispatcher <|-- PageDispatcher
    Dispatcher <|-- FrameDispatcher
    PageDispatcher --> ServerPage
    FrameDispatcher --> ServerFrame
    SdkObject <|-- ServerPage
    SdkObject <|-- ServerFrame
    ServerPage --> PageDelegate
    PageDelegate <|.. CRPage
    PageDelegate <|.. FFPage
    PageDelegate <|.. WKPage
```

`ClientPage` and `ServerPage` stand for the two classes both named `Page`, one under `client/` and one under `server/`; the same applies to `Frame`.

### 25.3 Sequence: launch, context, page

```mermaid
sequenceDiagram
    participant T as Test
    participant C as Client objects
    participant S as Server
    participant B as Browser
    T->>C: chromium.launch()
    C->>S: BrowserType.launch
    S->>B: start process, open pipe
    S-->>C: create Browser object (guid)
    T->>C: browser.newContext()
    C->>S: Browser.newContext
    S->>B: create isolated context
    S-->>C: create BrowserContext object
    T->>C: context.newPage()
    C->>S: BrowserContext.newPage
    S->>B: open target
    B-->>S: page attached
    S-->>C: create Page and main Frame objects
    C-->>T: page
```

### 25.4 Sequence: locator.click()

```mermaid
sequenceDiagram
    participant T as Test
    participant L as Locator (client)
    participant F as Frame (server)
    participant I as InjectedScript (in page)
    participant B as Browser
    T->>L: getByRole('button').click()
    L->>F: Frame.click(selector, strict)
    loop until done or timeout
        F->>F: action pre-checks (navigation, locator handlers)
        F->>I: resolve selector
        I-->>F: element (or none, or too many)
        F->>I: check visible, enabled, stable, not inert
        I-->>F: ok, or the missing state
        F->>B: scroll into view, get click point
        F->>I: install hit-target interceptor
        F->>B: mouse move, down, up
        I-->>F: hit the target, or something intercepted
    end
    F->>F: wait for any started navigation to commit
    F-->>L: done
    L-->>T: resolved promise
```

### 25.5 Auto-wait retry loop

```mermaid
flowchart TD
    A["Action called"] --> B{"Selector resolves?"}
    B -- "no" --> W["Back off and retry"]
    B -- "several, strict" --> X["Throw strict mode violation"]
    B -- "one" --> C{"Visible, enabled, stable, not inert?"}
    C -- "no" --> W
    C -- "yes" --> D["Scroll into view, pick point"]
    D --> E{"Point hits the element?"}
    E -- "no" --> W
    E -- "yes" --> F["Send real input"]
    F --> G["Done"]
    W --> H{"Timeout reached?"}
    H -- "no" --> B
    H -- "yes" --> I["TimeoutError with call log"]
```

| Behaviour | Value in `server/frames.ts` and `server/dom.ts` |
|---|---|
| Back-off while waiting for the element | 20, 50, 100, 100, then 500 ms |
| Back-off between action retries | 0, 20, 100, 100, then 500 ms |
| Scroll alignment on retries | default, end, centre, start (to get out from under sticky elements) |
| Stable | same bounding box for consecutive animation frames |

### 25.6 The client-server protocol

Each client object is a `ChannelOwner` with a `guid`. `_channel` is a JavaScript `Proxy`: calling `this._channel.click(params)` validates the parameters and sends `{ id, guid, method, params }`. The server finds the dispatcher by `guid`, runs the method with a `Progress` object (which carries the timeout and the call log), and replies with the same `id`. The server also **pushes** messages: object creation (`__create__`), disposal (`__dispose__`) and events such as `dialog` or `download`. The method lists are defined in `packages/protocol/spec/*.yml`.

### 25.7 How a selector is resolved

```mermaid
flowchart LR
    A["getByRole / getByText / locator()"] --> B["Selector string, e.g. internal:role=..."]
    B --> C["FrameSelectors (server): walk frames"]
    C --> D["InjectedScript: parse the chain"]
    D --> E["Engine per part: css, xpath, role, text, testid, nth"]
    E --> F["Matching elements"]
    F --> G{"Strict and more than one?"}
    G -- "yes" --> H["Error listing the matches"]
    G -- "no" --> I["Element handle"]
```

`locator.toString()` shows the chain, and `npx playwright test --debug` lets you try locators live.

### 25.8 expect() loop

```mermaid
flowchart TD
    A["await expect(locator).toHaveText(x)"] --> B["Frame.expect sent once"]
    B --> C["Server: one immediate check"]
    C -- "matches" --> P["Pass"]
    C -- "no match" --> D["Back off"]
    D --> E["Check again in page"]
    E -- "matches" --> P
    E -- "no match, time left" --> D
    E -- "timeout" --> F["Fail with expected, received, call log"]
```

The retry happens on the server, so an assertion is one round trip from the test.

### 25.9 Test and fixture lifecycle

```mermaid
flowchart TD
    A["Worker starts"] --> B["Worker fixtures: browser"]
    B --> C["beforeAll"]
    C --> D["Test fixtures: context, page, custom"]
    D --> E["beforeEach"]
    E --> F["Test body"]
    F --> G["afterEach"]
    G --> H["Tear down test fixtures, reverse order"]
    H --> I{"More tests?"}
    I -- "yes" --> D
    I -- "no" --> J["afterAll"]
    J --> K["Tear down worker fixtures"]
    H -- "test failed" --> R["afterAll, tear down worker fixtures, stop the worker"]
    R --> N["New worker for the retry or the remaining tests"]
    N --> B
```

A failure ends the worker, so `beforeAll` and `afterAll` can run more than once in a run. Fixtures are **lazy**: only those a test (or its hooks) asks for are set up, unless declared with `auto: true`.

### 25.10 Class reference (paths under packages/)

| Class | File | Role |
|---|---|---|
| `Connection` | `playwright-core/src/client/connection.ts` | Client end of the protocol; object registry by guid |
| `ChannelOwner` | `playwright-core/src/client/channelOwner.ts` | Base of every client object |
| `Page`, `Frame`, `Locator` (client) | `playwright-core/src/client/page.ts`, `frame.ts`, `locator.ts` | Public API |
| `DispatcherConnection`, `Dispatcher` | `playwright-core/src/server/dispatchers/dispatcher.ts` | Server end of the protocol |
| `FrameDispatcher` | `playwright-core/src/server/dispatchers/frameDispatcher.ts` | Routes frame messages |
| `SdkObject` | `playwright-core/src/server/instrumentation.ts` | Base server object; instrumentation hooks used by tracing |
| `Frame`, `FrameManager` | `playwright-core/src/server/frames.ts` | Retry loops, navigation, `expect` |
| `ElementHandle` | `playwright-core/src/server/dom.ts` | Actionability checks and input |
| `FrameSelectors` | `playwright-core/src/server/frameSelectors.ts` | Selector resolution across frames |
| `ProgressController` | `playwright-core/src/server/progress.ts` | Timeout, cancellation and call log |
| `PageDelegate` | `playwright-core/src/server/page.ts` | Per-browser interface |
| `CRPage`, `FFPage`, `WKPage` | `playwright-core/src/server/chromium/crPage.ts`, `firefox/ffPage.ts`, `webkit/wkPage.ts` | Browser implementations |
| `InjectedScript` | `injected/src/injectedScript.ts` | Selector engines and element state inside the page |
| Runner `Dispatcher` | `playwright/src/runner/dispatcher.ts` | Assigns test groups to workers |
| `WorkerMain` | `playwright/src/worker/workerMain.ts` | Runs tests in a worker |
| `FixtureRunner` | `playwright/src/worker/fixtureRunner.ts` | Fixture set-up and tear-down order |
