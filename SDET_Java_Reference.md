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

**Why it matters in SDET:** If the locator changes, you update ONE place. Tests never break due to locator changes — they break only when actual behavior changes.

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
    protected WebDriver driver;

    @BeforeMethod
    public void setUp() {
        driver = BrowserFactory.createDriver(BrowserType.CHROME);
        DriverManager.setDriver(driver);
    }

    @AfterMethod
    public void tearDown() {
        DriverManager.unload();
    }
}

public class LoginTest extends BaseTest {
    @Test
    public void validLoginTest() {
        new LoginPage(DriverManager.getDriver())
            .loginAs("admin", "secret123")
            .verifyWelcomeMessage("Welcome, Admin");
    }
}
```

---

### 1.4 Polymorphism — Strategy for Multiple Environments/Browsers
Runtime polymorphism lets tests run against different implementations (browsers, environments, auth types) without changing test code.

```java
interface Browser {
    WebDriver create();
}

class ChromeBrowser implements Browser {
    public WebDriver create() {
        ChromeOptions opts = new ChromeOptions();
        opts.addArguments("--headless");
        return new ChromeDriver(opts);
    }
}

class FirefoxBrowser implements Browser {
    public WebDriver create() { return new FirefoxDriver(); }
}

// Polymorphic usage — test doesn't know which browser
Browser browser = switch (System.getProperty("browser", "chrome")) {
    case "firefox" -> new FirefoxBrowser();
    default        -> new ChromeBrowser();
};
WebDriver driver = browser.create();
```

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

---

## 2. Static, ThreadLocal & Parallel Test Safety

> **Concept background:** [Java Reference 1.5 Static vs Instance Members](Java_Complete_Reference.md#15-static-vs-instance-members) · [Java Reference 3.3 Synchronization](Java_Complete_Reference.md#33-synchronization)

### 2.1 Static Members in Test Frameworks
Static members belong to the class — shared across all objects. In parallel tests, sharing a static `WebDriver` causes race conditions.

```java
// WRONG — static driver shared across threads
public class BaseTest {
    private static WebDriver driver;  // shared → tests interfere!
}

// CORRECT — ThreadLocal isolates driver per thread
public class DriverManager {
    private static final ThreadLocal<WebDriver> driverHolder = new ThreadLocal<>();

    public static void setDriver(WebDriver driver) { driverHolder.set(driver); }
    public static WebDriver getDriver()            { return driverHolder.get(); }
    public static void unload() {
        if (driverHolder.get() != null) {
            driverHolder.get().quit();
            driverHolder.remove();         // prevent memory leak
        }
    }
}
```

**Key rules:**
- `ThreadLocal.remove()` must always be called in `@AfterMethod` — failure causes memory leaks, especially in thread pool environments.
- Static constants (`static final`) are safe. Static mutable state (`static int count`) is not safe without synchronization.

---

### 2.2 ThreadLocal for Parallel Execution
```java
// Full parallel-safe base test
public class BaseTest {

    @BeforeMethod
    @Parameters("browser")
    public void setUp(@Optional("CHROME") String browser) {
        WebDriver driver = BrowserType.valueOf(browser.toUpperCase()).create();
        DriverManager.setDriver(driver);
        DriverManager.getDriver().get(ConfigLoader.get("base.url"));
    }

    @AfterMethod(alwaysRun = true)   // alwaysRun ensures cleanup even on failure
    public void tearDown() {
        DriverManager.unload();
    }
}

// testng.xml for parallel execution
// <suite name="Suite" parallel="methods" thread-count="5">
```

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
    public TestConfigException(String property) {
        super("Missing required test property: " + property);
    }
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
// Retry-safe action with exception chaining
public void clickWithRetry(By locator, int maxAttempts) {
    for (int i = 1; i <= maxAttempts; i++) {
        try {
            driver.findElement(locator).click();
            return;
        } catch (StaleElementReferenceException | ElementClickInterceptedException e) {
            if (i == maxAttempts) {
                throw new RuntimeException("Click failed after " + maxAttempts + " attempts on " + locator, e);
            }
            sleep(500);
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
            throw new TestConfigException("Failed to load config: " + e.getMessage());
        }
    }

    public static String get(String key) {
        String value = props.getProperty(key);
        if (value == null) throw new TestConfigException(key);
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
        throw new TestConfigException("Cannot read test data: " + fileName);
    }
    return data;
}
```

---

### 3.4 finally in Test Teardown
```java
@Test
public void criticalFlowTest() {
    WebDriver driver = BrowserFactory.createDriver();
    try {
        new LoginPage(driver).loginAs("admin", "pass");
        // test steps
    } catch (Exception e) {
        captureScreenshot(driver, "criticalFlowTest_FAILED");
        throw e;   // re-throw so TestNG marks test as FAILED
    } finally {
        driver.quit();  // always quit, even on failure
    }
}
```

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
| LinkedList | O(n) | O(1) ends | O(1) iterator | Use when heavy insert/delete in middle |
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

