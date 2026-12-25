# SDET Java Reference Guide

*Last updated: 2026-12-25.*
> Covers Core Java, Design Patterns, Concurrency, Java 8+, modern Java 17/21, JUnit 5/Mockito/AssertJ, build tools and logging, and Spring Boot — filtered for SDET / Senior SDET / Lead SDET roles.

---

## Table of Contents
1. [OOP for Test Automation](#1-oop-for-test-automation)
2. [Static, ThreadLocal & Parallel Test Safety](#2-static-threadlocal--parallel-test-safety)
3. [Exception Handling in Test Code](#3-exception-handling-in-test-code)
4. [Collections for Test Data Management](#4-collections-for-test-data-management)
5. [Generics & Type-Safe Test Utilities](#5-generics--type-safe-test-utilities)
6. [Enums for Test Configuration](#6-enums-for-test-configuration)
7. [String Handling & Assertions](#7-string-handling--assertions)
8. [Concurrency for Parallel Test Execution](#8-concurrency-for-parallel-test-execution)
9. [Java 8+ for Clean Test Code](#9-java-8-for-clean-test-code)
10. [Design Patterns for Test Automation](#10-design-patterns-for-test-automation)
11. [Spring Boot for API & Integration Testing](#11-spring-boot-for-api--integration-testing)
12. [Modern Java for Test Code (Java 17 and 21)](#12-modern-java-for-test-code-java-17-and-21)
13. [Test Libraries: JUnit 5, Mockito and AssertJ](#13-test-libraries-junit-5-mockito-and-assertj)
14. [Build Tools, Dependencies and Logging](#14-build-tools-dependencies-and-logging)
15. [Test Architect — Moved](#15-test-architect--moved)

---

## 1. OOP for Test Automation

> **Concept background:** [Java Reference 1.3 OOP Pillars](Java_Complete_Reference.md#13-oop-pillars) · [Java Reference 1.5 Static vs Instance Members](Java_Complete_Reference.md#15-static-vs-instance-members) · [Java Reference 1.7 final Keyword](Java_Complete_Reference.md#17-final-keyword) · [Java Reference 1.11 IS-A vs HAS-A Relationship](Java_Complete_Reference.md#111-is-a-vs-has-a-relationship)

### 1.1 Encapsulation — Page Object Model Foundation
Encapsulation is the core principle behind POM. WebElement locators are private; actions are exposed as public methods.

```java
public class LoginPage {
    private WebDriver driver;

    // Private — internal implementation detail
    private By usernameField = By.id("username");
    private By passwordField = By.id("password");
    private By loginButton   = By.id("loginBtn");

    public LoginPage(WebDriver driver) { this.driver = driver; }

    // Public — contract exposed to test
    public HomePage login(String user, String pass) {
        driver.findElement(usernameField).sendKeys(user);
        driver.findElement(passwordField).sendKeys(pass);
        driver.findElement(loginButton).click();
        return new HomePage(driver);
    }
}
```

**Why it matters in SDET:** If a locator changes, the tests that use it still fail, but you fix it in ONE place and no test code changes.

---

### 1.2 Abstraction — BasePage & BaseTest
Abstraction hides the "how" and exposes the "what". `BasePage` hides waits and driver calls; test classes only see business actions.

```java
// Abstract BasePage — hides WebDriver complexity
public abstract class BasePage {
    protected WebDriver driver;
    protected WebDriverWait wait;

    public BasePage(WebDriver driver) {
        this.driver = driver;
        this.wait   = new WebDriverWait(driver, Duration.ofSeconds(10));
    }

    protected void click(By locator) {
        wait.until(ExpectedConditions.elementToBeClickable(locator)).click();
    }

    protected void type(By locator, String text) {
        WebElement el = wait.until(ExpectedConditions.visibilityOfElementLocated(locator));
        el.clear();
        el.sendKeys(text);
    }

    protected String getText(By locator) {
        return wait.until(ExpectedConditions.visibilityOfElementLocated(locator)).getText();
    }
}

// LoginPage only describes WHAT the page does
public class LoginPage extends BasePage {
    private By username = By.id("username");
    private By password = By.id("password");
    private By submit   = By.cssSelector("button[type='submit']");

    public LoginPage(WebDriver driver) { super(driver); }

    public DashboardPage loginAs(String user, String pass) {
        type(username, user);
        type(password, pass);
        click(submit);
        return new DashboardPage(driver);
    }
}
```

---

### 1.3 Inheritance — BaseTest
```java
public class BaseTest {
    @BeforeMethod
    public void setUp() {
        DriverManager.setDriver(BrowserType.CHROME.create(false));
    }

    @AfterMethod(alwaysRun = true)    // still runs when setup or the test fails
    public void tearDown() {
        DriverManager.unload();
    }

    protected LoginPage loginPage() { return new LoginPage(DriverManager.getDriver()); }
}

public class LoginTest extends BaseTest {     // inherits setup, teardown and helpers
    @Test
    public void validLoginTest() {
        loginPage().loginAs("admin", "secret123")
                   .verifyWelcomeMessage("Welcome, Admin");
    }
}
```

The full lifecycle with hooks is in [10.6](#106-template-method--basetest-lifecycle).

---

### 1.4 Polymorphism — Swappable Implementations
Runtime polymorphism lets the same test code run against different implementations.

```java
interface UserSeeder { void seed(User user); }

class ApiUserSeeder implements UserSeeder {          // against a deployed environment
    private final ApiClient apiClient;
    ApiUserSeeder(ApiClient apiClient) { this.apiClient = apiClient; }
    public void seed(User user) { apiClient.post("/users", user, User.class); }
}

class InMemoryUserSeeder implements UserSeeder {     // for fast component tests
    final List<User> users = new ArrayList<>();
    public void seed(User user) { users.add(user); }
}

// the caller depends only on the interface
UserSeeder seeder = "local".equals(System.getProperty("env")) ? new InMemoryUserSeeder() : new ApiUserSeeder(apiClient);
seeder.seed(testUser);
```

For browsers and login methods, see [10.2](#102-factory--enum--browserdriver-creation) and [10.4](#104-strategy--test-flows--authentication).

---

### 1.5 IS-A vs HAS-A in Test Frameworks

| Relationship | Usage in Testing |
|---|---|
| IS-A (extends) | `LoginTest extends BaseTest` — inherits setup/teardown |
| HAS-A (composition) | `LoginPage` HAS-A `WebDriver` — page uses driver, doesn't extend it |

**Rule:** Use `extends` for test classes sharing lifecycle. Use composition for Page Objects using WebDriver — never extend WebDriver.

---

### 1.6 Interfaces for Loose Coupling

```java
// Test depends on interface, not concrete class
public interface UserRepository {
    User findById(long id);
    User save(User user);
}

// Real implementation uses DB
public class JpaUserRepository implements UserRepository { ... }

// Test implementation uses in-memory map
public class InMemoryUserRepository implements UserRepository {
    private Map<Long, User> store = new HashMap<>();
    public User findById(long id) { return store.get(id); }
    public User save(User user)   { store.put(user.getId(), user); return user; }
}
```

**SDET benefit:** Tests remain fast and isolated; no DB required for unit-level tests.

**When to use, and limits**

- **Use** encapsulation and composition by default: pages hold a driver and expose actions.
- **Avoid** deep inheritance; after one or two levels, `BaseTest` and `BasePage` collect things most subclasses do not need.
- **Limits:** an interface with one implementation adds reading for no gain, and a fake can behave differently from the real thing.

---

## 2. Static, ThreadLocal & Parallel Test Safety

> **Concept background:** [Java Reference 1.5 Static vs Instance Members](Java_Complete_Reference.md#15-static-vs-instance-members) · [Java Reference 3.3 Synchronization](Java_Complete_Reference.md#33-synchronization)

### 2.1 Static Members in Test Frameworks
Static members belong to the class, so every thread shares them. In parallel tests, a static `WebDriver` causes race conditions.

```java
// WRONG — one driver shared by all threads
public class BaseTest {
    private static WebDriver driver;  // tests interfere!
}
```

Give each thread its own driver with `ThreadLocal`, as in the [`DriverManager` in 10.1](#101-singleton--drivermanager-thread-safe-per-thread).

**Key rules:**
- Call `remove()` after every test, or a pooled thread keeps the old value and it cannot be garbage collected.
- Constants (`static final` immutable values) are safe. Mutable static state (`static int count`) is not safe without synchronization.

---

### 2.2 ThreadLocal for Parallel Execution
Run methods in parallel and pass the browser as a suite parameter:

```java
public class CrossBrowserTest {

    @BeforeMethod
    @Parameters("browser")
    public void setUp(@Optional("CHROME") String browser) {
        DriverManager.setDriver(BrowserType.valueOf(browser.toUpperCase()).create(false));
    }

    @AfterMethod(alwaysRun = true)
    public void tearDown() { DriverManager.unload(); }
}
```

```xml
<suite name="Suite" parallel="methods" thread-count="5">
  <parameter name="browser" value="firefox"/>
  <test name="smoke"><classes><class name="tests.CrossBrowserTest"/></classes></test>
</suite>
```

**When to use, and limits**

- **Use** `ThreadLocal` when threads need their own copy of an object that is awkward to pass around.
- **Avoid** it when a fixture, a method parameter or a field on a per-test object will do.
- **Limits:** values do not follow work handed to other threads, and `ThreadLocal` does not make a shared account or database row safe.

---

## 3. Exception Handling in Test Code

> **Concept background:** [Java Reference 2.4 Exception Handling](Java_Complete_Reference.md#24-exception-handling)

### 3.1 Checked vs Unchecked in Testing Context
| Exception Type | When to throw in tests | Example |
|---|---|---|
| Unchecked (RuntimeException) | Most test utilities and helpers | `ElementNotFoundException` |
| Checked | I/O, config loading, DB operations | `IOException` when reading test data file |

```java
// Custom test exceptions
public class TestConfigException extends RuntimeException {
    public TestConfigException(String message) { super(message); }
    public TestConfigException(String message, Throwable cause) { super(message, cause); }
}

public class ElementNotFoundException extends RuntimeException {
    public ElementNotFoundException(String locator) {
        super("Element not found after timeout: " + locator);
    }
}
```

---

### 3.2 Exception Handling for Test Stability
```java
// One retry at most, logged so it stays visible, with an explicit wait instead of a sleep
public void clickWithRetry(By locator) {
    try {
        wait.until(ExpectedConditions.elementToBeClickable(locator)).click();
    } catch (StaleElementReferenceException | ElementClickInterceptedException first) {
        log.warn("RETRY click on {} after {}", locator, first.getClass().getSimpleName());
        try {
            wait.until(ExpectedConditions.elementToBeClickable(locator)).click();
        } catch (WebDriverException second) {
            second.addSuppressed(first);
            throw new RuntimeException("Click failed after 1 retry on " + locator, second);
        }
    }
}

// Config loader with meaningful errors
public class ConfigLoader {
    private static Properties props = new Properties();

    static {
        try (InputStream is = ConfigLoader.class.getResourceAsStream("/config.properties")) {
            if (is == null) throw new TestConfigException("config.properties not found in classpath");
            props.load(is);
        } catch (IOException e) {
            throw new TestConfigException("Failed to load config.properties", e);
        }
    }

    public static String get(String key) {
        String value = props.getProperty(key);
        if (value == null) throw new TestConfigException("Missing required test property: " + key);
        return value;
    }
}
```

---

### 3.3 try-with-resources for Test Data Files
```java
// Read test data from CSV/Excel safely
public List<String[]> readTestData(String fileName) {
    List<String[]> data = new ArrayList<>();
    try (BufferedReader br = new BufferedReader(
            new FileReader("src/test/resources/testdata/" + fileName))) {
        String line;
        br.readLine(); // skip header
        while ((line = br.readLine()) != null) {
            data.add(line.split(","));
        }
    } catch (IOException e) {
        throw new TestConfigException("Cannot read test data: " + fileName, e);
    }
    return data;
}
```

---

### 3.4 finally in Test Teardown
```java
@Test
public void criticalFlowTest() {
    WebDriver driver = BrowserType.CHROME.create(false);
    try {
        new LoginPage(driver).loginAs("admin", "pass");
        // test steps
    } catch (Throwable t) {   // failed assertions are AssertionError, which is not an Exception
        captureScreenshot(driver, "criticalFlowTest_FAILED");
        throw t;              // re-throw so TestNG marks the test as FAILED
    } finally {
        driver.quit();  // always quit, even on failure
    }
}
```

**When to use, and limits**

- **Use** custom exceptions when the message can say what to fix, and always pass the cause along.
- **Avoid** catching an exception only to log it or to carry on; the test then passes or fails for the wrong reason.
- **Limits:** retries and sleeps hide timing problems. Prefer an explicit wait, retry at most once, and report every retry.

---

## 4. Collections for Test Data Management

> **Concept background:** [Java Reference 2.3 Collections Framework](Java_Complete_Reference.md#23-collections-framework) · [Java Reference 5.2 Collections Time Complexity](Java_Complete_Reference.md#52-collections-time-complexity)

### 4.1 List — Test Step Sequences & Multiple Values
```java
// Collect all validation errors
List<String> validationErrors = new ArrayList<>();
if (actualTitle.isEmpty())         validationErrors.add("Title is empty");
if (actualPrice.equals("0.00"))    validationErrors.add("Price is zero");
if (actualStatus.equals("DRAFT"))  validationErrors.add("Status is DRAFT");

// Soft assert — fail with all errors at once
Assert.assertTrue(validationErrors.isEmpty(),
    "Validation failed:\n" + String.join("\n", validationErrors));

// Data-driven test data
List<String[]> loginData = Arrays.asList(
    new String[]{"admin@test.com",    "Admin@123",  "Dashboard"},
    new String[]{"user@test.com",     "User@123",   "Home"},
    new String[]{"invalid@test.com",  "wrong",      null}
);
```

---

### 4.2 Map — Test Configuration & Response Validation
```java
// Environment-specific config
Map<String, String> envConfig = new HashMap<>();
envConfig.put("QA",   "https://qa.example.com");
envConfig.put("UAT",  "https://uat.example.com");
envConfig.put("PROD", "https://example.com");

String baseUrl = envConfig.getOrDefault(System.getenv("ENV"), envConfig.get("QA"));

// API response validation
Map<String, Object> responseBody = objectMapper.readValue(response.getBody(), Map.class);
assertEquals(responseBody.get("status"), "SUCCESS");
assertEquals(responseBody.get("userId"), expectedUserId);

// Test data parameterization
Map<String, String> formData = new LinkedHashMap<>(); // insertion order matters for forms
formData.put("firstName", "John");
formData.put("lastName",  "Doe");
formData.put("email",     "john@test.com");
formData.forEach((field, value) -> page.fillField(field, value));
```

---

### 4.3 Set — Unique Validation
```java
// Check no duplicate product names on a listing page
List<String> productNames = page.getAllProductNames();
Set<String> unique = new HashSet<>(productNames);
assertEquals(unique.size(), productNames.size(), "Duplicate products found on page");

// Verify exact items present (order-independent)
Set<String> expectedMenuItems = new HashSet<>(Arrays.asList("Home", "Products", "Cart", "Profile"));
Set<String> actualMenuItems   = new HashSet<>(page.getMenuItemTexts());
assertEquals(actualMenuItems, expectedMenuItems);
```

---

### 4.4 Collections Complexity Reference

| Collection | get | add | remove | Notes for Testing |
|---|---|---|---|---|
| ArrayList | O(1) | O(1) amortized | O(n) | Default choice for test data lists |
| LinkedList | O(n) | O(1) ends | O(1) at ends or iterator | Rarely needed: reaching a middle position is O(n). Use `ArrayDeque` for queues |
| HashSet | O(1) | O(1) | O(1) | Deduplication, membership checks |
| TreeSet | O(log n) | O(log n) | O(log n) | Sorted output verification |
| HashMap | O(1) | O(1) | O(1) | Key-value test data, config maps |
| LinkedHashMap | O(1) | O(1) | O(1) | Preserve form field order |

---

### 4.5 Fail-fast vs Fail-safe — Safe Iteration in Tests
```java
// WRONG — ConcurrentModificationException if test modifies during iteration
for (String item : testSteps) {
    if (shouldSkip(item)) testSteps.remove(item);  // throws!
}

// CORRECT
Iterator<String> it = testSteps.iterator();
while (it.hasNext()) {
    if (shouldSkip(it.next())) it.remove();  // safe removal
}

// Java 8+ preferred
testSteps.removeIf(this::shouldSkip);

// For parallel test listeners (fail-safe)
List<String> failedTests = new CopyOnWriteArrayList<>(); // thread-safe, fail-safe
```

**When to use, and limits**

- **Use** `List` for ordered data, `Set` for membership and uniqueness, `Map` for lookups.
- **Avoid** `Map<String, Object>` for API bodies that have a stable shape; a record catches mistakes at compile time.
- **Limits:** `HashMap` and `HashSet` have no defined order, comparing as sets ignores duplicates, and none of the three basic types is thread-safe.

---

## 5. Generics & Type-Safe Test Utilities

> **Concept background:** [Java Reference 2.1 Generics & Type Erasure](Java_Complete_Reference.md#21-generics--type-erasure)

```java
// Generic page factory — no casting needed
public class PageFactory {
    public static <T extends BasePage> T create(Class<T> pageClass, WebDriver driver) {
        try {
            return pageClass.getDeclaredConstructor(WebDriver.class).newInstance(driver);
        } catch (Exception e) {
            throw new RuntimeException("Cannot create page: " + pageClass.getSimpleName(), e);
        }
    }
}
// Usage
LoginPage login = PageFactory.create(LoginPage.class, driver);

// Generic test data builder
public class TestDataBuilder<T> {
    private T entity;
    public TestDataBuilder(Supplier<T> factory) { this.entity = factory.get(); }
    public TestDataBuilder<T> with(Consumer<T> setter) { setter.accept(entity); return this; }
    public T build() { return entity; }
}
// Usage
User user = new TestDataBuilder<>(User::new)
    .with(u -> u.setName("John"))
    .with(u -> u.setEmail("john@test.com"))
    .build();

// Generic API response wrapper
public class ApiResponse<T> {
    private int statusCode;
    private T body;
    private String errorMessage;

    public void assertSuccess() {
        assertTrue(statusCode >= 200 && statusCode < 300,
            "Expected success but got: " + statusCode + " - " + errorMessage);
    }
    public T getBody() { return body; }
}
ApiResponse<OrderDto> response = apiClient.post("/orders", payload, OrderDto.class);
response.assertSuccess();
```

**When to use, and limits**

- **Use** generics for utilities that really work for many types: response wrappers, waits, builders.
- **Avoid** them when there is one type; a plain class is easier to read.
- **Limits:** type arguments are erased at run time, so `List<User>.class` does not exist; reflection-based creation fails only when the test runs. The `PageFactory` above shares its name with Selenium's class, so rename it in real code.

---

## 6. Enums for Test Configuration

> **Concept background:** [Java Reference 1.12 Enums](Java_Complete_Reference.md#112-enums)

Enums replace magic strings and provide compile-time safety across the framework.

```java
// Browser configuration: see the BrowserType enum in section 10.2

// Environment configuration
public enum Environment {
    QA  ("https://qa.example.com",   "qa_db",   "qa_user"),
    UAT ("https://uat.example.com",  "uat_db",  "uat_user"),
    PROD("https://example.com",      "prod_db", "prod_user");

    public final String baseUrl, dbName, dbUser;
    Environment(String baseUrl, String dbName, String dbUser) {
        this.baseUrl = baseUrl; this.dbName = dbName; this.dbUser = dbUser;
    }
}

// Test priority / severity
public enum TestPriority { P0_SMOKE, P1_CRITICAL, P2_REGRESSION, P3_EXPLORATORY }

// CI/CD driven selection
BrowserType browser = BrowserType.valueOf(
    System.getProperty("browser", "CHROME").toUpperCase());
Environment env = Environment.valueOf(
    System.getProperty("env", "QA").toUpperCase());

WebDriver driver   = browser.create(false);
String    baseUrl  = env.baseUrl;
```

**When to use, and limits**

- **Use** enums for a small, fixed set of choices known when the code is written.
- **Avoid** them for values that differ per team or change often, such as URLs and accounts; put those in configuration.
- **Limits:** adding a value means a code change, and `valueOf` throws on a mistyped input.

---

## 7. String Handling & Assertions

> **Concept background:** [Java Reference 1.8 String, StringBuilder, StringBuffer](Java_Complete_Reference.md#18-string-stringbuilder-stringbuffer) · [Java Reference 1.9 Wrapper Classes & Autoboxing / Unboxing](Java_Complete_Reference.md#19-wrapper-classes--autoboxing--unboxing)

### 7.1 Common String Operations in Test Code
```java
// == vs equals() — critical bug in test assertions
String expected = "Login Successful";
String actual   = page.getSuccessMessage();

// WRONG — may pass or fail randomly (reference comparison)
if (expected == actual) { ... }

// CORRECT — always use equals() for string comparison
assertTrue(actual.equals(expected));
assertEquals(actual, expected);   // TestNG order. JUnit is assertEquals(expected, actual)

// Case-insensitive comparison
assertEquals(actual.toLowerCase(), expected.toLowerCase());
assertTrue(actual.equalsIgnoreCase(expected));

// Contains check (partial match)
assertTrue(actual.contains("Successful"));
assertTrue(actual.startsWith("Login"));

// Trim before asserting (hidden spaces cause flakiness)
assertEquals(actual.trim(), expected.trim());
```

---

### 7.2 StringBuilder for Dynamic Test Data
```java
// Build dynamic test report message
StringBuilder report = new StringBuilder();
report.append("Test: ").append(testName).append("\n");
report.append("Status: ").append(status).append("\n");
report.append("Duration: ").append(durationMs).append("ms\n");

// Build dynamic SQL for test data lookup: append fixed text only, bind values as parameters
StringBuilder sql = new StringBuilder("SELECT * FROM orders WHERE 1=1");
List<Object> params = new ArrayList<>();
if (userId   != null) { sql.append(" AND user_id = ?");     params.add(userId); }
if (status   != null) { sql.append(" AND status = ?");      params.add(status); }
if (fromDate != null) { sql.append(" AND created_at >= ?"); params.add(fromDate); }

try (PreparedStatement ps = connection.prepareStatement(sql.toString())) {
    for (int i = 0; i < params.size(); i++) ps.setObject(i + 1, params.get(i));
    ResultSet rs = ps.executeQuery();
}
```

---

### 7.3 String.format / formatted() for Test Messages
```java
// Descriptive failure messages using formatted strings
String errorMsg = String.format(
    "Expected price [%s] but found [%s] for product [%s] on env [%s]",
    expectedPrice, actualPrice, productName, Environment.QA.baseUrl);
assertEquals(actualPrice, expectedPrice, errorMsg);

// Log entry generation
String logEntry = "%-20s | %-10s | %-8s | %s".formatted(
    testName, status, duration + "ms", timestamp);
```

**When to use, and limits**

- **Use** exact comparison by default; loosen it (trim, ignore case, contains) only where the requirement allows.
- **Avoid** building SQL or JSON by joining strings with values; use parameters and a serializer.
- **Limits:** `contains` can pass on a wrong message, and `toLowerCase()` depends on the default locale unless you pass `Locale.ROOT`.

---

## 8. Concurrency for Parallel Test Execution

> **Concept background:** [Java Reference 3.2 Creating Threads](Java_Complete_Reference.md#32-creating-threads) · [Java Reference 3.6 ExecutorService & Thread Pools](Java_Complete_Reference.md#36-executorservice--thread-pools) · [Java Reference 3.8 Concurrent Utilities](Java_Complete_Reference.md#38-concurrent-utilities) · [Java Reference 3.9 Deadlock](Java_Complete_Reference.md#39-deadlock)

### 8.1 Thread Lifecycle — Why It Matters for Tests
| State | Test Scenario |
|---|---|
| NEW | Thread created but `start()` not called |
| RUNNABLE | Test running in thread pool (TestNG parallel execution) |
| BLOCKED | Waiting for synchronized lock (e.g., shared DriverManager without ThreadLocal) |
| WAITING | `latch.await()` waiting for all setup tasks to finish |
| TIMED_WAITING | `Thread.sleep()`, `wait(timeout)` |
| TERMINATED | Test method finished (pass or fail) |

---

### 8.2 ThreadLocal — Core Pattern for Parallel Safety
The driver version is in [10.1](#101-singleton--drivermanager-thread-safe-per-thread). Apply the same rule to any other per-thread value: clear all of them after each test, even if one cleanup step fails.

```java
public class TestContext {
    private static final ThreadLocal<String> TEST_NAME = new ThreadLocal<>();

    public static void setTestName(String name) { TEST_NAME.set(name); }
    public static String getTestName()          { return TEST_NAME.get(); }

    public static void clear() {
        try {
            DriverManager.unload();
        } finally {
            TEST_NAME.remove();
        }
    }
}
```

---

### 8.3 ExecutorService for Parallel API Tests
```java
@Test
public void ordersAreAvailable() throws InterruptedException {
    ExecutorService pool = Executors.newFixedThreadPool(5);
    List<String> errors = new ArrayList<>();
    try {
        Map<String, Future<ApiResponse<OrderDto>>> futures = new LinkedHashMap<>();
        for (String orderId : orderIds) {
            futures.put(orderId, pool.submit(() -> apiClient.get("/orders/" + orderId, OrderDto.class)));
        }

        // collect every result, so one failure does not hide the others
        futures.forEach((orderId, future) -> {
            try {
                int status = future.get(10, TimeUnit.SECONDS).getStatusCode();
                if (status != 200) errors.add("Order " + orderId + " returned " + status);   // no body needed
            } catch (TimeoutException e) {
                errors.add("Order " + orderId + " timed out");
            } catch (ExecutionException e) {
                errors.add("Order " + orderId + " failed: " + e.getCause());
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
                errors.add("Interrupted while waiting for " + orderId);
            }
        });
    } finally {
        pool.shutdownNow();   // also runs when something above throws
    }
    assertTrue(errors.isEmpty(), "API errors:\n" + String.join("\n", errors));
}
```

---

### 8.4 CompletableFuture for Async API Testing
```java
// Parallel calls with timeout — clean and non-blocking
CompletableFuture<User>   userFuture   = CompletableFuture.supplyAsync(() -> apiClient.getUser(userId));
CompletableFuture<Order[]> orderFuture = CompletableFuture.supplyAsync(() -> apiClient.getOrders(userId));

CompletableFuture.allOf(userFuture, orderFuture)
    .orTimeout(10, TimeUnit.SECONDS)
    .thenRun(() -> {
        User    user   = userFuture.join();
        Order[] orders = orderFuture.join();
        assertEquals(orders[0].getUserId(), user.getId());
    })
    .exceptionally(ex -> { fail("Async test failed: " + ex.getMessage()); return null; })
    .join();
```

---

### 8.5 Semaphore — Throttle Parallel Tests
```java
// Allow max 3 parallel driver sessions to avoid resource exhaustion
private static final Semaphore driverPermits = new Semaphore(3);

@BeforeMethod
public void setUp() throws InterruptedException {
    driverPermits.acquire();
    DriverManager.setDriver(BrowserType.CHROME.create(false));
}

@AfterMethod(alwaysRun = true)
public void tearDown() {
    try {
        DriverManager.unload();
    } finally {
        driverPermits.release();   // a failed quit() must not lose the permit
    }
}
```

---

### 8.6 CountDownLatch — Wait for Parallel Setup
```java
// Seed test data in parallel before tests start
List<Runnable> seeders = List.of(this::seedUsers, this::seedProducts, this::seedOrders);
CountDownLatch setupLatch = new CountDownLatch(seeders.size());
Queue<Throwable> failures = new ConcurrentLinkedQueue<>();

for (Runnable seeder : seeders) {
    executor.submit(() -> {
        try {
            seeder.run();
        } catch (Throwable t) {
            failures.add(t);          // otherwise the error stays hidden inside the Future
        } finally {
            setupLatch.countDown();   // count down on failure too
        }
    });
}

assertTrue(setupLatch.await(30, TimeUnit.SECONDS), "Test data setup timed out after 30s");
assertTrue(failures.isEmpty(), "Seeding failed: " + failures);
```

---

### 8.7 volatile for Test Status Flags
```java
// In the listener class: static, because the listener and the tests are different objects;
// volatile, so every thread sees the change
public static volatile boolean stopTestExecution = false;

// Also in the listener — set from any thread
public void onTestFailure(ITestResult result) {
    if (isCriticalTest(result)) stopTestExecution = true;
}

// In BaseTest — check before each test
@BeforeMethod
public void checkGlobalStatus() {
    if (TestListener.stopTestExecution) throw new SkipException("Skipped: critical test failed upstream");
}
```

---

### 8.8 synchronized for Shared Test Resources
```java
public class ScreenshotManager {
    private static int screenshotCount = 0;

    public static synchronized String nextName(String testName) {
        return testName + "_" + (++screenshotCount) + "_" + System.currentTimeMillis() + ".png";
    }
}

// Or use AtomicInteger (lock-free, preferred)
private static final AtomicInteger counter = new AtomicInteger(0);
String name = testName + "_" + counter.incrementAndGet() + ".png";
```

**When to use, and limits**

- **Use** concurrency for independent, I/O-bound work such as API calls and data seeding.
- **Avoid** it inside a single UI flow: a `WebDriver` session is not safe to share between threads.
- **Limits:** failures surface only when you collect the result, every wait needs a timeout, and `volatile` gives visibility but not atomic updates.

---

## 9. Java 8+ for Clean Test Code

> **Concept background:** [Java Reference 4.1 Lambda Expressions](Java_Complete_Reference.md#41-lambda-expressions) · [Java Reference 4.4 Streams API](Java_Complete_Reference.md#44-streams-api) · [Java Reference 4.5 Optional (Java 8)](Java_Complete_Reference.md#45-optional-java-8)

### 9.1 Lambdas & Method References in Tests
```java
// Condition polling with lambda
waitUntil(() -> driver.findElements(By.cssSelector(".spinner")).isEmpty(), 10);

// Filter test data
List<User> activeAdmins = users.stream()
    .filter(u -> u.isActive() && u.hasRole("ADMIN"))
    .collect(Collectors.toList());

// Method reference for cleaner assertions
List<String> productNames = page.getProductElements().stream()
    .map(WebElement::getText)          // method reference
    .map(String::trim)
    .filter(Predicate.not(String::isEmpty))
    .collect(Collectors.toList());

assertTrue(productNames.contains("iPhone 15"));
```

---

### 9.2 Streams for Test Data Processing
```java
// Extract and assert on a specific field from API response list
List<OrderDto> orders = apiClient.getOrdersForUser(userId);

// Verify all orders belong to expected user
boolean allMatch = orders.stream()
    .allMatch(o -> o.getUserId().equals(userId));
assertTrue(allMatch, "Found orders belonging to other users");

// Find failed orders
List<String> failedOrderIds = orders.stream()
    .filter(o -> "FAILED".equals(o.getStatus()))
    .map(OrderDto::getId)
    .collect(Collectors.toList());
assertTrue(failedOrderIds.isEmpty(), "Failed orders: " + failedOrderIds);

// Group test results by status for report
Map<String, Long> resultSummary = testResults.stream()
    .collect(Collectors.groupingBy(TestResult::getStatus, Collectors.counting()));
// {PASSED=45, FAILED=3, SKIPPED=2}

// Sort products by price for validation
List<String> expectedOrder = products.stream()
    .sorted(Comparator.comparing(Product::getPrice))
    .map(Product::getName)
    .collect(Collectors.toList());
assertEquals(page.getProductNames(), expectedOrder, "Products not sorted by price");
```

---

### 9.3 Optional for Null-Safe Test Helpers
```java
// Avoid NPE in element text extraction
public Optional<String> getElementText(By locator) {
    try {
        return Optional.of(driver.findElement(locator).getText().trim());
    } catch (NoSuchElementException e) {
        return Optional.empty();
    }
}

// Usage — fail with clear message if element absent
String welcomeText = getElementText(By.id("welcome-msg"))
    .orElseThrow(() -> new AssertionError("Welcome message element not found"));
assertTrue(welcomeText.contains("Welcome"));

// OR use default
String title = getElementText(By.cssSelector("h1")).orElse("ELEMENT_MISSING");
assertNotEquals(title, "ELEMENT_MISSING", "Page title element missing");
```

---

### 9.4 Functional Interfaces for Test Utilities
```java
// Predicate — reusable test conditions
Predicate<Product> inStock       = p -> p.getQuantity() > 0;
Predicate<Product> affordable    = p -> p.getPrice() < 100.0;
Predicate<Product> highValue     = p -> p.getPrice() > 500.0 && inStock.test(p);
Predicate<Product> inStockAffordable = inStock.and(affordable);

// Function — test data transformations
Function<String, String> normalize = s -> s.trim().toLowerCase().replaceAll("\\s+", " ");
assertEquals(normalize.apply(actualTitle), normalize.apply(expectedTitle));

// Consumer — reusable action sequences (e.g., fill form fields)
Consumer<WebDriver> acceptCookies = d -> {
    try { d.findElement(By.id("cookie-accept")).click(); }
    catch (NoSuchElementException ignored) {}
};

// Supplier — lazy test data (only created if needed)
Supplier<User> testUser = () -> UserFactory.create()
    .withRole("ADMIN")
    .withEmail("admin_" + UUID.randomUUID() + "@test.com")   // unique in parallel runs
    .build();
```

---

### 9.5 var for Cleaner Test Code (Java 10+)
```java
// Verbose
List<Map<String, Object>> rows = objectMapper.readValue(body, new TypeReference<>() {});

// With var, name the full type on the right: List.class would give a raw, unchecked List
var responseList = objectMapper.readValue(body, new TypeReference<List<Map<String, Object>>>() {});
var productPage  = new ProductPage(DriverManager.getDriver());
var apiResponse  = apiClient.post("/checkout", payload, OrderDto.class);
```

**When to use, and limits**

- **Use** streams and lambdas to filter, map and group data.
- **Avoid** them for steps with side effects or checked exceptions; a loop is clearer and easier to debug.
- **Limits:** long chains give poor stack traces, `allMatch` is `true` for an empty stream (assert the size first), and `Optional` is meant for return values, not fields or parameters.

---

## 10. Design Patterns for Test Automation

> **Concept background:** [Design Patterns 1.1 Singleton Pattern](Java_Design_Patterns.md#11-singleton-pattern) · [Design Patterns 1.2 Factory Pattern](Java_Design_Patterns.md#12-factory-pattern) · [Design Patterns 1.3 Builder Pattern](Java_Design_Patterns.md#13-builder-pattern) · [Design Patterns 1.4 Strategy Pattern](Java_Design_Patterns.md#14-strategy-pattern) · [Design Patterns 1.5 Observer Pattern](Java_Design_Patterns.md#15-observer-pattern) · [Design Patterns 1.6 Template Method Pattern](Java_Design_Patterns.md#16-template-method-pattern) · [Design Patterns 1.7 Decorator Pattern](Java_Design_Patterns.md#17-decorator-pattern) · [Design Patterns 1.16 Facade Pattern](Java_Design_Patterns.md#116-facade-pattern)

### 10.1 Singleton — DriverManager (Thread-Safe per Thread)
**Problem:** Multiple instances of WebDriver per thread waste resources.
**Solution:** Singleton per thread using `ThreadLocal`.

```java
public class DriverManager {
    private static final ThreadLocal<WebDriver> DRIVER = new ThreadLocal<>();

    private DriverManager() {}  // prevent instantiation

    public static void setDriver(WebDriver driver) { DRIVER.set(driver); }
    public static WebDriver getDriver()            { return DRIVER.get(); }
    public static void unload() {
        try {
            Optional.ofNullable(DRIVER.get()).ifPresent(WebDriver::quit);
        } finally {
            DRIVER.remove();   // cleared even if quit() throws
        }
    }
}
```

Strictly, this is one instance **per thread**, not a classic singleton.

- **Use when:** each test thread needs its own WebDriver, API client or token, and passing it around is impractical.
- **Avoid when:** a test framework can hand the object to the test instead (a fixture or dependency injection).
- **Limitations:** a missed `unload()` leaks the browser, and pooled threads can see a stale value; work moved to another thread (parallel streams, `CompletableFuture`) does not see it.

---

### 10.2 Factory + Enum — Browser/Driver Creation
**Problem:** Tests shouldn't know how drivers are created; environment-specific config should be centralized.

```java
public enum BrowserType {
    CHROME {
        public WebDriver create(boolean headless) {
            return new ChromeDriver(chromeOptions(headless));
        }
    },
    FIREFOX {
        public WebDriver create(boolean headless) {
            return new FirefoxDriver(firefoxOptions(headless));
        }
    },
    EDGE {
        public WebDriver create(boolean headless) {
            return new EdgeDriver(edgeOptions(headless));
        }
    },
    REMOTE {
        public WebDriver create(boolean headless) {
            String name = System.getProperty("remote.browser", "chrome");
            Capabilities options = switch (name) {
                case "chrome"  -> chromeOptions(headless);
                case "firefox" -> firefoxOptions(headless);
                case "edge"    -> edgeOptions(headless);
                default -> throw new TestConfigException("Unknown remote.browser: " + name);
            };
            String gridUrl = ConfigLoader.get("grid.url");
            try {
                return new RemoteWebDriver(URI.create(gridUrl).toURL(), options);
            } catch (IllegalArgumentException | MalformedURLException e) {
                throw new TestConfigException("Invalid grid URL: " + gridUrl, e);
            }
        }
    };

    public abstract WebDriver create(boolean headless);

    // shared by local and remote runs, so both start the browser the same way
    static ChromeOptions chromeOptions(boolean headless) {
        ChromeOptions opts = new ChromeOptions();
        if (headless) opts.addArguments("--headless=new", "--no-sandbox");
        return opts;
    }
    static FirefoxOptions firefoxOptions(boolean headless) {
        FirefoxOptions opts = new FirefoxOptions();
        if (headless) opts.addArguments("-headless");
        return opts;
    }
    static EdgeOptions edgeOptions(boolean headless) {
        EdgeOptions opts = new EdgeOptions();
        if (headless) opts.addArguments("--headless=new");
        return opts;
    }
}

// BaseTest usage — driven by CI property
BrowserType type   = BrowserType.valueOf(System.getProperty("browser", "CHROME").toUpperCase());
boolean headless   = Boolean.parseBoolean(System.getProperty("headless", "false"));
WebDriver driver   = type.create(headless);
```

- **Use when:** the browser or environment is chosen at run time.
- **Avoid when:** the suite only ever runs one local browser.
- **Limitations:** a mistyped name fails only at run time; every new browser edits the enum, including the `REMOTE` switch.

---

### 10.3 Builder — Test Data Objects
**Problem:** Creating complex test entities with many optional fields leads to multiple constructors or hard-to-read setup code.

```java
public class UserTestData {
    private final String email;
    private final String password;
    private final String role;
    private final String firstName;
    private final boolean active;

    private UserTestData(Builder b) {
        this.email     = b.email;
        this.password  = b.password;
        this.role      = b.role;
        this.firstName = b.firstName;
        this.active    = b.active;
    }

    public static class Builder {
        private String email     = "test_" + UUID.randomUUID() + "@example.com";   // unique across threads
        private String password  = "Test@123";
        private String role      = "USER";
        private String firstName = "Test";
        private boolean active   = true;

        public Builder email(String e)      { this.email = e;     return this; }
        public Builder password(String p)   { this.password = p;  return this; }
        public Builder role(String r)       { this.role = r;       return this; }
        public Builder admin()              { this.role = "ADMIN"; return this; }
        public Builder inactive()           { this.active = false; return this; }

        public UserTestData build()         { return new UserTestData(this); }
    }
}

// Test usage
UserTestData admin   = new UserTestData.Builder().admin().email("admin@test.com").build();
UserTestData expired = new UserTestData.Builder().inactive().build();
```

- **Use when:** tests need valid objects and care about only one or two fields.
- **Avoid when:** the object has two or three fields; a `record` is enough.
- **Limitations:** much boilerplate without Lombok; defaults can drift from what the application accepts; reusing one builder carries values into the next object.

---

### 10.4 Strategy — Test Flows / Authentication
**Problem:** Different user types follow different login flows; test shouldn't know which strategy to use.

```java
public interface AuthStrategy {
    void authenticate(WebDriver driver, String username, String password);
}

public class StandardLoginStrategy implements AuthStrategy {
    public void authenticate(WebDriver driver, String username, String password) {
        new LoginPage(driver).loginAs(username, password);
    }
}

public class SSOLoginStrategy implements AuthStrategy {
    public void authenticate(WebDriver driver, String username, String password) {
        new SSOPage(driver).loginWithSSO(username, password);
    }
}

public class ApiTokenStrategy implements AuthStrategy {
    private final AuthApiClient apiClient;

    public ApiTokenStrategy(AuthApiClient apiClient) { this.apiClient = apiClient; }

    public void authenticate(WebDriver driver, String username, String password) {
        String token = apiClient.getToken(username, password);
        // the browser must already be on the application's domain, or the cookie is rejected
        driver.manage().addCookie(new Cookie("auth_token", token));
        driver.navigate().refresh();
    }
}

// BaseTest — picks strategy from config
AuthStrategy auth = AuthStrategyFactory.get(ConfigLoader.get("auth.type"));
auth.authenticate(driver, testUser.getEmail(), testUser.getPassword());
```

- **Use when:** the same test must run with different login methods, environments or data sources.
- **Avoid when:** there is only one way to log in.
- **Limitations:** all strategies share one signature, although some need less; the cookie shortcut skips the login UI, so keep separate tests for that; the cookie name and storage depend on the application.

---

### 10.5 Observer/Listener — Reporting & Screenshots
**Problem:** Screenshot capture on failure, Extent/Allure report updates should happen automatically without test code changes.

```java
// TestNG ITestListener implementation
public class TestListener implements ITestListener {

    @Override
    public void onTestFailure(ITestResult result) {
        // Auto screenshot on failure
        String screenshotPath = ScreenshotUtil.capture(
            DriverManager.getDriver(), result.getName());

        // Auto attach to report
        ExtentTestManager.getTest()
            .fail(result.getThrowable())
            .addScreenCaptureFromPath(screenshotPath);
    }

    // No startTest() here: TestNG calls onTestStart after @BeforeMethod, and BaseTest.setUp (10.6)
    // has already started the report entry. Starting it twice would create two entries.

    @Override
    public void onTestSuccess(ITestResult result) {
        ExtentTestManager.getTest().pass("Test passed");
    }

    @Override
    public void onFinish(ITestContext context) {
        ExtentReportManager.flush();
    }
}

// Apply listener at suite level
// @Listeners(TestListener.class)  on BaseTest, OR in testng.xml:
// <listeners><listener class-name="com.framework.listeners.TestListener"/></listeners>
```

- **Use when:** reporting, screenshots or notifications must happen for every test without test code.
- **Avoid when:** the action is part of what one test checks; put it in the test.
- **Limitations:** the flow is hidden and order between listeners is easy to get wrong; take the screenshot before teardown quits the driver; listener state must be thread-safe in parallel runs.

---

### 10.6 Template Method — BaseTest Lifecycle
**Problem:** Every test needs setup and teardown. Without a template, code is duplicated in each test class.

```java
public abstract class BaseTest {

    // Template — defines fixed skeleton of test lifecycle
    @BeforeSuite
    public final void globalSetup() {
        ExtentReportManager.init();
        ConfigLoader.get("base.url");   // loads the file, so a bad config fails before any test
    }

    @BeforeMethod
    public final void setUp(Method method) {
        ExtentTestManager.startTest(method.getName());   // first, so setup steps are reported too
        String browser = ConfigLoader.get("browser").toUpperCase();
        WebDriver driver = BrowserType.valueOf(browser).create(isHeadless());
        DriverManager.setDriver(driver);
        DriverManager.getDriver().get(ConfigLoader.get("base.url"));
        doBeforeMethod(method);     // hook for subclass customization
    }

    @AfterMethod(alwaysRun = true)
    public final void tearDown(ITestResult result) {
        try {
            doAfterMethod(result);  // hook
        } finally {                 // runs even if the hook throws, so no browser is left open
            DriverManager.unload();
            ExtentTestManager.endTest(result);
        }
    }

    // Hook methods — subclasses override selectively
    protected void doBeforeMethod(Method method) { }
    protected void doAfterMethod(ITestResult result) { }
    protected boolean isHeadless() {
        return Boolean.parseBoolean(ConfigLoader.get("headless"));
    }

    // entry points, so test classes never handle the driver themselves
    protected LoginPage loginPage()       { return new LoginPage(DriverManager.getDriver()); }
    protected CheckoutFlow checkoutFlow() { return new CheckoutFlow(DriverManager.getDriver()); }
}
```

- **Use when:** every test class needs the same setup and teardown order.
- **Avoid when:** tests need different combinations of resources; use fixtures or extensions instead.
- **Limitations:** base classes grow into catch-alls; a class has only one parent; API tests should not inherit browser setup.

---

### 10.7 Decorator — Logging & Screenshots around WebDriver
**Problem:** Add logging and screenshots to WebDriver actions without changing any test or page class.

Selenium ships the decorator: `EventFiringDecorator` wraps the driver and calls your `WebDriverListener`. Do not hand-write a class that only `implements WebDriver`: code that casts it to `TakesScreenshot` or `JavascriptExecutor` then fails.

```java
public class LoggingListener implements WebDriverListener {
    private final WebDriver raw;    // the undecorated driver, so the screenshot is not intercepted again

    public LoggingListener(WebDriver raw) { this.raw = raw; }

    @Override
    public void beforeGet(WebDriver driver, String url) {
        ExtentTestManager.getTest().info("Navigating to: " + url);
    }

    @Override
    public void onError(Object target, Method method, Object[] args, InvocationTargetException e) {
        ScreenshotUtil.capture(raw, "failed_" + method.getName());
    }
}

// Usage
WebDriver raw    = BrowserType.CHROME.create(false);
WebDriver driver = new EventFiringDecorator<>(new LoggingListener(raw)).decorate(raw);
DriverManager.setDriver(driver);
```

- **Use when:** logging, timing or screenshots apply to every driver action.
- **Avoid when:** only one page needs it; or for waits and retries, which belong in explicit waits where the intent is visible.
- **Limitations:** `onError` also fires for exceptions that a wait catches and retries, so it can take many screenshots; logs get noisy; stack traces get deeper.

---

### 10.8 Page Object Model (POM) Full Example
```java
// Page class hierarchy
BasePage
  └── LoginPage
  └── DashboardPage
  └── ProductPage
        └── ProductDetailPage

// Test
public class AddToCartTest extends BaseTest {

    @Test(description = "User can add in-stock product to cart")
    public void addProductToCartTest() {
        int cartCount = loginPage()          // from BaseTest
            .loginAs("user@test.com", "Pass@123")
            .goToProducts()
            .searchFor("iPhone 15")
            .openFirstResult()
            .addToCart()
            .getCartItemCount();

        assertEquals(cartCount, 1, "Cart should have 1 item after adding product");
    }
}
```

- **Use when:** several tests use the same screens, so a UI change should be fixed in one place.
- **Avoid when:** testing an API, or writing a throwaway script.
- **Limitations:** page classes grow large (split into components); long chains break when a step can lead to two pages; assertions inside pages make them hard to reuse.

---

### 10.9 Facade — Multi-page Flows
**Problem:** Many tests repeat the same steps across pages only to reach the point they want to check.

```java
public class CheckoutFlow {
    private final WebDriver driver;

    public CheckoutFlow(WebDriver driver) { this.driver = driver; }

    // one call for the steps many tests share; page objects still do the work
    public int addFirstMatchToCart(String user, String password, String product) {
        return new LoginPage(driver)
            .loginAs(user, password)
            .goToProducts()
            .searchFor(product)
            .openFirstResult()
            .addToCart()
            .getCartItemCount();
    }
}

// Test (in a class that extends BaseTest)
int count = checkoutFlow()
    .addFirstMatchToCart("user@test.com", "Pass@123", "iPhone 15");
```

- **Use when:** the same journey is setup for many tests.
- **Avoid when:** the journey is the thing under test, or an API call can create the state faster.
- **Limitations:** flows can grow into god classes with many flags; one broken step fails every test that uses the flow; the failing step is less obvious.

---

## 11. Spring Boot for API & Integration Testing

> **Concept background:** [Spring Boot 1.1 IoC & Dependency Injection](Spring_Boot_Reference.md#11-ioc--dependency-injection) · [Spring Boot 1.3 Spring MVC REST API](Spring_Boot_Reference.md#13-spring-mvc-rest-api) · [Spring Boot 1.4 Spring Data JPA](Spring_Boot_Reference.md#14-spring-data-jpa)

> **Versions:** `@MockitoBean` needs Spring Framework 6.2 (Spring Boot 3.4) or later and replaces `@MockBean`, which Spring Boot 4 removed. On Boot 4, `TestRestTemplate` also needs `@AutoConfigureTestRestTemplate` and the `spring-boot-resttestclient` and `spring-boot-restclient` test dependencies, and several test annotations moved packages. See the [Spring Boot 4.0 migration guide](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.0-Migration-Guide).

### 11.1 @SpringBootTest — Integration Testing
```java
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@TestPropertySource(locations = "classpath:test-application.properties")
public class OrderApiIntegrationTest {

    @Autowired
    private TestRestTemplate restTemplate;  // auto-wired test HTTP client

    @Autowired
    private OrderRepository orderRepository;

    @BeforeEach
    public void setUp() {
        orderRepository.deleteAll();  // clean state before each test
    }

    @Test
    public void createOrder_returnsCreated() {
        OrderRequest request = new OrderRequest("PROD001", 2, "user123");

        ResponseEntity<OrderResponse> response = restTemplate.postForEntity(
            "/api/orders", request, OrderResponse.class);

        assertEquals(HttpStatus.CREATED, response.getStatusCode());
        assertNotNull(response.getBody().getOrderId());
        assertEquals("PENDING", response.getBody().getStatus());
    }
}
```

---

### 11.2 @MockitoBean — Mocking Dependencies in Spring Tests
```java
@SpringBootTest
public class OrderServiceTest {

    @MockitoBean
    private PaymentService paymentService;  // replaces real PaymentService bean

    @MockitoBean
    private InventoryService inventoryService;

    @Autowired
    private OrderService orderService;      // the service under test

    @Test
    public void placeOrder_whenPaymentFails_throwsException() {
        when(inventoryService.isAvailable("PROD001", 1)).thenReturn(true);
        when(paymentService.charge(any())).thenThrow(new PaymentException("Card declined"));

        assertThrows(OrderException.class,
            () -> orderService.placeOrder(new OrderRequest("PROD001", 1, "user1")));

        verify(inventoryService, never()).reserve(any());  // reservation skipped on payment failure
    }
}
```

---

### 11.3 @DataJpaTest — Repository Testing
```java
@DataJpaTest   // loads only JPA layer — fast, no web layer
@AutoConfigureTestDatabase(replace = AutoConfigureTestDatabase.Replace.ANY)  // H2 in-memory
public class UserRepositoryTest {

    @Autowired
    private UserRepository userRepository;

    @Test
    public void findByEmail_returnsUser() {
        User saved = userRepository.save(new User("john@test.com", "John", "ACTIVE"));

        Optional<User> found = userRepository.findByEmail("john@test.com");

        assertTrue(found.isPresent());
        assertEquals("John", found.get().getName());
    }
}
```

---

### 11.4 @Transactional in Tests — Automatic Rollback
```java
@SpringBootTest
@Transactional  // each test method runs in a transaction that rolls back on completion
public class ProductServiceTest {

    @Autowired private ProductService productService;
    @Autowired private ProductRepository productRepository;
    @Autowired private EntityManager entityManager;   // jakarta.persistence

    @Test
    public void updatePrice_persistsChange() {
        Product p = productRepository.save(new Product("Widget", 10.00));

        productService.updatePrice(p.getId(), 15.00);

        entityManager.flush();   // send the pending SQL to the database
        entityManager.clear();   // forget cached objects, so the next read really queries

        Product updated = productRepository.findById(p.getId()).orElseThrow();
        assertEquals(15.00, updated.getPrice());
        // Transaction rolls back after test — DB left clean
    }
}
```

Without the flush and clear, `findById` returns the object already held in memory, so the test can pass although nothing reached the database. Rollback also does not undo work done on another thread, such as requests to a `RANDOM_PORT` server.

---

### 11.5 @WebMvcTest — Controller Layer Testing
```java
@WebMvcTest(OrderController.class)  // loads ONLY web layer
public class OrderControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private OrderService orderService;

    @Test
    public void getOrder_returns200WithBody() throws Exception {
        OrderDto dto = new OrderDto("ORD001", "DELIVERED", 250.00);
        when(orderService.findById("ORD001")).thenReturn(dto);

        mockMvc.perform(get("/api/orders/ORD001")
                   .contentType(MediaType.APPLICATION_JSON))
               .andExpect(status().isOk())
               .andExpect(jsonPath("$.orderId").value("ORD001"))
               .andExpect(jsonPath("$.status").value("DELIVERED"))
               .andExpect(jsonPath("$.amount").value(250.00));
    }

    @Test
    public void createOrder_withInvalidBody_returns400() throws Exception {
        mockMvc.perform(post("/api/orders")
                   .contentType(MediaType.APPLICATION_JSON)
                   .content("{}"))  // missing required fields
               .andExpect(status().isBadRequest());
    }
}
```

---

### 11.6 REST API Structure — What SDETs Need to Know for API Testing
```java
// Understanding controller structure helps design API tests
@RestController
@RequestMapping("/api/v1/products")
public class ProductController {

    @GetMapping                                    // GET /api/v1/products
    public List<ProductDto> getAll() { ... }

    @GetMapping("/{id}")                           // GET /api/v1/products/123
    public ResponseEntity<ProductDto> getById(@PathVariable Long id) { ... }

    @PostMapping                                   // POST /api/v1/products
    public ResponseEntity<ProductDto> create(
        @Valid @RequestBody ProductRequest req) { ... }

    @PutMapping("/{id}")                           // PUT /api/v1/products/123
    public ProductDto update(@PathVariable Long id,
                             @RequestBody ProductRequest req) { ... }

    @DeleteMapping("/{id}")                        // DELETE /api/v1/products/123
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void delete(@PathVariable Long id) { ... }

    @GetMapping("/search")                         // GET /api/v1/products/search?category=electronics
    public Page<ProductDto> search(
        @RequestParam String category,
        @RequestParam(defaultValue = "0") int page,
        @RequestParam(defaultValue = "10") int size) { ... }
}
```

**HTTP status codes for test assertions:**

| Status | Meaning | When to Assert |
|---|---|---|
| 200 OK | Success (GET) | Successful retrieval |
| 201 Created | Resource created | POST creates entity |
| 204 No Content | Success, no body | DELETE, some PUT |
| 400 Bad Request | Invalid input | Missing fields, validation fail |
| 401 Unauthorized | Not authenticated | Missing/invalid auth token |
| 403 Forbidden | Authenticated but no permission | Wrong role access |
| 404 Not Found | Resource missing | Get non-existent ID |
| 409 Conflict | State conflict | Duplicate creation |
| 422 Unprocessable | Semantic validation fail | Business rule violation |
| 500 Server Error | Unexpected server error | Should never appear in happy path |

**When to use, and limits**

- **Use** slice tests (`@WebMvcTest`, `@DataJpaTest`) for one layer, and `@SpringBootTest` for a few wiring checks.
- **Avoid** Spring altogether for plain business logic, and avoid mocking the class under test.
- **Limits:** each different set of mocks and properties builds another context and slows the suite; H2 does not behave exactly like the production database.

---

## 12. Modern Java for Test Code (Java 17 and 21)

> **Why this matters at senior level:** interviewers expect you to know what changed after Java 8, and to use it where it removes code. LTS versions to know: 11, 17, 21, 25.

### 12.1 Records for Test Data and DTOs
A record is an immutable data carrier: constructor, accessors, `equals`, `hashCode` and `toString` are generated.

```java
public record OrderRequest(String sku, int quantity, String currency) {
    public OrderRequest {                       // compact constructor: validate once
        if (quantity <= 0) throw new IllegalArgumentException("quantity must be > 0");
    }
    public OrderRequest withQuantity(int q) { return new OrderRequest(sku, q, currency); }
}

record ApiResult(int status, String body, long millis) {}
```

**Use for:** request/response DTOs, expected-value objects, parameter rows. **Avoid for:** objects that need mutation or inheritance. Jackson 2.12+ serialises records directly.

### 12.2 Sealed Types, Switch Expressions and Pattern Matching
```java
sealed interface StepResult permits Passed, Failed, Skipped {}
record Passed(long millis) implements StepResult {}
record Failed(String reason, Throwable cause) implements StepResult {}
record Skipped(String why) implements StepResult {}

static String describe(StepResult r) {
    return switch (r) {                         // exhaustive: compiler flags a missing case
        case Passed p  -> "ok in " + p.millis() + " ms";
        case Failed f  -> "FAILED: " + f.reason();
        case Skipped s -> "skipped: " + s.why();
    };
}
```
Switch pattern matching is final in Java 21. Record patterns (`case Failed(var reason, var cause)`) are also final in 21.

### 12.3 Text Blocks and `var`
```java
String payload = """
    {
      "sku": "%s",
      "quantity": %d
    }
    """.formatted(sku, qty);                    // readable JSON without escape noise
```
Use `var` only where the type is obvious from the right-hand side.

### 12.4 Virtual Threads (Java 21)
Virtual threads are cheap JVM-managed threads. They help **blocking I/O** workloads, which is what API and load-style tests are.

```java
try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
    List<Future<ApiResult>> futures = ids.stream()
        .map(id -> executor.submit(() -> client.get("/orders/" + id)))
        .toList();
    for (var f : futures) assertThat(f.get().status()).isEqualTo(200);
}                                               // close() waits for all tasks
```

| Question | Answer |
|---|---|
| Does it speed up CPU-bound work? | No. It only removes the cost of waiting on I/O. |
| Do I still need a limit? | Yes. A million virtual threads can still overwhelm the system under test, so use a `Semaphore` (see §8.5). |
| Pitfall | Pinning: on Java 21 to 23, blocking inside `synchronized` pins the carrier thread, so prefer `ReentrantLock` there. Java 24 removed this (JEP 491), so Java 25 is not affected. |
| `ThreadLocal` | Still works, but per-virtual-thread state is costly at large counts. Prefer passing context explicitly. |
| Status | Structured concurrency (`StructuredTaskScope`) is a preview API in 21 and still in preview in 25. Do not rely on it in production code. |

### 12.5 Interview Questions
- **Records vs Lombok `@Value`?** Records are a language feature with no annotation processor and are safe for pattern matching. Lombok still helps with builders and mutable classes.
- **When would you not upgrade the framework's Java version?** When a dependency, the Selenium Grid image or the CI agent pins an older JDK. The answer is to test in a matrix, not to guess.
- **Platform threads vs virtual threads for a test runner?** Test runners parallelise at class or method level with a bounded pool, so virtual threads matter mainly inside a test that fans out many blocking calls.

---

## 13. Test Libraries: JUnit 5, Mockito and AssertJ

### 13.1 JUnit 5 (Jupiter) for Framework Builders

> **Versions:** JUnit 6 is the current major version (6.1.3 in December 2026). It needs Java 17 or later and Surefire/Failsafe 3.0 or later. It keeps the Jupiter API and the `org.junit.jupiter` packages, so the code below works on both. On Java 8 or 11, stay on 5.14.x. See the [JUnit 6.0.0 release notes](https://docs.junit.org/6.0.0/release-notes/).

```java
@ExtendWith(ApiClientExtension.class)           // replaces JUnit 4 @Rule/@RunWith
class OrderApiTest {

    @BeforeAll static void warmUp() { /* once per class */ }

    @ParameterizedTest(name = "{0} -> {1}")
    @CsvSource({"STANDARD, 5", "EXPRESS, 2"})
    void deliveryDays(String tier, int days, ApiClient api) {
        assertThat(api.quote(tier).days()).isEqualTo(days);
    }

    @Tag("smoke") @Test void healthIsUp(ApiClient api) { /* ... */ }

    @RepeatedTest(3) void idempotentCreate(ApiClient api) { /* ... */ }
}
```

**Custom extension** (the equivalent of a TestNG listener plus a fixture):
```java
public class ApiClientExtension implements ParameterResolver, AfterEachCallback, TestWatcher {
    @Override public boolean supportsParameter(ParameterContext p, ExtensionContext c) {
        return p.getParameter().getType() == ApiClient.class;
    }
    @Override public Object resolveParameter(ParameterContext p, ExtensionContext c) {
        return c.getStore(ExtensionContext.Namespace.GLOBAL)
                .getOrComputeIfAbsent("client", k -> new ApiClient(Config.load()));
    }
    @Override public void testFailed(ExtensionContext c, Throwable cause) {
        Artifacts.attach(c.getDisplayName(), cause);
    }
    @Override public void afterEach(ExtensionContext c) { /* cleanup created data */ }
}
```

**Parallel execution** (`src/test/resources/junit-platform.properties`):
```properties
junit.jupiter.execution.parallel.enabled=true
junit.jupiter.execution.parallel.mode.default=concurrent
junit.jupiter.execution.parallel.config.strategy=fixed
junit.jupiter.execution.parallel.config.fixed.parallelism=4
```
Guard shared resources with `@ResourceLock("db")` or `@Execution(SAME_THREAD)`.

**JUnit 5 vs TestNG:**

| Concern | JUnit 5 | TestNG |
|---|---|---|
| Extensibility | Extension model, composable | Listeners, `IInvokedMethodListener` |
| Data-driven | `@ParameterizedTest` and sources | `@DataProvider` (more flexible, can return objects lazily) |
| Dependencies and groups | Tags; no `dependsOnMethods` | `groups`, `dependsOnMethods` |
| Retry | Needs an extension or a plugin such as `junit-pioneer` | `IRetryAnalyzer` built in |
| Suite config | `junit-platform.properties`, Gradle/Maven filters | `testng.xml` |
| Ecosystem | Default in Spring Boot and most new tooling | Common in older Selenium suites |

**Position to take:** choose JUnit Jupiter for new JVM suites (JUnit 6 on Java 17+, otherwise 5.14.x) because of the ecosystem, and keep TestNG where `testng.xml`, groups and `DataProvider` are already load-bearing. Migrate by module, not by big bang.

### 13.2 Mockito
```java
@ExtendWith(MockitoExtension.class)             // strict stubs: unused stubbing fails the test
class PaymentServiceTest {
    @Mock PaymentGateway gateway;
    @InjectMocks PaymentService service;
    @Captor ArgumentCaptor<ChargeRequest> captor;

    @Test void chargesOnceWithRoundedAmount() {
        when(gateway.charge(any())).thenReturn(new ChargeResult("ok"));

        service.pay("C1", new BigDecimal("10.005"));

        verify(gateway, times(1)).charge(captor.capture());
        assertThat(captor.getValue().amount()).isEqualByComparingTo("10.01");
        verifyNoMoreInteractions(gateway);
    }

    @Test void retriesOnTimeout() {
        when(gateway.charge(any()))
            .thenThrow(new GatewayTimeoutException())   // unchecked: Mockito rejects undeclared checked exceptions
            .thenReturn(new ChargeResult("ok"));    // consecutive stubbing
        assertThat(service.pay("C1", BigDecimal.TEN).status()).isEqualTo("ok");
    }
}
```

| Rule | Reason |
|---|---|
| Mock **boundaries you own** (gateway interface), not value objects or types you do not own | Mocking third-party types couples the test to their internals. |
| Prefer a **fake** (in-memory implementation) over a mock when behaviour matters | Mocks verify interactions; fakes verify outcomes and survive refactors. |
| `spy` only for legacy code you cannot restructure | Spies hide design problems. |
| `mockStatic` / `mockConstruction` are last resorts | They signal a missing seam. |
| Never mock the system under test | The test would pass without exercising real code. |

### 13.3 AssertJ
```java
assertThat(order.items())
    .hasSize(2)
    .extracting(Item::sku)
    .containsExactlyInAnyOrder("A1", "B2");

assertThat(actual).usingRecursiveComparison()
    .ignoringFields("id", "createdAt")
    .isEqualTo(expected);                       // field-by-field, ignores generated values

assertThatThrownBy(() -> service.pay("C1", BigDecimal.ZERO))
    .isInstanceOf(IllegalArgumentException.class)
    .hasMessageContaining("amount");

SoftAssertions.assertSoftly(s -> {              // report every failure, not only the first
    s.assertThat(resp.status()).isEqualTo(201);
    s.assertThat(resp.header("Location")).isNotBlank();
    s.assertThat(resp.body().id()).isPositive();
});
```
**Why AssertJ over Hamcrest or raw asserts:** fluent IDE discovery, better failure messages, `usingRecursiveComparison`, soft assertions and Awaitility-friendly `satisfies`. Write **custom assertions** (`assertThat(order).isShipped()`) for domain checks used in many tests.

### 13.4 Awaitility for Asynchronous Checks
```java
await().atMost(Duration.ofSeconds(10)).pollInterval(Duration.ofMillis(250))
       .untilAsserted(() -> assertThat(api.getOrder(id).status()).isEqualTo("SHIPPED"));
```
This replaces `Thread.sleep`. It is the Java equivalent of Playwright's `expect.poll`.

### 13.5 Interview Questions
- **Mock, stub, spy, fake, dummy: what is the difference?** A dummy fills a parameter; a stub returns canned answers; a mock verifies interactions; a spy wraps the real object; a fake is a working lightweight implementation.
- **Why do strict stubs matter?** Unused stubs mean the test no longer exercises what you think. Failing on them keeps tests honest.
- **How do you stop assertion libraries from hiding the first failure?** Soft assertions for several independent checks on one response; plain fail-fast for dependent checks.

---

## 14. Build Tools, Dependencies and Logging

### 14.1 Maven for a Shared Test Framework
```xml
<dependencyManagement>
  <dependencies>
    <dependency>                                 <!-- BOM: one place to pick versions -->
      <groupId>org.junit</groupId><artifactId>junit-bom</artifactId>
      <version>6.1.3</version><type>pom</type><scope>import</scope>
    </dependency>
  </dependencies>
</dependencyManagement>

<build><plugins>
  <plugin>                                        <!-- unit and component tests -->
    <artifactId>maven-surefire-plugin</artifactId>
    <version>3.5.6</version>                      <!-- pin it: the 2.12.4 default in older Maven skips Jupiter tests and still passes -->
  </plugin>
  <plugin>                                        <!-- integration tests, runs in `verify` -->
    <artifactId>maven-failsafe-plugin</artifactId>
    <version>3.5.6</version>
    <executions><execution><goals><goal>integration-test</goal><goal>verify</goal></goals></execution></executions>
  </plugin>
  <plugin>                                        <!-- fail the build on version conflicts -->
    <artifactId>maven-enforcer-plugin</artifactId>
    <version>3.7.0</version>
    <executions><execution><goals><goal>enforce</goal></goals>
      <configuration><rules><dependencyConvergence/></rules></configuration></execution></executions>
  </plugin>
</plugins></build>
```

Parallel settings depend on the test engine. For JUnit 5 and 6, use `junit-platform.properties` ([13.1](#131-junit-5-jupiter-for-framework-builders)); Surefire's `<parallel>` and `<threadCount>` apply to TestNG and JUnit 4.

| Skill | Command or practice |
|---|---|
| See why a version was chosen | `mvn dependency:tree -Dverbose` |
| Find unused or undeclared dependencies | `mvn dependency:analyze` |
| Run a subset | `-Dtest=OrderApiTest#create*`, `-Dgroups=smoke` |
| Multi-module framework | Parent POM with `dependencyManagement`; modules `core`, `ui`, `api`, `tests` |
| Publish the shared library | Version it with semver and release to an internal repository so teams pin a version |

### 14.2 Gradle in One Page
```kotlin
// build.gradle.kts
import org.gradle.api.tasks.testing.logging.TestExceptionFormat

tasks.test {
    useJUnitPlatform { includeTags("smoke") }
    maxParallelForks = (Runtime.getRuntime().availableProcessors() / 2).coerceAtLeast(1)   // 0 is rejected
    systemProperty("env", System.getProperty("env", "stage"))
    testLogging { events("failed"); exceptionFormat = TestExceptionFormat.FULL }
}
```
```toml
# gradle/libs.versions.toml (version catalog: one source of truth for versions)
[versions]
junit = "6.1.3"
[libraries]
junit-jupiter = { module = "org.junit.jupiter:junit-jupiter", version.ref = "junit" }
```
**Maven vs Gradle:** Maven is convention-first and predictable. Gradle is faster on large builds thanks to incremental builds, the build cache and parallel project execution, but it is easier to write unreadable build logic. Pick what the organisation already runs unless build time is a measured problem.

### 14.3 Dependency Hygiene (Architect Concern)
- **Conflicts:** transitive versions of Jackson, Guava or Netty clash with Selenium and Spring. Use a BOM and `dependencyConvergence`.
- **Supply chain:** automate updates with Dependabot or Renovate, scan with OWASP Dependency-Check, and generate an SBOM (CycloneDX).
- **Reproducibility:** pin plugin versions and lock files so a test run from last month can be reproduced.

### 14.4 Logging in Test Code (SLF4J and Logback)
```java
private static final Logger log = LoggerFactory.getLogger(OrderApiTest.class);

@BeforeEach void tag(TestInfo info) {
    MDC.put("test", info.getDisplayName());               // correlate every log line to a test
    MDC.put("correlationId", UUID.randomUUID().toString());
}
@AfterEach void clear() { MDC.clear(); }                  // threads are reused in pools

log.info("created order id={} total={}", id, total);      // parameterised: no string concat cost
```
```xml
<!-- logback-test.xml: JSON to stdout so CI log tools can index it -->
<appender name="JSON" class="ch.qos.logback.core.ConsoleAppender">
  <encoder class="net.logstash.logback.encoder.LogstashEncoder"/>
</appender>
```

| Rule | Why |
|---|---|
| Use an SLF4J **facade**, one backend (Logback) | Libraries bring different loggers; the facade avoids duplicate bindings. |
| Never log tokens, passwords or full card numbers | Test logs are archived and widely readable. See [Security Testing 20](SDET_Security_Testing.md#20-security-of-the-test-framework). |
| MDC for test name and correlation ID | Needed to read interleaved output from parallel tests. Always clear it. |
| Log at INFO for steps, DEBUG for payloads; attach request and response on **failure** only | Keeps CI output readable and cheap. |
| Send the correlation ID as a header | Lets you follow the test into service traces ([Observability 4.1](SDET_Observability.md#41-correlation-tie-every-test-to-its-telemetry)). |

### 14.5 Interview Questions
- **Two dependencies need different versions of the same library. What do you do?** Inspect with `dependency:tree`, align through the BOM or an explicit `dependencyManagement` entry, then enforce convergence so it cannot regress. If the versions are incompatible, isolate one in a separate module or classloader.
- **Why does logging get confusing under parallel execution, and how do you fix it?** Output interleaves. Put test name and correlation ID in MDC, clear it after each test, and emit structured logs.
- **Surefire vs Failsafe?** Surefire runs unit tests in `test`. Failsafe runs integration tests in `integration-test` and still lets `post-integration-test` teardown run before `verify` fails the build.

---

## 15. Test Architect — Moved

The Lead SDET / Test Architect topics that used to live here now have their own files:

- [SDET_Framework_Design.md](SDET_Framework_Design.md): test pyramid and strategy, test data management, Testcontainers, observability, test code quality (SOLID), microservices testing, framework design principles.
- [SDET_Automation_Reference.md](SDET_Automation_Reference.md): BDD/Cucumber, REST Assured, CI/CD, cloud and grid testing, performance testing.


*Document covers SDET → Senior SDET scope. Section 15 links to the Lead SDET → Test Architect material.*
