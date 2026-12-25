# Java Design Patterns

*Last updated: 2026-12-25.*

> Creational · Behavioural · Structural patterns in Java
>
> Related: [Java Complete Reference](Java_Complete_Reference.md) · [Spring Boot Reference](Spring_Boot_Reference.md)

---

## Table of Contents

- [Section 1: Design Patterns](#section-1-design-patterns)
- [Section 2: Quick Reference Cheat Sheet](#section-2-quick-reference-cheat-sheet)

---

# Section 1: Design Patterns

Design patterns are reusable solutions to commonly occurring problems in software design. They represent best practices evolved over time by experienced object-oriented software developers.

---

## 1.1 Singleton Pattern

**Definition:** Ensures only one instance of a class exists per JVM. Provides a global access point to that instance.

### Eager Initialization

```java
public class EagerSingleton {
    // Instance created at class loading time
    private static final EagerSingleton INSTANCE = new EagerSingleton();

    private EagerSingleton() {}  // private constructor

    public static EagerSingleton getInstance() { return INSTANCE; }
}
```

### Lazy Initialization with Double-Checked Locking (thread-safe)

```java
public class LazySingleton {
    private static volatile LazySingleton instance;

    private LazySingleton() {}

    public static LazySingleton getInstance() {
        if (instance == null) {                    // first check (no lock)
            synchronized (LazySingleton.class) {
                if (instance == null) {            // second check (with lock)
                    instance = new LazySingleton();
                }
            }
        }
        return instance;
    }
}
```

### Holder Idiom (lazy, thread-safe, no locking)

The JVM initializes a class only on first use and does it thread-safely, so no `volatile` or `synchronized` is needed.

```java
public class HolderSingleton {
    private HolderSingleton() {}

    private static class Holder {                 // not loaded until getInstance() is first called
        static final HolderSingleton INSTANCE = new HolderSingleton();
    }

    public static HolderSingleton getInstance() { return Holder.INSTANCE; }
}
```

### Enum Singleton (Best Practice — thread-safe, handles serialization automatically)

```java
public enum DatabaseConnection {
    INSTANCE;

    private Connection connection;

    DatabaseConnection() {
        try {
            this.connection = DriverManager.getConnection("jdbc:postgresql://...");
        } catch (SQLException e) {          // checked, so it must be handled here
            throw new IllegalStateException("Cannot connect", e);
        }
    }

    public Connection getConnection() { return connection; }
}

// Usage
Connection conn = DatabaseConnection.INSTANCE.getConnection();
```

This shows the singleton mechanics only. A single `Connection` is not safe to share between threads; real applications use a connection pool.

**Why Enum Singleton is Best Practice:**
- JVM guarantees enum instances are created only once
- Thread-safe by default — no `synchronized` blocks needed
- Handles serialization automatically — prevents new instance on deserialization
- Prevents reflection attacks (enum constructors cannot be called via reflection)

**Real-world examples:**
- Spring beans — default scope is singleton (one instance per ApplicationContext)
- Logger instances — `LoggerFactory.getLogger(ClassName.class)`
- Database connection pools — HikariCP, c3p0
- `Runtime.getRuntime()` — JVM runtime singleton

---

## 1.2 Factory Pattern

**Problem:** Tight coupling via `new` keyword. When you write `new ConcreteClass()`, your code is tightly coupled to that specific implementation.

**Solution:** A factory method returns an interface type, hiding the instantiation logic from the caller.

```java
// Interface
public interface Shape {
    void draw();
    double area();
}

// Implementations
public class Circle implements Shape {
    private double radius;
    public Circle(double radius) { this.radius = radius; }
    public void draw() { System.out.println("Drawing Circle"); }
    public double area() { return Math.PI * radius * radius; }
}

// Factory
public class ShapeFactory {
    public static Shape create(String type, double... params) {
        return switch (type.toLowerCase()) {
            case "circle"    -> new Circle(params[0]);
            case "rectangle" -> new Rectangle(params[0], params[1]);
            default -> throw new IllegalArgumentException("Unknown shape: " + type);
        };
    }
}

// Usage — caller doesn't know which Shape was created
Shape s = ShapeFactory.create("circle", 5.0);
s.draw();
```

### Enum-Based Factory (Best Practice for fixed set of types)

```java
public enum BrowserType {
    CHROME {
        @Override
        public WebDriver createDriver() {
            WebDriverManager.chromedriver().setup();
            return new ChromeDriver();
        }
    },
    FIREFOX {
        @Override
        public WebDriver createDriver() {
            WebDriverManager.firefoxdriver().setup();
            return new FirefoxDriver();
        }
    };

    public abstract WebDriver createDriver();
}
```

**Project example** — `NotificationFactory.create(channel)` returns `EmailNotifier`, `SMSNotifier`, or `PushNotifier` based on user preference. Adding WhatsApp required only adding a new class and a factory entry — no changes to `NotificationService`.

---

## 1.3 Builder Pattern

**Problem:** Telescoping constructors — when a class has many optional parameters, you end up with multiple constructor overloads or a single constructor with many nullable parameters.

**Solution:** A fluent builder separates construction from representation, allowing step-by-step object creation.

```java
public class User {
    private final String name;       // required
    private final String email;      // required
    private final String phone;      // optional
    private final String address;    // optional
    private final boolean active;    // optional

    private User(Builder builder) {
        this.name    = builder.name;
        this.email   = builder.email;
        this.phone   = builder.phone;
        this.address = builder.address;
        this.active  = builder.active;
    }

    public static class Builder {
        private final String name;
        private final String email;
        private String phone   = "";
        private String address = "";
        private boolean active = true;

        public Builder(String name, String email) {
            this.name = name; this.email = email;
        }

        public Builder phone(String phone)     { this.phone = phone; return this; }
        public Builder address(String address) { this.address = address; return this; }
        public Builder active(boolean active)  { this.active = active; return this; }

        public User build() { return new User(this); }
    }
}

// Usage
User user = new User.Builder("Alice", "alice@example.com")
    .phone("+91-9876543210")
    .active(true)
    .build();
```

**Real-world examples:**
- Lombok `@Builder` annotation — generates builder boilerplate at compile time
- `StringBuilder` / `StringBuffer` — `append()` returns `this` for chaining
- Java 11 `HttpRequest.newBuilder().uri(...).GET().build()`
- Spring `MockMvcRequestBuilders.get('/path').param(...).accept(...)`

---

## 1.4 Strategy Pattern

Define a family of algorithms, encapsulate each one, and make them interchangeable.

```java
// Strategy interface
public interface PaymentStrategy {
    void pay(double amount);
    boolean validate();
}

// Concrete strategies
public class UPIPayment implements PaymentStrategy {
    private String upiId;
    public UPIPayment(String upiId) { this.upiId = upiId; }
    public void pay(double amount) { System.out.println("Paid " + amount + " via UPI: " + upiId); }
    public boolean validate() { return upiId != null && upiId.contains("@"); }
}

public class CreditCardPayment implements PaymentStrategy {
    private String cardNumber;
    public CreditCardPayment(String cardNumber) { this.cardNumber = cardNumber; }
    public void pay(double amount) { System.out.println("Charged " + amount + " to card"); }
    public boolean validate() { return cardNumber != null && cardNumber.length() == 16; }
}

// Context
public class CheckoutService {
    private PaymentStrategy strategy;

    public void setStrategy(PaymentStrategy strategy) { this.strategy = strategy; }

    public void checkout(double amount) {
        if (!strategy.validate()) throw new IllegalStateException("Invalid payment method");
        strategy.pay(amount);
    }
}

// Usage
CheckoutService checkout = new CheckoutService();
checkout.setStrategy(new UPIPayment("alice@upi"));
checkout.checkout(999.0);
```

**Real-world examples:**
- `java.util.Comparator` — pass different comparison strategies to `Collections.sort()`
- Spring Security `PasswordEncoder` — swap password-hashing algorithms
- `ThreadPoolExecutor` `RejectedExecutionHandler` — choose what happens when the queue is full

---

## 1.5 Observer Pattern

Defines a one-to-many dependency: when Subject changes state, all Observers are notified automatically.

```java
// Observer interface
public interface StockObserver {
    void update(String stockSymbol, double price);
}

// Subject interface
public interface StockSubject {
    void registerObserver(StockObserver observer);
    void removeObserver(StockObserver observer);
    void notifyObservers();
}

// Concrete Subject
public class StockMarket implements StockSubject {
    private List<StockObserver> observers = new ArrayList<>();
    private Map<String, Double> prices = new HashMap<>();

    public void registerObserver(StockObserver o)  { observers.add(o); }
    public void removeObserver(StockObserver o)    { observers.remove(o); }

    public void updatePrice(String symbol, double price) {
        prices.put(symbol, price);
        notifyObservers();
    }

    public void notifyObservers() {
        prices.forEach((symbol, price) ->
            observers.forEach(o -> o.update(symbol, price)));
    }
}

// Concrete Observers
public class MobileApp implements StockObserver {
    public void update(String symbol, double price) {
        System.out.println("[App Alert] " + symbol + " = " + price);
    }
}
```

**Project example** — `OrderService` publishes `OrderPlacedEvent`. `EmailNotificationListener`, `InventoryDeductionListener`, and `AnalyticsListener` are all observers. Adding a new SMS listener required zero changes to `OrderService`.

**Real-world examples:**
- `java.util.EventListener` — GUI event listeners (`ActionListener`, `MouseListener`)
- Spring `ApplicationEvent` and `ApplicationListener`
- RxJava / Project Reactor — reactive streams are observer pattern

---

## 1.6 Template Method Pattern

Defines the skeleton of an algorithm in an abstract class, deferring some steps to subclasses.

```java
public abstract class DataMigration {

    // Template method — final prevents subclasses from changing the order
    public final void migrate() {
        connect();
        extractData();
        transformData();
        loadData();
        disconnect();
    }

    protected abstract void extractData();
    protected abstract void transformData();
    protected abstract void loadData();

    private void connect()    { System.out.println("Connecting to DB..."); }
    private void disconnect() { System.out.println("Disconnecting..."); }
}

// Subclass fills in the steps
public class CsvToDbMigration extends DataMigration {
    protected void extractData()    { System.out.println("Reading CSV"); }
    protected void transformData()  { System.out.println("Mapping CSV → entities"); }
    protected void loadData()       { System.out.println("Inserting into DB"); }
}
```

**Real-world examples:**
- `JdbcTemplate.query()` — template handles connection/statement/cleanup; you provide SQL + `RowMapper`
- Spring `AbstractController.handleRequest()`
- TestNG/JUnit lifecycle: `@BeforeClass`, `@BeforeMethod`, `@Test`, `@AfterMethod`, `@AfterClass`
- `HttpServlet.service()` — routes to `doGet`/`doPost` via template method

---

## 1.7 Decorator Pattern

Attaches additional responsibilities to an object dynamically. Flexible alternative to subclassing for extending functionality.

```java
// Component interface
public interface Notifier {
    void send(String message);
}

// Concrete component
public class EmailNotifier implements Notifier {
    private String email;
    public EmailNotifier(String email) { this.email = email; }
    public void send(String message) { System.out.println("Email to " + email + ": " + message); }
}

// Abstract decorator
public abstract class NotifierDecorator implements Notifier {
    protected Notifier wrapped;
    public NotifierDecorator(Notifier notifier) { this.wrapped = notifier; }
    public void send(String message) { wrapped.send(message); }
}

// Concrete decorators
public class SMSDecorator extends NotifierDecorator {
    private String phone;
    public SMSDecorator(Notifier notifier, String phone) { super(notifier); this.phone = phone; }
    public void send(String message) {
        super.send(message);
        System.out.println("SMS to " + phone + ": " + message);
    }
}

public class SlackDecorator extends NotifierDecorator {
    private String channel;
    public SlackDecorator(Notifier notifier, String channel) { super(notifier); this.channel = channel; }
    public void send(String message) {
        super.send(message);
        System.out.println("Slack #" + channel + ": " + message);
    }
}

// Usage — stack decorators
Notifier notifier = new SlackDecorator(
    new SMSDecorator(
        new EmailNotifier("admin@company.com"), "+91-9876543210"),
    "alerts");

notifier.send("Server down!");  // sends via Email + SMS + Slack
```

**Real-world examples:**
- Java I/O: `new BufferedReader(new InputStreamReader(new FileInputStream("file.txt")))`
- `new GZIPOutputStream(new FileOutputStream("data.gz"))` — adds compression to any output stream

---

## 1.8 Proxy Pattern

Provides a surrogate or placeholder for another object to control access to it.

**Types of Proxy:**
- **Virtual Proxy:** Defers expensive object creation until actually needed (lazy loading)
- **Protection Proxy:** Controls access based on permissions/roles
- **Remote Proxy:** Represents an object in a different address space (RMI)
- **Caching Proxy:** Caches expensive operation results

```java
public interface Image {
    void display();
    String getFilename();
}

// Real Subject — expensive to load
public class RealImage implements Image {
    private String filename;
    private byte[] imageData;

    public RealImage(String filename) {
        this.filename = filename;
        loadFromDisk();   // expensive operation
    }

    private void loadFromDisk() {
        System.out.println("Loading " + filename + " from disk...");
        // simulate expensive load
    }

    public void display() { System.out.println("Displaying " + filename); }
    public String getFilename() { return filename; }
}

// Virtual Proxy — lazy load
public class ImageProxy implements Image {
    private String filename;
    private RealImage realImage;

    public ImageProxy(String filename) { this.filename = filename; }

    public void display() {
        if (realImage == null) realImage = new RealImage(filename);  // load on demand
        realImage.display();
    }

    public String getFilename() { return filename; }
}
```

**Real-world examples:**
- Spring AOP — `@Transactional`, `@Cacheable`, `@Async` all work via proxy wrapping
- Hibernate lazy-loaded entities — entity is a proxy until fields are accessed
- `java.lang.reflect.Proxy` — dynamic proxy for interfaces

---

## 1.9 Adapter Pattern

Converts the interface of a class into another interface that clients expect.

```java
// New interface that our system expects
public interface LoggingService {
    void logInfo(String message);
    void logError(String message, Throwable error);
    void logDebug(String message);
}

// Existing legacy logger (incompatible interface)
public class LegacyLogger {
    public void log(int level, String msg) { /* ... */ }
    public static final int INFO = 1, ERROR = 2, DEBUG = 3;
}

// Adapter — wraps legacy logger, exposes new interface
public class LegacyLoggerAdapter implements LoggingService {
    private LegacyLogger legacy = new LegacyLogger();

    public void logInfo(String message)              { legacy.log(LegacyLogger.INFO, message); }
    public void logError(String message, Throwable e){ legacy.log(LegacyLogger.ERROR, message + ": " + e); }
    public void logDebug(String message)             { legacy.log(LegacyLogger.DEBUG, message); }
}
```

**Real-world examples:**
- `Arrays.asList(array)` — adapts array to `List` interface
- `Collections.enumeration(list)` — adapts `Iterator` to `Enumeration`
- `InputStreamReader(InputStream)` — adapts byte stream to character stream
- Spring `HandlerAdapter` — adapts different controller types to `DispatcherServlet`

---

## 1.10 Abstract Factory Pattern

**Creational.** Create families of objects that belong together, without naming their concrete classes.

```java
interface Button   { String render(); }
interface Checkbox { String render(); }

interface GuiFactory {                            // creates one matching family
    Button createButton();
    Checkbox createCheckbox();
}

class MacFactory implements GuiFactory {
    public Button createButton()     { return () -> "mac button"; }
    public Checkbox createCheckbox() { return () -> "mac checkbox"; }
}

class WindowsFactory implements GuiFactory {
    public Button createButton()     { return () -> "windows button"; }
    public Checkbox createCheckbox() { return () -> "windows checkbox"; }
}

static String drawForm(GuiFactory gui) {          // never names a concrete widget
    return gui.createButton().render() + ", " + gui.createCheckbox().render();
}
```

**Use when:** products must match each other, such as one widget set per operating system.

---

## 1.11 Prototype Pattern

**Creational.** Create a new object by copying an existing one.

```java
class Order {
    final List<String> items;
    String note = "";
    Order() { items = new ArrayList<>(); }

    Order(Order other) {                          // copy constructor: clearer than clone()
        items = new ArrayList<>(other.items);     // copy the list, or both orders would share it
        note = other.note;
    }

    Order copy() { return new Order(this); }
}
```

**Use when:** building from scratch is expensive, or you want variations of a configured object. Decide for each field whether the copy is shallow or deep.

---

## 1.12 Command Pattern

**Behavioural.** Turn a request into an object, so it can be queued, logged or undone.

```java
interface Command { void execute(); void undo(); }

class AddText implements Command {
    private final StringBuilder doc;
    private final String text;
    AddText(StringBuilder doc, String text) { this.doc = doc; this.text = text; }
    public void execute() { doc.append(text); }
    public void undo()    { doc.setLength(doc.length() - text.length()); }
}

class Editor {                             // the invoker knows only Command
    private final Deque<Command> history = new ArrayDeque<>();
    void run(Command c) { c.execute(); history.push(c); }
    void undo()         { if (!history.isEmpty()) history.pop().undo(); }
}
```

**Use when:** you need undo, job queues or macro actions.

---

## 1.13 Chain of Responsibility Pattern

**Behavioural.** Pass a request along a chain of handlers until one deals with it or rejects it.

```java
record Request(String token, int callsToday, String body) {}

abstract class Handler {
    private Handler next;
    Handler then(Handler following) { this.next = following; return following; }

    String handle(Request r) {
        String error = check(r);
        if (error != null) return error;                  // stop the chain
        return next == null ? "200 OK" : next.handle(r);  // or pass it on
    }
    abstract String check(Request r);
}

class AuthHandler extends Handler {
    String check(Request r) { return r.token() == null ? "401" : null; }
}
class RateLimitHandler extends Handler {
    String check(Request r) { return r.callsToday() >= 100 ? "429" : null; }
}
class BodyHandler extends Handler {
    String check(Request r) { return r.body().isBlank() ? "400" : null; }
}

static Handler pipeline() {
    Handler first = new AuthHandler();
    first.then(new RateLimitHandler()).then(new BodyHandler());
    return first;
}
```

**Use when:** checks run in order and should be added or removed independently, as in servlet and security filter chains.

---

## 1.14 Iterator Pattern

**Behavioural.** Walk through a collection without exposing how it is stored.

```java
class Countdown implements Iterable<Integer> {
    private final int from;
    Countdown(int from) { this.from = from; }

    @Override public Iterator<Integer> iterator() {
        return new Iterator<>() {
            private int current = from;            // each iterator has its own position
            public boolean hasNext() { return current > 0; }
            public Integer next() {
                if (!hasNext()) throw new NoSuchElementException();
                return current--;
            }
        };
    }
}
// for (int n : new Countdown(3)) ...   gives 3, 2, 1
```

**Use when:** your own type should work in a for-each loop.

---

## 1.15 State Pattern

**Behavioural.** Let an object change its behaviour when its state changes, with one class per state.

```java
interface OrderState {
    default OrderState pay()  { throw new IllegalStateException("cannot pay now"); }
    default OrderState ship() { throw new IllegalStateException("cannot ship now"); }
}
class Pending implements OrderState { public OrderState pay()  { return new Paid(); } }
class Paid    implements OrderState { public OrderState ship() { return new Shipped(); } }
class Shipped implements OrderState {}

class ShopOrder {
    OrderState state = new Pending();
    void pay()  { state = state.pay(); }           // no if/else on a status field
    void ship() { state = state.ship(); }
}
```

**Use when:** the same `if`/`switch` on a status field appears in many methods. Strategy looks similar, but there the caller chooses; here the states drive the transitions.

---

## 1.16 Facade Pattern

**Structural.** Offer one simple interface over several subsystems.

```java
class Inventory { String reserve()  { return "reserved"; } }
class Billing   { String charge()   { return "charged"; } }
class Shipping  { String schedule() { return "scheduled"; } }

class OrderFacade {                         // one call for the common path
    private final Inventory inventory = new Inventory();
    private final Billing billing = new Billing();
    private final Shipping shipping = new Shipping();

    List<String> placeOrder() {
        return List.of(inventory.reserve(), billing.charge(), shipping.schedule());
    }
}
```

**Use when:** callers repeat the same sequence of calls.

---

## 1.17 Composite Pattern

**Structural.** Treat single objects and groups of objects the same way.

```java
interface Node { long size(); }

record FileNode(String name, long size) implements Node {}

record Directory(String name, List<Node> children) implements Node {
    public long size() {                           // same call for one file or a whole tree
        return children.stream().mapToLong(Node::size).sum();
    }
}
```

**Use when:** the data is a tree: files and folders, menus, UI components.

---

## 1.18 Bridge Pattern

**Structural.** Split an abstraction from its implementation so the two can grow independently.

```java
interface Device { void setVolume(int v); int volume(); }        // implementation side

class Tv    implements Device { int v; public void setVolume(int x) { v = x; } public int volume() { return v; } }
class Radio implements Device { int v; public void setVolume(int x) { v = x; } public int volume() { return v; } }

class Remote {                                            // abstraction side
    protected final Device device;
    Remote(Device device) { this.device = device; }
    void volumeUp() { device.setVolume(device.volume() + 10); }
}
class AdvancedRemote extends Remote {
    AdvancedRemote(Device device) { super(device); }
    void mute() { device.setVolume(0); }
}
// 2 remotes + 2 devices = 4 classes; subclassing every pair would need 2 x 2
```

**Use when:** two dimensions of variation would otherwise multiply subclasses.

---

## 1.19 SOLID Principles

| Letter | Principle | In one line |
|---|---|---|
| **S** | Single Responsibility | A class has one reason to change |
| **O** | Open/Closed | Open for extension, closed for modification |
| **L** | Liskov Substitution | Subtypes work wherever the base type is expected |
| **I** | Interface Segregation | No client depends on methods it does not use |
| **D** | Dependency Inversion | Depend on abstractions, not concrete classes |

### Single Responsibility

```java
// Before: one class that calculates, formats and saves. After: one reason to change each.
record Invoice(List<Long> lines) { long total() { return lines.stream().mapToLong(Long::longValue).sum(); } }
class InvoicePrinter    { String print(Invoice i) { return "Total: " + i.total(); } }
class InvoiceRepository { final List<Invoice> saved = new ArrayList<>(); void save(Invoice i) { saved.add(i); } }
```

### Open/Closed

```java
// Add a discount by adding a class; checkout() does not change
interface Discount { long apply(long cents); }
class NoDiscount       implements Discount { public long apply(long c) { return c; } }
class SeasonalDiscount implements Discount { public long apply(long c) { return c * 90 / 100; } }

static long checkout(long cents, Discount discount) { return discount.apply(cents); }
```

### Liskov Substitution

```java
// A subtype must work wherever the parent is expected.
// Bad: ReadOnlyFile extends File and throws from write(). Good: promise only what every type can do.
interface Readable { String read(); }
interface Writable extends Readable { void write(String data); }

class ReadOnlyFile implements Readable { public String read() { return "fixed"; } }
class TextFile implements Writable {
    private String data = "";
    public String read() { return data; }
    public void write(String d) { data = d; }
}
```

### Interface Segregation

```java
// Small interfaces: a basic printer is not forced to implement scan()
interface Printer { String print(String doc); }
interface Scanner { String scan(); }

class BasicPrinter implements Printer { public String print(String d) { return "printed " + d; } }
class OfficeMachine implements Printer, Scanner {
    public String print(String d) { return "printed " + d; }
    public String scan()          { return "scan"; }
}
```

### Dependency Inversion

```java
// The service depends on an interface it receives, not on a concrete database class
interface OrderStore { void save(String orderId); }

class OrderService {
    private final OrderStore store;
    OrderService(OrderStore store) { this.store = store; }   // injected, so a test can pass a fake
    void place(String orderId) { store.save(orderId); }
}
```

---

# Section 2: Quick Reference Cheat Sheet

---

## 2.1 Design Patterns Summary

| Pattern | Category | Problem Solved | Java / Spring Example |
|---|---|---|---|
| Singleton | Creational | Only one instance per JVM | Spring beans (default), `Runtime.getRuntime()` |
| Factory Method | Creational | Decouple object creation from usage | Spring `BeanFactory`, `WebDriverFactory` |
| Abstract Factory | Creational | Create families of related objects | Spring `ApplicationContext` implementations |
| Builder | Creational | Complex objects with many optional params | Lombok `@Builder`, `StringBuilder`, `HttpRequest.newBuilder()` |
| Prototype | Creational | Clone expensive objects | Spring prototype scope, `Object.clone()` |
| Strategy | Behavioral | Swap algorithms at runtime | `java.util.Comparator`, Spring Security `PasswordEncoder` |
| Observer | Behavioral | Notify dependents of state change | `java.util.EventListener`, Spring `ApplicationEvent` |
| Template Method | Behavioral | Define algorithm skeleton, subclass fills steps | `JdbcTemplate`, `AbstractController`, `HttpServlet` |
| Command | Behavioral | Encapsulate request as object | `java.lang.Runnable`, Spring `@Async` tasks |
| Chain of Responsibility | Behavioral | Pass request along handler chain | Spring Security filter chain, Servlet filters |
| Iterator | Behavioral | Traverse collection without exposing internals | `java.util.Iterator`, enhanced for-loop |
| State | Behavioral | Object changes behavior when state changes | TCP connections, order status machine |
| Decorator | Structural | Add behavior dynamically without subclassing | Java I/O (`BufferedReader` wraps `FileReader`) |
| Proxy | Structural | Control access / add behavior to real object | Spring AOP (`@Transactional`, `@Cacheable`), Hibernate lazy load |
| Adapter | Structural | Convert incompatible interfaces | `Arrays.asList()`, `InputStreamReader(InputStream)` |
| Facade | Structural | Simplify complex subsystem interface | SLF4J logging facade, Spring's `JdbcTemplate` |
| Composite | Structural | Treat individual and composite objects uniformly | `java.awt.Container`, file system tree |
| Bridge | Structural | Decouple abstraction from implementation | JDBC Driver (abstraction) + database driver (impl) |

---

*End of Document — Java Design Patterns*
