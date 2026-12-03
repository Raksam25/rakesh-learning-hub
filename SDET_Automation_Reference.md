# SDET Automation Reference

> Tool-level automation topics. **Work in progress:** Selenium, SQL, API testing and Playwright are written; the later sections were moved from [SDET_Java_Reference.md](SDET_Java_Reference.md) §12 and will be expanded to cover BDD, JMeter, CI/CD and AI in testing, so every question in [SDET_Interview_Questions.md](SDET_Interview_Questions.md) has an answer here.

## Table of Contents
1. [Selenium WebDriver (Java)](#1-selenium-webdriver-java)
2. [SQL and Database Testing](#2-sql-and-database-testing)
3. [BDD with Cucumber / Gherkin](#3-bdd-with-cucumber--gherkin)
4. [API Testing — REST Assured](#4-api-testing--rest-assured)
5. [CI/CD Integration](#5-cicd-integration)
6. [Cloud & Grid Testing](#6-cloud--grid-testing)
7. [Performance & Load Testing Basics](#7-performance--load-testing-basics)
8. [Playwright (TypeScript)](#8-playwright-typescript)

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

---

## 2. SQL and Database Testing

> SQL fundamentals plus how an SDET validates data. Answers the Database questions in
> [SDET_Interview_Questions.md](SDET_Interview_Questions.md) (Easy 1.8, Hard 2.5 and 2.6, Hardest 3.4 and the SQL design
> questions). Examples use standard SQL and note where MySQL, PostgreSQL, SQL Server or Oracle differ.

### 2.1 Database Foundations

- **Database / DBMS / RDBMS.** A database stores organised data. A DBMS is the software that manages it. An **RDBMS** stores data in related tables with keys and enforces relationships with SQL (MySQL, PostgreSQL, Oracle, SQL Server). A plain DBMS need not have relations or enforce integrity.
- **Primary key:** uniquely identifies a row; one per table; never `NULL`. **Unique key:** also unique, but a table can have many and (in most databases) permits `NULL`. **Foreign key:** a column that references another table's key and enforces referential integrity.
- **Schema:** the structure of the database: tables, columns, types, keys, indexes and constraints (and, in some engines, the named namespace that groups them).
- **Normalization:** organise data to remove redundancy and update anomalies. 1NF: atomic values; 2NF: no partial dependency on part of a composite key; 3NF: no transitive dependency. **Denormalization** deliberately duplicates data to speed up reads (reporting tables, caches), and the price is extra write logic and the risk of inconsistency.
- **Without a primary key** a table can hold duplicate rows, rows cannot be addressed reliably, updates and deletes become risky, and most ORMs and replication tools struggle.

| Statement | Removes | Rollback | Notes |
|---|---|---|---|
| `DELETE` | Rows (with optional `WHERE`) | Yes (inside a transaction) | DML, fires triggers, logs each row |
| `TRUNCATE` | All rows | Engine-dependent (not in MySQL/Oracle; yes in PostgreSQL/SQL Server inside a transaction) | DDL, fast, resets identity, no `WHERE` |
| `DROP` | The whole table (structure and data) | No | DDL |

### 2.2 Core Querying

**`WHERE` vs `HAVING`:** `WHERE` filters rows **before** grouping; `HAVING` filters groups **after** aggregation.

```sql
SELECT department, COUNT(*) AS headcount, AVG(salary) AS avg_salary
FROM employees
WHERE active = 1                 -- row filter
GROUP BY department
HAVING COUNT(*) > 5              -- group filter
ORDER BY avg_salary DESC;
```

**`GROUP BY` vs `DISTINCT`:** `DISTINCT` removes duplicate rows from the result. `GROUP BY` collapses rows into groups so you can aggregate (`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`).

**Joins**

| Join | Returns |
|---|---|
| `INNER JOIN` | Only rows that match on both sides |
| `LEFT JOIN` | All left rows, with `NULL` where there is no right match |
| `RIGHT JOIN` | All right rows, with `NULL` where there is no left match |
| `FULL OUTER JOIN` | All rows from both sides (not in MySQL) |
| `CROSS JOIN` | Cartesian product |
| Self join | A table joined to itself (employee → manager) |

```sql
-- Orders with no payment (orphans): LEFT JOIN + IS NULL
SELECT o.id
FROM orders o
LEFT JOIN payments p ON p.order_id = o.id
WHERE p.order_id IS NULL;
```

**`NULL`:** means "unknown", not zero or empty. `NULL = NULL` is not true, so use `IS NULL` / `IS NOT NULL`. Aggregates ignore `NULL`s. `COUNT(*)` counts rows; `COUNT(column)` counts **non-null** values in that column; `COUNT(DISTINCT column)` counts distinct non-null values. Handle nulls with `COALESCE(col, 'n/a')` (standard) or `IFNULL` / `NVL` / `ISNULL` (dialect specific). A `NOT IN (subquery)` returns nothing if the subquery contains a `NULL`, so prefer `NOT EXISTS`.

**Subqueries**

- **Scalar** (one value), **row**, **table** (derived table in `FROM`).
- **Correlated:** references the outer query and re-runs per outer row, so it can be slow. Often rewritable as a join.
- Used with `IN`, `EXISTS`, comparison operators or in `FROM`.

**`UNION` vs `UNION ALL`:** `UNION` removes duplicates (extra sort/hash work); `UNION ALL` keeps everything and is faster. Use `UNION ALL` unless you need de-duplication.

**Classic interview queries**

```sql
-- Second highest salary (three common answers)
SELECT MAX(salary) FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees);

SELECT salary FROM (
  SELECT salary, DENSE_RANK() OVER (ORDER BY salary DESC) AS rnk FROM employees
) t WHERE rnk = 2;                                   -- handles ties and generalises to Nth

SELECT DISTINCT salary FROM employees ORDER BY salary DESC LIMIT 1 OFFSET 1;   -- MySQL/PostgreSQL

-- Duplicate records
SELECT email, COUNT(*) AS n
FROM users
GROUP BY email
HAVING COUNT(*) > 1;

-- Delete duplicates, keep the lowest id
DELETE FROM users WHERE id NOT IN (
  SELECT MIN(id) FROM (SELECT id, email FROM users) x GROUP BY email   -- derived table needed in MySQL
);
```

**Window functions** (useful beyond the basics): `ROW_NUMBER()`, `RANK()`, `DENSE_RANK()` (ties differ), `LAG()`/`LEAD()` to compare with the previous or next row, and `SUM() OVER (PARTITION BY ...)` for running totals.

### 2.3 Indexes and Performance

- An **index** is a separate sorted structure (usually a B-tree) that lets the database find rows without scanning the whole table. It speeds up lookups, joins and sorts, and costs extra storage and slower writes (every `INSERT`/`UPDATE`/`DELETE` also updates the index).
- **Clustered:** defines the physical order of the table's rows, so there is **one per table** (in SQL Server and MySQL InnoDB the primary key by default). **Non-clustered:** a separate structure holding the key plus a pointer to the row; many per table.
- **When to avoid or drop indexes:** tiny tables, columns with very low selectivity (a boolean), write-heavy tables, and unused indexes. Functions on the column (`WHERE LOWER(email) = ...`) or a leading wildcard (`LIKE '%abc'`) prevent index use.
- **Execution plan:** `EXPLAIN` (MySQL/PostgreSQL), `EXPLAIN ANALYZE`, or the graphical plan in SQL Server. Look for full table scans, missing-index hints, bad join order and large row-estimate errors.
- **Why `SELECT *` is a bad habit:** it fetches unneeded columns (more I/O and network), defeats covering indexes, and breaks code when columns are added or reordered. Name the columns.
- **Optimising a slow query:** read the plan, add or fix the right index, select fewer columns and rows, replace correlated subqueries with joins, avoid functions on indexed columns, paginate, and check statistics are up to date.

### 2.4 Transactions, ACID and Locking

| Property | Meaning |
|---|---|
| **Atomicity** | All statements in the transaction succeed, or none do. |
| **Consistency** | The transaction moves the database from one valid state to another (constraints hold). |
| **Isolation** | Concurrent transactions do not see each other's partial work (levels: read uncommitted, read committed, repeatable read, serializable). |
| **Durability** | Once committed, data survives a crash. |

- **Deadlock:** transaction A holds a lock B needs, and B holds one A needs. The database kills one as the "victim". **Handle it** by accessing tables and rows in a consistent order, keeping transactions short, using the right isolation level, and **retrying** the failed transaction. **Concurrent updates** use optimistic locking (a `version` column checked on update) or pessimistic locking (`SELECT ... FOR UPDATE`).
- Tests that exercise this: two parallel updates to the same row, expecting one to succeed and one to retry or fail cleanly, with a consistent final value.

### 2.5 Why an SDET Validates the Database

A UI or API test only shows what the application *reports*. Checking the database confirms that the data was stored correctly, that side effects happened (audit rows, status changes, child records), and that nothing wrong was written (duplicates, orphans, wrong status). It also catches defects the response hides, for example an API that returns `200` but writes nothing.

**Pattern for a UI or API action:** perform the action, wait for the data to settle if writes are asynchronous, run a **read-only, parameterised** query for exactly what you created, and assert on specific columns, not just "a row exists".

```java
// API + JDBC in one test
Response r = given().body(order).post("/orders").then().statusCode(201).extract().response();
long id = r.jsonPath().getLong("orderId");

try (Connection c = ds.getConnection();
     PreparedStatement ps = c.prepareStatement(
         "SELECT status, total FROM orders WHERE id = ?")) {
    ps.setLong(1, id);
    try (ResultSet rs = ps.executeQuery()) {
        assertTrue(rs.next(), "order row missing for id " + id);
        assertEquals(rs.getString("status"), "PENDING");
        assertEquals(rs.getBigDecimal("total"), new BigDecimal("99.90"));
    }
}
```

Always use `PreparedStatement` (never string concatenation, to avoid SQL injection and quoting bugs) and **try-with-resources** so the `Connection`, `Statement` and `ResultSet` close even when an assertion fails.

**Stored procedures from Java:**

```java
try (Connection c = ds.getConnection();
     CallableStatement cs = c.prepareCall("{call apply_discount(?, ?)}")) {
    cs.setLong(1, orderId);
    cs.registerOutParameter(2, Types.DECIMAL);
    cs.execute();
    assertEquals(cs.getBigDecimal(2), expectedDiscount);
}
```

Test a stored procedure with normal, boundary and invalid inputs, check its output parameters and the rows it changes, and verify that an error rolls back everything.

### 2.6 What to Validate

| Area | How |
|---|---|
| **Transaction consistency** (order API touches several tables) | After the call, check every table it should change (order, items, payment, inventory) agrees. On a forced failure, check **none** of them changed (rollback). |
| **Integrity** (foreign keys, orphans) | Orphan query: child rows with no parent (`LEFT JOIN ... IS NULL`). Try inserting a child with a bad foreign key and expect a constraint error. |
| **Rollback** | Trigger a failure part-way (invalid input, mocked downstream failure) and confirm the database returns to its prior state. |
| **Audit tables** | The old value, new value, `updated_by` and timestamp are captured and correct. |
| **ETL / batch jobs** | Compare source and target row counts, checksums or sums, sample rows, null and duplicate rules, and rejected-row handling. |
| **Data migration** | Before/after row counts, key-column checksums, no orphan records, no lost or truncated values, and the audit trail. |
| **Microservices** | Each service owns its database, so check its own store through its API or its own connection, never by reaching into another service's tables. |
| **Eventual consistency** | Poll with a timeout until the expected state appears (see below), and fail with a clear message if it never does. |
| **Read replicas** | Writes go to the primary and reads may come from a replica, so a read straight after a write can be stale. Test the lag window, and failover behaviour. |

```java
// Eventual consistency: poll, do not sleep
await().atMost(10, SECONDS).pollInterval(250, MILLISECONDS)
       .untilAsserted(() -> assertEquals(statusInDb(orderId), "SHIPPED"));   // Awaitility
```

### 2.7 Cross-Layer and Test-Data Queries

```sql
-- DB-only mismatch: bookings whose payment status disagrees with the booking status
SELECT b.id, b.status AS booking_status, p.status AS payment_status
FROM bookings b
JOIN payments p ON p.booking_id = b.id
WHERE (b.status = 'CONFIRMED' AND p.status <> 'PAID')
   OR (b.status = 'CANCELLED' AND p.status = 'PAID');
```

The database cannot see the UI. For "DB status vs the status **shown in UI**", read the value from the page in the test, query the same booking by id, and assert they match. For bulk checks, load the UI values into a temporary table or a list and join or compare them in code.

```sql
-- Duplicate test rows created by parallel runs
SELECT test_run_id, test_name, COUNT(*) AS n
FROM test_results
GROUP BY test_run_id, test_name
HAVING COUNT(*) > 1;
```

**Test data setup and cleanup:** create the data a test needs through the API or a seed script, tag it with a unique run id, and delete it afterwards in `@AfterMethod`/`@AfterClass` (or roll back the transaction). Never depend on data another test created, and never modify shared reference data.

### 2.8 A DB Validation Layer in the Framework

- **Connection pooling** (HikariCP): reuse connections, set a maximum pool size that matches the thread count, and close what you borrow.
- **Query abstraction:** keep SQL in one repository/DAO class (`OrderRepository.findStatus(id)`), not scattered through tests. Tests call intent-revealing methods.
- **Assertion helpers:** `assertRowExists`, `assertRowCount`, `assertColumnEquals`, with clear failure messages that include the query parameters.
- **Environment independence:** URL, user and password come from configuration (environment variables or a config file per environment), never from code.
- **Credentials:** use a secrets store or CI secrets, environment variables, no hard-coded passwords, no credentials in logs, and a **read-only** account for validation unless a test truly must write.
- **Parallel safety:** one connection per thread (from the pool), no shared mutable `ResultSet`, unique test data per thread.
- **Avoiding flaky DB tests:** transactional rollback or per-test data, isolated and uniquely keyed rows, condition-based waiting for async writes, and no dependence on row order (always `ORDER BY` in assertions).
- **Mocking or replacing the database:** an in-memory database (H2) is fast but may not behave like production (dialect differences), so prefer **Testcontainers** to run the real engine in Docker. For APIs that read from a database you do not control, stub the service with WireMock. See [SDET_Framework_Design.md](SDET_Framework_Design.md).
- **During performance tests:** check the database after (or sampled during) the run for lost writes, duplicates and constraint violations, and watch slow queries, lock waits and connection-pool exhaustion.

### 2.9 Worked Scenario: AI Chat Application

A chat feature stores each conversation. A DB step in an end-to-end test looks like this:

```sql
SELECT prompt, response, created_at
FROM chat_logs
WHERE user_id = 123
ORDER BY created_at DESC
LIMIT 1;
```

Assert that the prompt matches what the UI sent, the response is stored, and the timestamp is recent. Also check that a feedback action (thumbs-up) is stored against the right conversation.

### 2.10 Question Index

| Interview section | Covered in |
|---|---|
| Easy 1.8: database, DBMS vs RDBMS, keys, normalization, ACID, `DELETE`/`TRUNCATE`/`DROP`, index, schema | 2.1, 2.3, 2.4 |
| Hard 2.5: `WHERE` vs `HAVING`, joins, `GROUP BY`, second highest, duplicates, `COUNT`, `NULL`, subqueries, `UNION`, indexes, plans, `SELECT *`, deadlock | 2.2 to 2.4 |
| Hard 2.6: why validate the DB, setup and cleanup, transactions, stored procedures, ETL, integrity, rollback, microservices | 2.5 to 2.7 |
| Hardest 3.4: validation layer, environment independence, credentials, flakiness, mocking, eventual consistency, migration, audit, replicas, load | 2.6 to 2.8 |
| SQL design questions (cross-layer mismatch, duplicate test rows, JDBC stored procedure) | 2.5, 2.7 |

---

## 3. BDD with Cucumber / Gherkin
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

## 4. API Testing — REST Assured

> HTTP and REST fundamentals, REST Assured in practice, and API framework design. Answers the API questions in
> [SDET_Interview_Questions.md](SDET_Interview_Questions.md) (Easy 1.9, Hard 2.7, Hardest 3.5 and the API design
> questions). Database checks that follow an API call are in [section 2](#2-sql-and-database-testing).

### 4.1 REST and HTTP Fundamentals

- **API:** a contract that lets one program call another. **REST** is an architectural style over HTTP: resources identified by URLs, manipulated through standard methods, **stateless** (each request carries what the server needs), usually JSON.
- **REST resource:** a "thing" with an identity, such as `/users/42` or `/orders/7/items`. Use nouns in paths and let the HTTP method be the verb.
- **SOAP vs REST:**

| | SOAP | REST |
|---|---|---|
| Format | XML only, with an envelope | JSON, XML, others |
| Contract | WSDL, strict | OpenAPI/Swagger, looser |
| Transport | HTTP, SMTP and others | HTTP |
| Style | Protocol with built-in standards (WS-Security) | Architectural style, lighter and faster |

| Method | Use | Safe | Idempotent |
|---|---|---|---|
| `GET` | Read | Yes | Yes |
| `POST` | Create / non-idempotent action | No | **No** (repeating creates duplicates) |
| `PUT` | **Replace** the whole resource | No | Yes |
| `PATCH` | **Partially** update | No | Not guaranteed |
| `DELETE` | Remove | No | Yes |

**PUT vs PATCH:** `PUT /users/42` with a full body replaces the resource (omitted fields are reset). `PATCH` sends only the changed fields.

| Status | Meaning | Typical test |
|---|---|---|
| 200 OK / 201 Created / 204 No Content | Success / created (with `Location`) / success, no body | Happy path, create, delete |
| 400 Bad Request | Malformed or invalid input | Missing field, wrong type |
| 401 Unauthorized | No or invalid credentials | Missing or expired token |
| 403 Forbidden | Authenticated but not allowed | Wrong role |
| 404 Not Found | Resource missing | Unknown id |
| 409 Conflict | State conflict | Duplicate creation |
| 422 Unprocessable Entity | Semantic validation failed | Business-rule violation |
| 429 Too Many Requests | Rate limited (see `Retry-After`) | Throttling |
| 500 / 502 / 503 / 504 | Server-side failure | Should not appear on the happy path |

- **Request** = method + URL + headers + optional body. **Response** = status + headers + optional body.
- **Path parameter** identifies a resource (`/users/{id}`); a **query parameter** filters, sorts or pages (`/users?status=active&page=2`).
- **Request headers:** `Authorization`, `Content-Type` (body format), `Accept` (wanted format), `User-Agent`, `Cookie`. **Response headers:** `Content-Type`, `Location`, `Set-Cookie`, `Cache-Control`, `Retry-After`.

### 4.2 REST Assured Basics

REST Assured is a Java DSL for calling and asserting on REST APIs: readable given/when/then syntax, built-in JSON/XML path assertions, and it integrates with TestNG and JUnit.

| Block | Role |
|---|---|
| `given()` | **Setup**: base URI, headers, params, auth, body |
| `when()` | **Action**: the HTTP call (`get`, `post`, ...) |
| `then()` | **Verify**: status, headers, body, time |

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
    .time(lessThan(2000L));              // response-time assertion
```

**Extract values** for later steps:

```java
Response r = given().spec(spec).when().get("/users/42").then().statusCode(200).extract().response();
String name = r.jsonPath().getString("name");
int id = given().spec(spec).body(user).post("/users").then().extract().path("id");
```

**Parameters**

```java
given().pathParam("userId", 42).when().get("/users/{userId}/orders");       // dynamic endpoint
given().queryParam("status", "active").queryParam("role", "admin")
       .when().get("/users");
```

**Nested JSON and lists** use GPath:

```java
.body("order.items[0].price", greaterThan(0f))
.body("order.items.price", everyItem(greaterThan(0f)))             // every element
.body("users.findAll { it.status == 'active' }.size()", greaterThan(0))
.body("users.status", everyItem(equalTo("active")))                // "only active admins returned"
.body("optionalField", anyOf(nullValue(), equalTo("x")))           // null-tolerant assertion
```

For a **null field** that is allowed to be missing, assert `nullValue()` (or `anyOf(...)`) instead of letting a `NullPointerException` or a failing equality surface. With `JsonPath`, `getString("x")` returns `null` for a missing key.

**Other formats and state**

```java
given().contentType("application/xml").body(xmlString).post("/legacy");   // XML request
.then().body("response.status", equalTo("OK"));                            // XML path
given().cookie("session", id);   // send a cookie
Cookies cookies = response.getDetailedCookies();                           // read cookies
```

**Logging for debugging:** `given().log().all()` and `.then().log().ifValidationFails()` (prints only when an assertion fails, which keeps CI logs readable). Mask secrets with `config(...blacklistHeader("Authorization"))`.

### 4.3 Authentication

```java
given().auth().preemptive().basic("user", "pass");     // Basic: sends credentials up front
given().auth().oauth2(accessToken);                    // Bearer token (OAuth2)
given().header("X-API-Key", key);                      // API key
```

**OAuth2 client-credentials flow** (typical for service-to-service tests): POST to the token endpoint with `client_id`, `client_secret` and `grant_type=client_credentials`, read `access_token` and `expires_in`, then send it as a bearer token.

**Token that expires after an hour:** cache the token with its expiry, refresh slightly early (for example 60 seconds before), and make the cache **thread-safe** so parallel tests do not all refresh at once.

```java
public final class TokenProvider {
    private static volatile String token;
    private static volatile Instant expiresAt = Instant.EPOCH;

    public static String get() {
        if (Instant.now().isAfter(expiresAt.minusSeconds(60))) {
            synchronized (TokenProvider.class) {
                if (Instant.now().isAfter(expiresAt.minusSeconds(60))) {   // double-check
                    Response r = given().formParam("grant_type", "client_credentials")
                        .formParam("client_id", cfg("CLIENT_ID")).formParam("client_secret", cfg("CLIENT_SECRET"))
                        .post(cfg("TOKEN_URL")).then().statusCode(200).extract().response();
                    token = r.path("access_token");
                    expiresAt = Instant.now().plusSeconds(r.path("expires_in"));
                }
            }
        }
        return token;
    }
}
```

If a call returns `401` mid-run, refresh once and retry once, but never loop.

### 4.4 Schema, Contract and Versioning

- **JSON Schema validation** checks structure (types, required fields, formats), not values. Keep the schema in `src/test/resources`:

```java
.then().body(matchesJsonSchemaInClasspath("order-schema.json"));   // json-schema-validator module
```

- **Contract testing (Pact):** the consumer records the requests it makes and the responses it needs; the provider verifies the contract in its own CI. It catches breaking changes without a full end-to-end environment.
- **Versioning:** know whether the API versions by path (`/v1`), header, or media type, and keep tests per version so a `v2` change does not silently break `v1` clients.

### 4.5 Data-Driven API Tests

```java
@DataProvider(name = "users", parallel = true)
public Iterator<Object[]> users() throws IOException {
    return Files.readAllLines(Path.of("src/test/resources/users.csv")).stream().skip(1)
                .map(l -> (Object[]) l.split(",")).iterator();
}

@Test(dataProvider = "users")
public void createUser(String name, String email, String role) {
    given().spec(spec).body(Map.of("name", name, "email", email, "role", role))
    .when().post("/users")
    .then().statusCode(201).body("email", equalTo(email));
}
```

Read from CSV, Excel (Apache POI), JSON or a database, and normalise them into one `DataProvider` shape. For 50 users, run them in parallel, collect failures instead of stopping at the first (use `SoftAssert` or log per row), and report which row and payload failed.

### 4.6 Chaining Calls and End-to-End Flows

```java
long orderId = given().spec(spec).body(order).post("/orders").then().statusCode(201).extract().path("id");

given().spec(spec).body(Map.of("orderId", orderId, "method", "CARD"))
       .post("/payments").then().statusCode(200);

given().spec(spec).get("/orders/{id}", orderId)
       .then().body("status", equalTo("PAID"));
```

Pass values forward through local variables (or a per-test context object), not static fields, so parallel tests do not collide.

**Validating through the database in the same test:** call the API, then query the database for the same id (see [2.5](#25-why-an-sdet-validates-the-database)). Assert the **old and new values** for an audit-table update, and verify that a failed call leaves no partial data.

**Multi-service flow (for example, registration sends a welcome email):** call the API, then verify the email through a test mailbox service (MailHog, Mailosaur) or the message queue, polling with a timeout because delivery is asynchronous.

### 4.7 Reliability: Retries, Rate Limits and Errors

- **A 404 right after a create** may mean replication lag or asynchronous processing, so poll the GET with a timeout (Awaitility) before failing. A 404 that persists is a real failure.
- **Retry only what is safe.** Retry `GET`, `PUT` and `DELETE` (idempotent) and transient failures (`502`, `503`, `504`, timeouts). Do **not** blindly retry `POST /orders`, since a retried create can double-order. Use an **idempotency key** if the API supports one.
- **Exponential backoff with a cap:**

```java
Response postWithRetry(Map<String,Object> body) {
    long delay = 500;
    for (int attempt = 1; attempt <= 3; attempt++) {
        Response r = given().spec(spec).body(body).post("/orders");
        if (r.statusCode() != 503) return r;
        log.warn("503 on attempt {}, retrying in {} ms", attempt, delay);
        sleepQuietly(delay);           // acceptable here: it is backoff, not a UI wait
        delay *= 2;
    }
    throw new AssertionError("POST /orders still returned 503 after 3 attempts");
}
```

- **Intermittent 500s:** log the request id, full request and response on failure (`log().ifValidationFails()`), fail the test with a clear message, and track flaky endpoints so they get fixed instead of retried forever.
- **Rate-limited APIs (429):** read the `Retry-After` header and wait that long, throttle your own request rate, limit parallelism against that endpoint, and avoid hammering a shared environment.
- **Pagination:** loop until there is no next page and return a flat list:

```java
List<Map<String,Object>> fetchAll() {
    List<Map<String,Object>> all = new ArrayList<>();
    int page = 1; boolean more = true;
    while (more) {
        Response r = given().spec(spec).queryParam("page", page).queryParam("size", 100).get("/users");
        all.addAll(r.jsonPath().getList("items"));
        more = r.jsonPath().getBoolean("hasNext");     // or follow a `next` link / check empty page
        page++;
    }
    return all;
}
```

### 4.8 Mocking Dependencies with WireMock

Use WireMock when the API depends on a service you do not control, or to test failure handling you cannot trigger for real.

```java
stubFor(get(urlEqualTo("/inventory/42"))
    .inScenario("retry").whenScenarioStateIs(STARTED)
    .willReturn(aResponse().withStatus(503)).willSetStateTo("recovered"));
stubFor(get(urlEqualTo("/inventory/42"))
    .inScenario("retry").whenScenarioStateIs("recovered")
    .willReturn(okJson("{\"stock\": 5}")));
// call your client; assert it retried and ended with stock = 5
verify(2, getRequestedFor(urlEqualTo("/inventory/42")));
```

### 4.9 Concurrency

- **Parallel safety for 100 API tests:**
  - Build a **fresh `RequestSpecification` per test** from a shared, immutable builder. The static `RestAssured.baseURI`, `RestAssured.requestSpecification` and similar fields are global, so mutating them from parallel threads is a race.
  - Keep per-test data in local variables or a per-thread context, and generate unique test data per thread.
  - Make the token cache thread-safe (see 4.3).
  - Run with TestNG `parallel="methods"` and a thread count the backend can handle.
- **Concurrent updates to one resource:** fire N updates at once with an `ExecutorService` and a `CountDownLatch` start gate, then assert the outcome the API promises: last-write-wins with a consistent final value, or optimistic locking where stale writers get `409`/`412`. Confirm there is no lost update by reading the final state (and the database).

### 4.10 API Test Framework Design

| Layer | Responsibility |
|---|---|
| **Config** | Base URL, credentials and timeouts per environment, from `-Denv=qa` or environment variables. Test code never contains a URL. |
| **Spec builder** | Shared `RequestSpecification` (base URI, content type, auth, logging) and `ResponseSpecification` (common checks). |
| **API client layer** | One class per resource (`OrdersClient.create(order)`), the equivalent of Page Objects. Tests call methods, not raw URLs. |
| **Models (POJOs)** | Typed request and response classes (Jackson) instead of loose maps. |
| **Assertion helpers** | Reusable checks such as `assertValidOrder(response)`. |
| **Reporting and CI** | Logs on failure, JUnit/Allure/Extent output, environment selected by a pipeline parameter. See [section 5](#5-cicd-integration). |

**Multiple environments** without code changes: one properties/YAML file per environment, selected by a system property, with secrets injected by the CI system.

### 4.11 Question Index

| Interview section | Covered in |
|---|---|
| Easy 1.9: API, REST, SOAP vs REST, methods, status codes, params, headers, PUT vs PATCH, REST Assured basics | 4.1, 4.2 |
| Hard 2.7: response time, schema, dynamic endpoints, nested JSON, XML, cookies, chaining, logging, data-driven, query params, Basic and OAuth2 | 4.2 to 4.6 |
| Hard scenarios: DB validation, 404 and retry, transaction consistency, flaky APIs, token refresh, nested price check, filtered response, CSV, 500s, null fields | 4.2, 4.3, 4.5 to 4.7 |
| Hardest 3.5: reusable framework, environments, flaky APIs, thread-safe tokens, API + JDBC, CI/CD, client layer, rate limits, parallel safety, WireMock, pagination | 4.3, 4.7 to 4.10 |
| Hardest scenarios: multi-step flow, concurrent updates, email validation, retry with backoff, bulk CSV, audit validation | 4.6, 4.7, 4.9 |

---

## 5. CI/CD Integration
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

## 6. Cloud & Grid Testing
- **Selenium Grid:** Hub + Node architecture; Docker-based grid (`docker-compose up selenium-hub`)
- **Cloud providers:** BrowserStack, Sauce Labs, LambdaTest — cross-browser/OS matrix
- **Playwright / Cypress** awareness (modern alternatives to Selenium)
- **Appium** for mobile testing (iOS/Android)

---

## 7. Performance & Load Testing Basics
- **JMeter:** Thread groups, samplers, assertions, listeners, distributed load
- **Gatling (Scala/Java DSL):** Code-based load tests, integrated with CI
- **Key metrics:** Response time (p50, p95, p99), throughput (TPS), error rate, concurrent users
- **Non-functional test types:** Load, Stress, Soak, Spike testing

---

## 8. Playwright (TypeScript)

> Playwright Test with TypeScript. Compared throughout with Selenium
> ([section 1](#1-selenium-webdriver-java)). Answers the Playwright and Cypress questions in
> [SDET_Interview_Questions.md](SDET_Interview_Questions.md). The worked example in 8.11 is a real port of the
> Selenium/TestNG OpenCart framework to Playwright.

### 8.1 What Playwright Is

Playwright is a browser automation library with its own test runner (`@playwright/test`). One API drives **Chromium, Firefox and WebKit** (plus branded Chrome/Edge through `channel`), in TypeScript/JavaScript, Python, Java and .NET. Each test gets a fresh **browser context** (an isolated, cheap, incognito-like profile), so tests do not share cookies or storage.

### 8.2 Selenium vs Playwright vs Cypress

| | Selenium | Playwright | Cypress |
|---|---|---|---|
| Architecture | Out-of-process: each command is a WebDriver (HTTP) call to a driver binary | Out-of-process over a persistent WebSocket/DevTools connection, so lower latency | Runs **inside the browser**, in the same run loop as the app |
| Languages | Java, Python, C#, JS, Ruby | TS/JS, Python, Java, .NET | JavaScript/TypeScript only |
| Browsers | All major, incl. Safari via SafariDriver | Chromium, Firefox, WebKit | Chromium family, Firefox, WebKit (experimental) |
| Waiting | You write explicit waits | **Auto-waits** for actionability, and assertions retry | Automatic retries on commands and assertions |
| Tabs, origins, multiple users | Handles windows and any origin | Multiple tabs, contexts and origins in one test | Single tab; historically restrictive across origins |
| Parallel | You wire it up (TestNG, Grid) | Built in (workers, sharding) | Parallelisation via paid cloud or CI splitting |
| Debugging | Logs, screenshots | **Trace viewer** (DOM snapshots, network, console), UI mode, codegen | Time-travel debugger |
| Test runner | None, bring TestNG/JUnit | Built in | Built in |

**Cypress vs Selenium JS execution** (a common question): Selenium sends commands **from outside** the browser, so test code and the app run in different processes and the test cannot touch the page's JavaScript directly (it uses `executeScript`). Cypress runs the test code **in the browser alongside the app**, which gives fast, direct access but ties you to JavaScript and to Cypress's single-tab, same-origin heritage. Playwright is out-of-process like Selenium, but with a richer, faster protocol and a modern auto-wait model.

### 8.3 Setup and Project Layout

```bash
npm init playwright@latest        # config, example test, browser download
npx playwright install chromium   # browsers (add --with-deps in a fresh Linux CI image)
```

```
playwright.config.ts      # projects, timeouts, reporters, baseURL, retries, workers
src/fixtures.ts           # custom fixtures (page objects, logged-in state)
src/pages/*.ts            # page objects
tests/*.spec.ts           # tests, tagged @sanity / @regression
test-data/*.json          # data for data-driven tests
```

Key config: `testDir`, `fullyParallel`, `retries`, `workers`, `timeout` (per test), `expect.timeout` (per assertion), `use.baseURL`, `use.trace`, `use.screenshot`, and `projects` (one per browser or device, for example `devices['Desktop Chrome']`, `devices['iPhone 14']`).

### 8.4 Locators and Auto-Waiting

Playwright **locators are lazy and re-evaluated on every action**, so there is no stale-element problem. Prefer user-facing locators over CSS/XPath:

```ts
page.getByRole('button', { name: 'Add to Cart' });   // accessibility role + name (preferred)
page.getByLabel('Email');   page.getByPlaceholder('Search');
page.getByText('Order confirmed');   page.getByTestId('checkout');   // data-testid by default
page.locator('#input-email');                        // CSS still works; XPath via 'xpath=//...'
page.locator('li').filter({ hasText: 'iMac' }).getByRole('button');   // chain and filter
page.locator('.row').nth(2);   page.locator('.row').first();
```

Before an action such as `click()` or `fill()`, Playwright waits for the element to be **attached, visible, stable (not animating), enabled, and able to receive events (not covered)**. This replaces most of the explicit-wait code in Selenium. A locator that matches several elements throws in strict mode when you act on it, which catches ambiguous selectors early.

**Assertions are web-first and retry** until the condition holds or the timeout expires:

```ts
await expect(page).toHaveTitle(/My Account/);
await expect(page.locator('.alert')).toContainText('Warning');
await expect(page.getByRole('listitem')).toHaveCount(3);
await expect(button).toBeEnabled();
```

Always `await` these. Do **not** write `expect(await el.isVisible()).toBe(true)`, because that checks once with no retry. Use `expect.soft(...)` to record a failure and keep going, and `expect.poll(() => fetchStatus()).toBe('DONE')` to retry a non-DOM value.

### 8.5 Interactions

```ts
await page.goto('index.php?route=account/login');          // relative to baseURL
await locator.fill('text');   await locator.click();   await locator.dblclick();
await locator.click({ button: 'right' });   await locator.hover();
await locator.press('Enter');   await locator.selectOption('IN');   // native <select>
await locator.check();   await locator.setInputFiles('report.pdf');   // file upload
await source.dragTo(target);
```

- **Frames:** `page.frameLocator('#payment').getByLabel('Card number').fill('...')`. No `switchTo`, no switching back.
- **Shadow DOM:** CSS and role locators **pierce open shadow roots automatically**; no special API.
- **Dialogs (alerts):** register a handler **before** the action that opens it: `page.once('dialog', d => d.accept());`.
- **New tab or popup:**

```ts
const [popup] = await Promise.all([
  page.waitForEvent('popup'),
  page.getByRole('link', { name: 'Help' }).click(),
]);
await popup.waitForLoadState();
```

- **Downloads:**

```ts
const [download] = await Promise.all([page.waitForEvent('download'), page.getByText('Export').click()]);
await download.saveAs('out/report.csv');   // check download.suggestedFilename()
```

- **Scrolling:** `locator.scrollIntoViewIfNeeded()`, though actions scroll for you. **JavaScript:** `page.evaluate(() => ...)`.
- **Screenshots:** `page.screenshot({ path, fullPage: true })`, `locator.screenshot()`, and `use.screenshot: 'only-on-failure'` in config.

### 8.6 Fixtures and Page Objects

**Fixtures** replace `@BeforeMethod`/`@AfterMethod` and `BaseTest`. A test declares what it needs and Playwright sets it up and tears it down, only for tests that use it:

```ts
type Fixtures = { loginPage: LoginPage; accountsPage: AccountsPage };

export const test = base.extend<Fixtures>({
  loginPage: async ({ page }, use) => {
    const loginPage = new LoginPage(page);
    await loginPage.goto();
    await use(loginPage);            // test runs here; code after `use` is teardown
  },
});
export { expect } from '@playwright/test';
```

```ts
test('forgot password link exists @sanity', async ({ loginPage }) => {
  await expect(loginPage.forgotPwdLink).toBeVisible();
});
```

**Page objects** are still useful, and here they hold `Locator`s (not `By`) built in the constructor:

```ts
export class LoginPage {
  readonly username: Locator;
  constructor(readonly page: Page) { this.username = page.locator('#input-email'); }
  async doLogin(user: string, pwd: string) { /* fill, fill, click */ }
}
```

**Worker isolation replaces `ThreadLocal`:** each parallel worker is a separate process with its own `page`, so there is no shared static driver to leak.

### 8.7 Tags, Data-Driven Tests, Test Control

```ts
test('title @sanity @regression', async ({ page }) => { /* ... */ });   // npx playwright test --grep @sanity
test.describe('Search', () => {
  for (const { term, count } of searchData) {                          // data-driven: loop over JSON
    test(`search "${term}" returns ${count}`, async ({ page }) => { /* ... */ });
  }
});
test.skip(!process.env.OPENCART_USERNAME, 'needs credentials');          // conditional skip
test.fixme(); test.slow(); test.describe.configure({ mode: 'serial' }); // other controls
```

`--grep`/`--grep-invert` filter by tag, `--project=chromium` picks a browser, `--headed` shows it, `--debug` opens the inspector, `-g "title"` filters by name.

### 8.8 API Testing and Network Control

Playwright includes an HTTP client and can intercept browser traffic.

```ts
test('API + UI', async ({ request, page }) => {                  // `request` fixture = APIRequestContext
  const res = await request.post('/api/users', { data: { name: 'A' } });
  expect(res.ok()).toBeTruthy();
  const id = (await res.json()).id;
  await page.goto(`/users/${id}`);                               // set up state by API, verify in UI
});

await page.route('**/api/orders', route =>
  route.fulfill({ status: 503, json: { error: 'down' } }));      // mock a failure
await page.route('**/analytics/**', r => r.abort());             // block noise
const resp = await page.waitForResponse('**/api/search*');       // wait for a real call
```

This is how you test error handling that is hard to trigger for real, and how you replace a slow third-party dependency.

### 8.9 Authentication, Contexts and State

- **Reuse a login:** log in once in a **setup project**, save `storageState` (cookies and local storage) to a file, and have other projects start from it. This is faster than logging in per test (but not suitable if tests must log in themselves, as with this repo's credential-locking demo site).
- **Multiple users in one test:** `browser.newContext()` twice gives two isolated sessions, such as buyer and seller or two chat users.
- **Emulation:** `devices['iPhone 14']`, `viewport`, `locale`, `timezoneId`, `geolocation`, `colorScheme` in `use` or per context.

### 8.10 Parallelism, CI and Debugging

- **Parallelism:** files run in parallel by default; `fullyParallel: true` also parallelises tests within a file. `workers` sets the count (fewer on CI). **Sharding** splits a suite across machines: `npx playwright test --shard=1/4`.
- **Retries:** `retries: 2` on CI. A test that fails then passes is marked **flaky** in the report, which is more honest than hiding it.
- **Trace viewer:** `trace: 'on-first-retry'` records DOM snapshots, actions, network and console for a failing run; open with `npx playwright show-trace trace.zip` or from the HTML report. This replaces much of the log-and-screenshot guesswork.
- **Other debugging:** `npx playwright codegen <url>` records a test, `--ui` (UI mode) gives a watch/time-travel view, `PWDEBUG=1` / `--debug` opens the inspector, `page.pause()` stops mid-test.
- **Reporting:** built-in `list`, `html` (open with `npx playwright show-report`), `junit`, `json`, or Allure through a plugin.
- **CI:** use the official image (for example `mcr.microsoft.com/playwright:v1.49.0-jammy`) or `npx playwright install --with-deps`; set `forbidOnly: true` and run headless. See [section 5](#5-cicd-integration).

### 8.11 Worked Example: Selenium/TestNG Framework Ported to Playwright

The OpenCart UI framework (Java, Maven, TestNG, Selenium, Extent/Allure, Excel/CSV data) was ported to Playwright with TypeScript. The mapping:

| Selenium/TestNG framework | Playwright version |
|---|---|
| `BaseTest` with `@BeforeMethod` / `@AfterMethod` | **Fixtures** (`loginPage`, `registerPage`, and a logged-in `accountsPage`) |
| `DriverFactory` + `ThreadLocal<WebDriver>` | Not needed: a fresh `page` per test per worker |
| `ElementUtil` with explicit waits | Removed: locators auto-wait and assertions retry |
| TestNG groups (sanity, regression) | `@sanity` / `@regression` tags with `--grep` |
| `@DataProvider` over Excel/CSV | JSON files looped over in the spec |
| Extent / Allure reports | Built-in HTML report, screenshot on failure, trace on first retry |
| Selenium Grid / remote | Playwright `projects` for Chromium and Firefox; sharding for scale |
| `testng.xml` thread count | `workers` in `playwright.config.ts` |
| Maven + Jenkins pipeline | `npm` scripts + a Jenkinsfile with separate sanity and regression stages and per-stage HTML reports |

**Lessons that generalise**
- The page-object layer ports almost one-to-one; what disappears is the infrastructure around the driver (factory, thread-local, wait helpers).
- A fixture that logs in should **skip** before touching the site when credentials are missing, then **assert once** that login worked, so bad credentials fail with one clear message rather than in every test (and do not lock the account).
- Tests that create real data on a shared site (registration) should be opt-in (`RUN_REGISTER=1`), not part of the default run.
- Keep the old and new suites side by side until the new one is proven, then retire the old one.

### 8.12 Playwright and AI

Playwright suits AI-assisted testing because the accessibility tree and `getByRole` give a stable, semantic view of the page. Patterns: an LLM generating tests from a user story and a page snapshot, an agent driving the browser through the Playwright MCP server, or a self-healing helper that proposes a replacement locator from the current snapshot when one fails. Treat model output as a **proposal to review**, not an autonomous change. See the AI section for the broader integration questions.

### 8.13 Question Index

| Interview question | Covered in |
|---|---|
| Cypress vs Selenium JS execution | 8.2 |
| Integrating an LLM with Selenium / Playwright | 8.12 (and the Selenium self-healing pattern in [1.8](#18-self-healing-locators)) |
| Moving a Selenium suite to Playwright; framework design; parallelism; flaky tests; CI | 8.6, 8.10, 8.11 |
| Waits, frames, windows, shadow DOM, downloads, dialogs (Playwright equivalents of the Selenium questions) | 8.4, 8.5 |