---

## 6. Enums for Test Configuration

> **Concept background:** [Java Reference 1.12 Enums](Java_Complete_Reference.md#112-enums)

Enums replace magic strings and provide compile-time safety across the framework.

```java
// Browser configuration
public enum BrowserType {
    CHROME {
        public WebDriver create() {
            ChromeOptions opts = new ChromeOptions();
            opts.addArguments("--headless", "--no-sandbox");
            return new ChromeDriver(opts);
        }
    },
    FIREFOX {
        public WebDriver create() { return new FirefoxDriver(); }
    },
    EDGE {
        public WebDriver create() { return new EdgeDriver(); }
    };

    public abstract WebDriver create();
}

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

WebDriver driver   = browser.create();
String    baseUrl  = env.baseUrl;
```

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
assertEquals(actual, expected);   // TestNG / JUnit assertion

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
```java
public class DriverManager {
    private static final ThreadLocal<WebDriver> driver      = new ThreadLocal<>();
    private static final ThreadLocal<String>    testName    = new ThreadLocal<>();
    private static final ThreadLocal<String>    browserName = new ThreadLocal<>();

    public static void setDriver(WebDriver d)    { driver.set(d); }
    public static WebDriver getDriver()           { return driver.get(); }
    public static void setTestName(String name)   { testName.set(name); }
    public static String getTestName()            { return testName.get(); }

    public static void unload() {
        if (driver.get() != null) {
            driver.get().quit();
        }
        driver.remove();      // prevent ThreadLocal memory leak
        testName.remove();
        browserName.remove();
    }
}
```

---

### 8.3 ExecutorService for Parallel API Tests
```java
// Run 10 API calls in parallel, collect results
ExecutorService pool = Executors.newFixedThreadPool(5);
List<Future<ApiResponse<OrderDto>>> futures = new ArrayList<>();

for (String orderId : orderIds) {
    futures.add(pool.submit(() -> apiClient.get("/orders/" + orderId, OrderDto.class)));
}

// Collect all results, fail if any had errors
List<String> errors = new ArrayList<>();
for (Future<ApiResponse<OrderDto>> f : futures) {
    try {
        ApiResponse<OrderDto> resp = f.get(10, TimeUnit.SECONDS);
        if (resp.getStatusCode() != 200) errors.add("Order " + resp.getBody().getId() + " returned " + resp.getStatusCode());
    } catch (TimeoutException e) {
        errors.add("API call timed out");
    }
}
pool.shutdown();

assertTrue(errors.isEmpty(), "API errors:\n" + String.join("\n", errors));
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
    WebDriver driver = BrowserFactory.createDriver();
    DriverManager.setDriver(driver);
}

@AfterMethod(alwaysRun = true)
public void tearDown() {
    DriverManager.unload();
    driverPermits.release();
}
```

---

### 8.6 CountDownLatch — Wait for Parallel Setup
```java
// Seed test data in parallel before tests start
CountDownLatch setupLatch = new CountDownLatch(3);

executor.submit(() -> { seedUsers();    setupLatch.countDown(); });
executor.submit(() -> { seedProducts(); setupLatch.countDown(); });
executor.submit(() -> { seedOrders();   setupLatch.countDown(); });

boolean ready = setupLatch.await(30, TimeUnit.SECONDS);
assertTrue(ready, "Test data setup timed out after 30s");
// All data ready — tests can start
```

---

### 8.7 volatile for Test Status Flags
```java
// Shared flag across threads (visibility guaranteed)
private volatile boolean stopTestExecution = false;

// In a listener — set from any thread
public void onTestFailure(ITestResult result) {
    if (isCriticalTest(result)) stopTestExecution = true;
}

// In each test — check before executing
@BeforeMethod
public void checkGlobalStatus() {
    if (stopTestExecution) throw new SkipException("Skipped: critical test failed upstream");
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
    .withEmail("admin_" + System.currentTimeMillis() + "@test.com")
    .build();
```

---

### 9.5 var for Cleaner Test Code (Java 10+)
```java
// Verbose
List<Map<String, Object>> responseList = objectMapper.readValue(body, List.class);

// With var — type inferred, still type-safe
var responseList = objectMapper.readValue(body, List.class);
var productPage  = new ProductPage(DriverManager.getDriver());
var apiResponse  = apiClient.post("/checkout", payload, OrderDto.class);
```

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
        Optional.ofNullable(DRIVER.get()).ifPresent(WebDriver::quit);
        DRIVER.remove();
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
            ChromeOptions opts = new ChromeOptions();
            if (headless) opts.addArguments("--headless=new", "--no-sandbox");
            return new ChromeDriver(opts);
        }
    },
    FIREFOX {
        public WebDriver create(boolean headless) {
            FirefoxOptions opts = new FirefoxOptions();
            if (headless) opts.addArguments("-headless");
            return new FirefoxDriver(opts);
        }
    },
    REMOTE {
        public WebDriver create(boolean headless) {
            DesiredCapabilities caps = new DesiredCapabilities();
            caps.setBrowserName(System.getProperty("remote.browser", "chrome"));
            try {
                return new RemoteWebDriver(new URL(ConfigLoader.get("grid.url")), caps);
            } catch (MalformedURLException e) {
                throw new TestConfigException("Invalid grid URL");
            }
        }
    };

    public abstract WebDriver create(boolean headless);
}

