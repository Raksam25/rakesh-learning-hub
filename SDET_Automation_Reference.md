# SDET Automation Reference

> Tool-level automation topics. **Work in progress:** Selenium is written; the later sections were moved from [SDET_Java_Reference.md](SDET_Java_Reference.md) §12 and will be expanded to cover API testing, SQL, BDD, JMeter, CI/CD, Playwright and AI in testing, so every question in [SDET_Interview_Questions.md](SDET_Interview_Questions.md) has an answer here.

## Table of Contents
1. [Selenium WebDriver (Java)](#1-selenium-webdriver-java)
2. [BDD with Cucumber / Gherkin](#2-bdd-with-cucumber--gherkin)
3. [API Testing — REST Assured](#3-api-testing--rest-assured)
4. [CI/CD Integration](#4-cicd-integration)
5. [Cloud & Grid Testing](#5-cloud--grid-testing)
6. [Performance & Load Testing Basics](#6-performance--load-testing-basics)

---

## 1. Selenium WebDriver (Java)

> Selenium 4 with Java and TestNG. Answers the Selenium questions in
> [SDET_Interview_Questions.md](SDET_Interview_Questions.md) (Easy 1.10, Hard 2.8, Medium coding, Hardest 3.6 and the
> Selenium design questions). Framework-wide concerns such as `ThreadLocal` driver
> isolation are explained once in [SDET_Java_Reference.md](SDET_Java_Reference.md) §2 and §8.

### 1.1 What Selenium Is, and What Changed in Selenium 4

| Component | Purpose |
|---|---|
| **Selenium WebDriver** | The API that drives a real browser through a browser driver (ChromeDriver, GeckoDriver, EdgeDriver). This is what test code uses. |
| **Selenium Grid** | Runs tests on remote machines/browsers in parallel. Grid 4 has Router, Distributor, Session Map, Node and Event Bus, and can run standalone, hub-and-node or fully distributed. |
| **Selenium IDE** | Browser extension to record and replay tests. Useful for prototyping, not for maintainable suites. |

| Selenium 3 | Selenium 4 |
|---|---|
| JSON Wire Protocol with a W3C-compat layer | Native **W3C WebDriver** protocol |
| Driver binaries managed by hand or with WebDriverManager | **Selenium Manager** (from 4.6) finds or downloads the driver automatically |
| No relative locators | **Relative locators** (`above`, `below`, `toLeftOf`, `toRightOf`, `near`) |
| New tab/window via JavaScript | `driver.switchTo().newWindow(WindowType.TAB)` |
| Element screenshots through workarounds | `element.getScreenshotAs(...)`; `getRect()` |
| No DevTools access | Chrome DevTools Protocol / BiDi: network interception, console logs, geolocation |
| Old standalone hub/node Grid | Redesigned Grid 4 with Docker support and observability |

### 1.2 Driver Lifecycle and Navigation

```java
ChromeOptions options = new ChromeOptions();
options.addArguments("--headless=new", "--window-size=1920,1080");
WebDriver driver = new ChromeDriver(options);   // Selenium Manager resolves the driver binary
```

| Pair | Difference |
|---|---|
| `driver.get(url)` vs `driver.navigate().to(url)` | Same effect; `get` waits for the page load. `navigate()` adds `back()`, `forward()`, `refresh()` and keeps history, so use it when you need those. |
| `driver.close()` vs `driver.quit()` | `close()` closes the **current window** only. `quit()` closes **all windows and ends the session**, killing the driver process. Always call `quit()` in teardown, or the driver processes leak. |
| `findElement` vs `findElements` | `findElement` returns the first match or throws `NoSuchElementException`. `findElements` returns a list that is **empty, never an exception**, which is the right tool for "is it absent?" checks. |

**Responsive testing:** run the same test at several sizes with `driver.manage().window().setSize(new Dimension(w, h))` or the `--window-size` option, or use Chrome device emulation (`options.setExperimentalOption("mobileEmulation", Map.of("deviceName", "Pixel 7"))`). Parameterise the sizes with a `@DataProvider`.

### 1.3 Locators

| Locator | Notes |
|---|---|
| `id` | Fastest and most stable **when it is static and unique**. Prefer it. |
| `name`, `className`, `tagName` | `className` accepts one class only; compound classes need CSS. |
| `linkText`, `partialLinkText` | Anchors only; breaks with copy or i18n changes. |
| `cssSelector` | Fast, readable, supports attribute and structural matching. |
| `xpath` | Most powerful (text matching, parent/sibling axes) but slower and more brittle. |

**Absolute vs relative XPath.** Absolute starts at the root (`/html/body/div[2]/form/input`) and breaks when anything above the element changes. Relative starts anywhere (`//input[@id='email']`) and is the standard choice.

```java
By.cssSelector("input[data-testid='email']");
By.cssSelector("div.card > h2.title");                    // child
By.cssSelector("a[href^='/product'], a[href$='.pdf']");   // starts-with / ends-with
By.xpath("//button[normalize-space()='Add to Cart']");    // by visible text
By.xpath("//td[text()='Alice']/following-sibling::td/button");   // axes
By.xpath("//input[contains(@id,'user')]");                // dynamic partial id
```

**Relative locators (Selenium 4):**

```java
import static org.openqa.selenium.support.locators.RelativeLocator.with;
WebElement pwd = driver.findElement(with(By.tagName("input")).below(By.id("username")));
```

**Locator strategy for dynamic ids** (ids change on every refresh): do not use the generated id. Use, in order of preference, a stable test attribute (`data-testid`, `data-qa`), a stable attribute fragment (`contains`, `starts-with`), visible text, or a structural/axis path from a stable ancestor. Ask developers to add test hooks; it is cheaper than a brittle locator.

### 1.4 Synchronization (Waits)

| Wait | Scope | Behaviour |
|---|---|---|
| **Implicit** | Global, all `findElement` | Polls the DOM for up to N seconds for presence only. |
| **Explicit** (`WebDriverWait`) | One condition | Polls until a condition is true or a timeout; supports visibility, clickability, text, URL, etc. |
| **Fluent** (`FluentWait`) | One condition | Explicit wait with **custom polling interval and ignored exceptions**. |

**Do not mix implicit and explicit waits.** The timeouts interact unpredictably (waits can multiply). Pick explicit waits, set implicit to 0, and never use `Thread.sleep`.

```java
WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(10));
WebElement btn = wait.until(ExpectedConditions.elementToBeClickable(By.id("checkout")));
wait.until(ExpectedConditions.invisibilityOfElementLocated(By.cssSelector(".spinner")));
wait.until(ExpectedConditions.alertIsPresent());
```

**FluentWait: wait for a table to finish loading** (no spinner, row count stable across two polls):

```java
public void waitForTableLoaded(By spinner, By rows) {
    AtomicInteger previous = new AtomicInteger(-1);
    new FluentWait<>(driver)
        .withTimeout(Duration.ofSeconds(20))
        .pollingEvery(Duration.ofMillis(500))
        .ignoring(NoSuchElementException.class, StaleElementReferenceException.class)
        .withMessage("Table did not stabilise")
        .until(d -> {
            if (!d.findElements(spinner).isEmpty()) return false;
            int count = d.findElements(rows).size();
            boolean stable = count > 0 && count == previous.get();
            previous.set(count);
            return stable;
        });
}
```

**AJAX and dynamic content:** wait for the *result*, not the request. Typical conditions are a spinner disappearing, a row count changing, text appearing (`textToBePresentInElementLocated`), or a custom condition (`jQuery.active == 0` through `JavascriptExecutor` where the app uses jQuery). For a **search-suggestion box**, type a prefix, wait for `visibilityOfAllElementsLocatedBy(suggestions)`, then click the entry whose text matches.

### 1.5 Element Interactions

**Dropdowns**

```java
Select s = new Select(driver.findElement(By.id("country")));   // native <select> only
s.selectByVisibleText("India");  s.selectByValue("IN");  s.selectByIndex(2);
```

A **custom dropdown** (div/ul built by a framework) is not a `<select>`. Click to open, wait for the options, then click the matching option element.

**Actions (mouse and keyboard)**

```java
Actions a = new Actions(driver);
a.moveToElement(menu).perform();                      // hover
a.doubleClick(el).perform();   a.contextClick(el).perform();   // double / right click
a.dragAndDrop(source, target).perform();
a.keyDown(Keys.CONTROL).click(item).keyUp(Keys.CONTROL).perform();   // multi-select
```

**Drag a price slider to a value** (work out the pixel offset from the track width):

```java
int min = 0, max = 1000, target = 400;
int trackWidth = track.getSize().getWidth();
int offset = (int) (trackWidth * ((double) (target - min) / (max - min))) - trackWidth / 2; // from handle centre
new Actions(driver).clickAndHold(handle).moveByOffset(offset, 0).release().perform();
// Prefer a deterministic route if the widget allows it: focus the handle and send Keys.ARROW_RIGHT n times.
```

**Alerts, frames and windows**

```java
Alert alert = wait.until(ExpectedConditions.alertIsPresent());
alert.getText();  alert.accept();  /* dismiss(), sendKeys() for prompts */

driver.switchTo().frame("payment");          // by name/id, index or WebElement
driver.findElement(By.id("card")).sendKeys("4111111111111111");
driver.switchTo().defaultContent();          // always switch back
// parentFrame() goes up one level for nested frames

String parent = driver.getWindowHandle();
for (String h : driver.getWindowHandles()) {
    if (!h.equals(parent)) { driver.switchTo().window(h); break; }
}
driver.switchTo().newWindow(WindowType.TAB);   // Selenium 4
```

Alerts are browser dialogs. HTML modal pop-ups are ordinary elements and need no `switchTo`.

**JavaScript and scrolling**

```java
JavascriptExecutor js = (JavascriptExecutor) driver;
js.executeScript("arguments[0].scrollIntoView({block:'center'});", element);
js.executeScript("window.scrollTo(0, document.body.scrollHeight);");
js.executeScript("arguments[0].click();", element);   // last resort when a normal click is intercepted
```

Use JavaScript only as a fallback. A JS click skips the checks a real user hits (visibility, overlays), so it can hide real bugs. Selenium 4 also has `Actions.scrollToElement(el)` and `scrollByAmount(x, y)`.

**File upload and download**

```java
driver.findElement(By.cssSelector("input[type='file']"))
      .sendKeys("/abs/path/report.pdf");     // no AutoIT, no OS dialog
```

Download in headless Chrome: set the directory and disable the prompt, then **poll the directory**.

```java
Map<String,Object> prefs = Map.of("download.default_directory", downloadDir.toString(),
                                  "download.prompt_for_download", false);
options.setExperimentalOption("prefs", prefs);
// after clicking the download link:
new FluentWait<>(downloadDir).withTimeout(Duration.ofSeconds(30)).pollingEvery(Duration.ofMillis(500))
    .until(dir -> Files.list(dir).anyMatch(p -> p.toString().endsWith(".pdf")));  // ignore *.crdownload
// then assert file name and Files.size(path) > 0
```

**Screenshots**

```java
File f = ((TakesScreenshot) driver).getScreenshotAs(OutputType.FILE);
File el = element.getScreenshotAs(OutputType.FILE);   // element only (Selenium 4)
```

Capture on failure from a TestNG listener (`ITestListener.onTestFailure`) and attach it to the report. Take it before `driver.quit()`.

### 1.6 Shadow DOM

Selenium 4 can pierce an **open** shadow root:

```java
WebElement host = driver.findElement(By.cssSelector("my-widget"));
SearchContext shadow = host.getShadowRoot();
shadow.findElement(By.cssSelector("button.save")).click();   // CSS selectors only inside a shadow root
```

A **closed** shadow root cannot be reached from WebDriver. Options are to ask developers for a test hook, or to use a `JavascriptExecutor` against a reference the page exposes. XPath does not work inside a shadow root, so use CSS.

### 1.7 Flaky Tests

**Stale element** means the element was found but the DOM was re-rendered before you used it. Re-find it instead of holding the reference, with a bounded retry:

```java
public void clickWithRetry(By locator, int maxAttempts) {
    StaleElementReferenceException last = null;
    for (int i = 1; i <= maxAttempts; i++) {
        try {
            wait.until(ExpectedConditions.elementToBeClickable(locator)).click();
            return;
        } catch (StaleElementReferenceException e) {
            last = e;   // re-locate on the next loop
        }
    }
    throw new RuntimeException("Element " + locator + " stayed stale after " + maxAttempts + " attempts", last);
}
```

**Diagnosing an intermittent failure:**
1. Reproduce it with logs, screenshot and, where available, the browser console/network log.
2. Replace every `Thread.sleep` with a condition-based wait.
3. Check whether the failure is sync (element not ready), data (shared or dirty data), isolation (shared static driver under parallel runs) or environment (slow backend).
4. Stabilise locators (static attributes, no index-based XPath).
5. Only then add a **bounded retry** (`IRetryAnalyzer`, max 1–2) and report retried tests visibly. A retry that hides a real bug is worse than a red test.

```java
public class RetryOnce implements IRetryAnalyzer {
    private int count = 0;
    public boolean retry(ITestResult r) { return count++ < 1; }
}
```

### 1.8 Self-Healing Locators

A fallback chain that logs every attempt, so a healed locator is a signal to fix the primary one:

```java
public WebElement findHealing(String name, By... candidates) {
    for (By by : candidates) {
        List<WebElement> found = driver.findElements(by);
        if (!found.isEmpty()) {
            log.info("[{}] located via {}", name, by);
            return found.get(0);
        }
        log.warn("[{}] locator failed: {}", name, by);
    }
    throw new NoSuchElementException(name + ": all locators failed " + Arrays.toString(candidates));
}
// findHealing("login", By.xpath("//button[@id='login']"), By.cssSelector("button.login"),
//             By.xpath("//button[normalize-space()='Log in']"));
```

**AI-assisted variant:** on total failure, send the current DOM snippet and the failed locator to an LLM, validate the proposed locator by running it (it must match exactly one element), and write the result to a report for human review rather than silently editing code. See the AI testing section for the pattern.

### 1.9 Page Object Model and Framework Design

```java
public abstract class BasePage {
    protected final WebDriver driver;
    protected final WebDriverWait wait;
    protected BasePage(WebDriver driver) {             // constructor injection
        this.driver = driver;
        this.wait = new WebDriverWait(driver, Duration.ofSeconds(10));
    }
}

public class LoginPage extends BasePage {
    private final By user = By.id("username");        // locators are private
    private final By pass = By.id("password");
    private final By submit = By.cssSelector("button[type='submit']");
    public LoginPage(WebDriver driver) { super(driver); }

    public HomePage loginAs(String u, String p) {      // actions, not elements, are public
        driver.findElement(user).sendKeys(u);
        driver.findElement(pass).sendKeys(p);
        driver.findElement(submit).click();
        return new HomePage(driver);                   // fluent navigation
    }
}
```

| Layer | Responsibility |
|---|---|
| `DriverManager` | Creates, stores (`ThreadLocal<WebDriver>`) and quits the driver per thread; browser chosen from config. |
| `BaseTest` | `@BeforeMethod` starts the driver, `@AfterMethod` quits it **and calls `remove()`**. |
| Page classes | Locators plus user actions only. **No assertions** in pages. |
| Tests | Assertions and test flow only. |

**POM vs Page Factory (`@FindBy`).** Page Factory (`PageFactory.initElements`) declares elements as annotated fields that are located lazily on each use. It is shorter, but it hides waits, caches poorly with dynamic pages, and does not fit many dynamic locators. Plain POM with `By` fields and explicit waits is more flexible, and is what most modern suites prefer.

**Common POM violations** (the "fix the broken Page Object" question): assertions inside pages (single responsibility), public `WebElement` fields (encapsulation), tests chaining `page.getX().getY().click()` (Law of Demeter), and `Thread.sleep` or hard-coded timeouts scattered through pages.

**Data-driven tests:**

```java
@DataProvider(name = "logins", parallel = true)
public Object[][] logins() {
    return new Object[][] { {"admin", "Admin@123", "Dashboard"}, {"user", "User@123", "Home"} };
}
@Test(dataProvider = "logins")
public void login(String u, String p, String expectedPage) { /* ... */ }
```

Sources can be Excel (Apache POI), CSV, JSON (Jackson/Gson) or a database. Keep data out of test code and load it once into a thread-safe structure.

### 1.10 Parallel Execution and Scale

- **Isolation:** one driver per thread through `ThreadLocal<WebDriver>`; no static page objects or shared mutable state. Two tests that fail only in parallel usually share a static driver. Call `ThreadLocal.remove()` in teardown to avoid leaking driver instances.
- **TestNG:** `<suite parallel="methods" thread-count="4">` in `testng.xml` (or `classes`/`tests`), plus `@DataProvider(parallel = true)`.
- **Grid / Docker:** `RemoteWebDriver` pointed at the Grid URL (`new RemoteWebDriver(new URL("http://grid:4444"), options)`), with browser nodes as containers. Scale nodes horizontally; Grid 4 queues sessions when the nodes are full.
- **Scaling to 1000 UI tests:** shard the suite across CI matrix jobs, run headless, parallelise inside each shard, keep tests independent and data self-contained, push business logic checks down to API or unit level, and track the slowest and flakiest tests.
- **CI/CD:** run headless in a container, publish the report as an artifact, and gate the pipeline on failures. See the CI/CD section.
- **Logging and reporting:** a TestNG listener logs each step and attaches a screenshot on failure; Extent or Allure renders the report.

### 1.11 What *Not* to Automate in the UI

- **CAPTCHA and bot-protection:** designed to defeat automation. Disable it in test environments or use a test bypass.
- **Third-party payment gateways and external sites:** not yours to test, slow, rate-limited. Stub or use the provider's sandbox/API.
- **Visual/UX judgement, one-off exploratory checks, and highly volatile screens:** a human is better and cheaper.
- **Anything verifiable at a lower layer:** validation rules, calculations and API contracts belong in unit and API tests (see the test pyramid in [SDET_Framework_Design.md](SDET_Framework_Design.md)).

### 1.12 Worked Scenario: End-to-End Checkout

Search → add to cart → fill form → pick a date in a calendar widget → confirm. The design points are: POM per page with fluent navigation; explicit waits on each transition; a calendar helper that navigates months until the target is visible and then clicks the day cell; login that may sit inside an iframe or a new window (switch, act, switch back); a slider through `Actions`; screenshot on failure; and `ThreadLocal` driver for parallel runs.

### 1.13 Question Index

| Interview section | Covered in |
|---|---|
| Easy 1.10: components, 3 vs 4, locators, XPath, `get`/`navigate`, `close`/`quit`, alerts, `findElement(s)` | 1.1 to 1.3, 1.5 |
| Hard 2.8: waits, dynamic elements, dropdowns, mouse actions, windows, tables, AJAX, screenshots, upload/download, JS, scroll | 1.3 to 1.5 |
| Hard scenarios: changing ids, AJAX tables, drag and drop, file handling, tabs, alerts, suggestion box, retry | 1.3 to 1.5, 1.7 |
| Medium coding: explicit wait, iframe, windows, POM with constructor injection, `@DataProvider` | 1.4, 1.5, 1.9 |
| Hardest 3.6 and design: POM framework, POM vs Page Factory, parallel Grid, self-healing, CI/CD, dynamic locators, FluentWait table, shadow DOM, stale element, flaky tests, scale to 1000, what not to automate | 1.6 to 1.11 |
| Hardest scenarios: checkout, responsive, slider | 1.2, 1.5, 1.12 |

---

## 2. BDD with Cucumber / Gherkin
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

## 3. API Testing — REST Assured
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

## 4. CI/CD Integration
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

## 5. Cloud & Grid Testing
- **Selenium Grid:** Hub + Node architecture; Docker-based grid (`docker-compose up selenium-hub`)
- **Cloud providers:** BrowserStack, Sauce Labs, LambdaTest — cross-browser/OS matrix
- **Playwright / Cypress** awareness (modern alternatives to Selenium)
- **Appium** for mobile testing (iOS/Android)

---

## 6. Performance & Load Testing Basics
- **JMeter:** Thread groups, samplers, assertions, listeners, distributed load
- **Gatling (Scala/Java DSL):** Code-based load tests, integrated with CI
- **Key metrics:** Response time (p50, p95, p99), throughput (TPS), error rate, concurrent users
- **Non-functional test types:** Load, Stress, Soak, Spike testing