// BaseTest usage — driven by CI property
BrowserType type   = BrowserType.valueOf(System.getProperty("browser", "CHROME").toUpperCase());
boolean headless   = Boolean.parseBoolean(System.getProperty("headless", "false"));
WebDriver driver   = type.create(headless);
```

- **Use when:** the browser or environment is chosen at run time.
- **Avoid when:** the suite only ever runs one local browser.
- **Limitations:** a mistyped name fails only at run time; every new browser edits the enum; `REMOTE` here ignores `headless`.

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

    @Override
    public void onTestStart(ITestResult result) {
        ExtentTestManager.startTest(result.getName(), result.getMethod().getDescription());
    }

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
        ConfigLoader.load();
    }

    @BeforeMethod
    public final void setUp(Method method) {
        String browser = ConfigLoader.get("browser");
        WebDriver driver = BrowserType.valueOf(browser).create(isHeadless());
        DriverManager.setDriver(driver);
        DriverManager.getDriver().get(ConfigLoader.get("base.url"));
        ExtentTestManager.startTest(method.getName());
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

    @Test
    public void updatePrice_persistsChange() {
        Product p = productRepository.save(new Product("Widget", 10.00));

        productService.updatePrice(p.getId(), 15.00);

        Product updated = productRepository.findById(p.getId()).orElseThrow();
        assertEquals(15.00, updated.getPrice());
        // Transaction rolls back after test — DB left clean
    }
}
```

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

---

## 12. Modern Java for Test Code (Java 17 and 21)

> **Why this matters at senior level:** interviewers expect you to know what changed after Java 8, and to use it where it removes code. LTS versions to know: 11, 17, 21.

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
| Pitfall | Pinning: blocking inside `synchronized` can pin the carrier thread on Java 21. Prefer `ReentrantLock`. |
| `ThreadLocal` | Still works, but per-virtual-thread state is costly at large counts. Prefer passing context explicitly. |
| Status | Structured concurrency (`StructuredTaskScope`) is a preview API in 21. Do not rely on it in production code. |

### 12.5 Interview Questions
- **Records vs Lombok `@Value`?** Records are a language feature with no annotation processor and are safe for pattern matching. Lombok still helps with builders and mutable classes.
- **When would you not upgrade the framework's Java version?** When a dependency, the Selenium Grid image or the CI agent pins an older JDK. The answer is to test in a matrix, not to guess.
- **Platform threads vs virtual threads for a test runner?** Test runners parallelise at class or method level with a bounded pool, so virtual threads matter mainly inside a test that fans out many blocking calls.

---

## 13. Test Libraries: JUnit 5, Mockito and AssertJ

### 13.1 JUnit 5 (Jupiter) for Framework Builders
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

**Position to take:** choose JUnit 5 for new JVM suites because of the ecosystem, and keep TestNG where `testng.xml`, groups and `DataProvider` are already load-bearing. Migrate by module, not by big bang.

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
            .thenThrow(new TimeoutException())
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
      <version>5.11.0</version><type>pom</type><scope>import</scope>
    </dependency>
  </dependencies>
</dependencyManagement>

<build><plugins>
  <plugin>                                        <!-- unit and component tests -->
    <artifactId>maven-surefire-plugin</artifactId>
    <configuration><parallel>classes</parallel><threadCount>4</threadCount></configuration>
  </plugin>
  <plugin>                                        <!-- integration tests, runs in `verify` -->
    <artifactId>maven-failsafe-plugin</artifactId>
    <executions><execution><goals><goal>integration-test</goal><goal>verify</goal></goals></execution></executions>
  </plugin>
  <plugin>                                        <!-- fail the build on version conflicts -->
    <artifactId>maven-enforcer-plugin</artifactId>
    <executions><execution><goals><goal>enforce</goal></goals>
      <configuration><rules><dependencyConvergence/></rules></configuration></execution></executions>
  </plugin>
</plugins></build>
```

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
tasks.test {
    useJUnitPlatform { includeTags("smoke") }
    maxParallelForks = Runtime.getRuntime().availableProcessors() / 2
    systemProperty("env", System.getProperty("env", "stage"))
    testLogging { events("failed"); exceptionFormat = FULL }
}
```
```toml
# gradle/libs.versions.toml (version catalog: one source of truth for versions)
[versions]
junit = "5.11.0"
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
| Never log tokens, passwords or full card numbers | Test logs are archived and widely readable. See [Non-Functional 2.8](SDET_NonFunctional_Testing.md#28-security-of-the-test-framework-itself). |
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
