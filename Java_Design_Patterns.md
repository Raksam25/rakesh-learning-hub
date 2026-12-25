# Java Design Patterns

*Last updated: 2026-12-25.*

> Creational · Behavioural · Structural patterns in Java
>
> Related: [Java Complete Reference](Java_Complete_Reference.md) · [Spring Boot Reference](Spring_Boot_Reference.md)
>
> The same patterns applied to test automation: [SDET Java Reference section 10](SDET_Java_Reference.md#10-design-patterns-for-test-automation)

---

## Table of Contents

- [Section 1: Design Patterns](#section-1-design-patterns)
- [Section 2: Quick Reference Cheat Sheet](#section-2-quick-reference-cheat-sheet)

---

# Section 1: Design Patterns

Design patterns are reusable solutions to commonly occurring problems in software design. They represent best practices evolved over time by experienced object-oriented software developers.

---

## 1.1 Singleton Pattern

**Definition:** Ensures only one instance of a class exists (strictly, one per class loader). Provides a global access point to that instance.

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
- `Runtime.getRuntime()` — the JVM's single runtime object
- `Desktop.getDesktop()` — one shared desktop object

A Spring "singleton" bean is related but different: it is one instance per bean definition per `ApplicationContext`, and the container, not the class, enforces it.

- **Use when:** exactly one shared object must coordinate access to something, such as a configuration or a registry.
- **Avoid when:** it would hold changeable business data that many callers share, or tests need to replace it. In Spring, use a singleton bean and inject it.
- **Limitations:** hidden global state and dependencies; hard to mock; eager and hand-written versions can be broken by reflection or serialization (an enum cannot); every thread shares it, so it must be thread-safe.

---

## 1.2 Factory Pattern

**Problem:** Tight coupling via `new` keyword. When you write `new ConcreteClass()`, your code is tightly coupled to that specific implementation.

**Solution:** A factory returns an interface type, hiding the instantiation logic from the caller.

Two things are often both called "factory":

- **Simple factory** (below): one method picks the class. A common idiom, but not one of the Gang of Four patterns.
- **[Factory Method](#factory-method):** a base class declares the creation method and each subclass decides what to create.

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

### Factory Method

```java
abstract class ShapeReport {
    protected abstract Shape createShape();      // the factory method

    String describe() {                          // shared logic, unaware of the concrete shape
        return "area = " + Math.round(createShape().area());
    }
}

class CircleReport extends ShapeReport {
    @Override protected Shape createShape() { return new Circle(5.0); }
}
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

- **Use when:** the caller should not know which concrete class it gets, or the choice depends on input or configuration.
- **Avoid when:** there is only one implementation, or a plain constructor is clear enough.
- **Limitations:** a simple factory's `switch` changes for every new type; a string key fails only at run time; Factory Method needs one creator subclass per product.
- **Compare:** Factory Method creates **one** product; [Abstract Factory](#110-abstract-factory-pattern) creates a **family** that must match.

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
- `Calendar.Builder` — sets date and time fields step by step
- Java 11 `HttpRequest.newBuilder().uri(...).GET().build()`
- Spring `MockMvcRequestBuilders.get('/path').param(...).accept(...)`

- **Use when:** a class has several optional parameters, or should be immutable but is built step by step.
- **Avoid when:** there are only two or three fields; a constructor or a `record` is shorter.
- **Limitations:** much extra code without Lombok; a missing required value shows up only at run time unless the builder's constructor takes it; a builder is not thread-safe.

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

- **Use when:** several ways of doing one job must be swapped at run time, or a growing `if`/`switch` picks an algorithm.
- **Avoid when:** there are only one or two fixed variants; a lambda or a plain `if` is enough.
- **Limitations:** the caller must know the strategies to choose one; more classes; all strategies share one method signature, even if some need less data.
- **Compare:** [State](#115-state-pattern) has the same shape, but the states change themselves; a strategy is chosen from outside.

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
    void notifyObservers(String symbol, double price);
}

// Concrete Subject
public class StockMarket implements StockSubject {
    private List<StockObserver> observers = new ArrayList<>();
    private Map<String, Double> prices = new HashMap<>();

    public void registerObserver(StockObserver o)  { observers.add(o); }
    public void removeObserver(StockObserver o)    { observers.remove(o); }

    public void updatePrice(String symbol, double price) {
        prices.put(symbol, price);
        notifyObservers(symbol, price);
    }

    public void notifyObservers(String symbol, double price) {    // only the changed price
        observers.forEach(o -> o.update(symbol, price));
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

- **Use when:** several parts must react to an event and the publisher should not know them.
- **Avoid when:** the steps must run in a fixed order, the publisher needs a result, or only one listener will ever exist.
- **Limitations:** forgotten observers cause memory leaks; order is not guaranteed by the pattern; in a synchronous version one slow or failing observer affects the rest; the flow is harder to trace; adding or removing observers during notification needs care.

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
- `HttpServlet.service()` — routes to the `doGet`/`doPost` methods you override (the classic example)
- Spring `AbstractController.handleRequest()`
- TestNG/JUnit lifecycle: `@BeforeClass`, `@BeforeMethod`, `@Test`, `@AfterMethod`, `@AfterClass`
- `JdbcTemplate.query()` — a callback variation: the fixed steps are the same, but you pass a `RowMapper` instead of subclassing

- **Use when:** several classes follow the same steps in the same order and differ only in some of them.
- **Avoid when:** the variations need to be combined or changed at run time; use Strategy.
- **Limitations:** relies on inheritance, so a subclass is tied to the base class and has no other parent; changing the skeleton affects every subclass; many steps are hard to follow.
- **Compare:** Template Method varies steps by **inheritance**; Strategy swaps the whole algorithm by **composition**.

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

- **Use when:** behaviour must be added in different combinations, without a subclass for each combination.
- **Avoid when:** there is one fixed addition, or callers depend on the concrete class of the wrapped object.
- **Limitations:** wrapping order changes behaviour; deep stacks are hard to debug; the wrapper is a different object, so `instanceof` and `==` against the original fail.
- **Compare:** Decorator **adds** behaviour, [Proxy](#18-proxy-pattern) **controls access**, [Adapter](#19-adapter-pattern) **changes the interface**.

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

- **Use when:** access to an object needs control: lazy loading, permission checks, caching, transactions or remote calls.
- **Avoid when:** the object is cheap and needs no control; the extra layer only hides the call.
- **Limitations:** added indirection and a slower first call; the lazy example above is not thread-safe; in Spring, a method calling another method of the same class skips the proxy, so `@Transactional` or `@Cacheable` has no effect there; Hibernate lazy fields fail after the session closes.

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

- **Use when:** existing or third-party code has the right behaviour but the wrong interface.
- **Avoid when:** you own both sides and can simply change one of them.
- **Limitations:** one more layer to maintain; cannot supply features the wrapped class lacks; differences in errors or meaning can be hidden.
- **Compare:** An adapter converts **one** interface into another; a [Facade](#116-facade-pattern) puts a **simpler** one over several classes.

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

**Real-world examples:** `java.sql.Connection` creates the matching `Statement` and `PreparedStatement` objects of one database driver.

- **Use when:** products must match each other, such as one widget set per operating system.
- **Avoid when:** there is only one product, or the families never vary.
- **Limitations:** adding a new product type (say, `Menu`) means changing the factory interface and every factory; many small classes.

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

**Real-world examples:** `new ArrayList<>(other)` copies an existing list (shallow); `array.clone()` copies an array.

- **Use when:** building from scratch is expensive, or you want variations of a configured object.
- **Avoid when:** a constructor is cheap, or the object is immutable and can simply be shared.
- **Limitations:** you must decide for each field whether the copy is shallow or deep; circular references are hard to copy; new fields are easy to forget; `Cloneable` is best avoided.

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

**Real-world examples:** `Runnable` and `Callable` tasks queued in an `ExecutorService`.

- **Use when:** you need undo, job queues, retries or macro actions.
- **Avoid when:** a direct method call or a lambda does the job and nothing is stored.
- **Limitations:** one class per action; undo must capture enough earlier state; an unlimited history uses memory.
- **Compare:** A command says **what to do** and can be stored; a strategy says **how to do** something.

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

**Real-world examples:** Servlet `Filter` chain and the Spring Security filter chain.

- **Use when:** checks run in order and should be added or removed independently, as in servlet and security filter chains.
- **Avoid when:** exactly one known handler deals with each request.
- **Limitations:** a request may reach the end unhandled unless there is a default; order matters; long chains are hard to debug.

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

**Real-world examples:** `java.util.Iterator`; `Scanner` is an `Iterator<String>`.

- **Use when:** your own type should work in a for-each loop without exposing its internals.
- **Avoid when:** a `List`, `Set` or stream already gives what you need; return that.
- **Limitations:** one direction and one pass per iterator; changing the collection while iterating usually throws `ConcurrentModificationException`.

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

**Real-world examples:** order, payment and ticket workflows; TCP connection states.

- **Use when:** the same `if`/`switch` on a status field appears in many methods.
- **Avoid when:** there are only a few states and transitions; an `enum` with a `switch` is easier to read.
- **Limitations:** one class per state; the transitions are spread across classes; saving the state needs a mapping to and from a stored value.
- **Compare:** Strategy looks similar, but there the caller chooses; here the states drive the transitions.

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

**Real-world examples:** SLF4J over logging libraries; `JdbcTemplate` over raw JDBC.

- **Use when:** callers repeat the same sequence of calls, or should not depend on a complex subsystem.
- **Avoid when:** it would only forward single calls.
- **Limitations:** can grow into a class that does everything; may hide options some callers need; it does not handle a failed step for you (the example above has no rollback).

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

**Real-world examples:** `java.awt.Container`, which is itself a `Component`; a test suite that holds tests and other suites.

- **Use when:** the data is a tree and callers should treat one item and a group alike: files and folders, menus, UI components.
- **Avoid when:** the data is flat, or leaves and groups need quite different operations.
- **Limitations:** the shared interface can end up with methods that make no sense for leaves; deep trees can overflow the stack with recursion; cycles must be prevented.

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
// With 3 remotes and 3 devices: 6 classes, against 9 if every pair needed its own subclass
```

**Real-world examples:** JDBC: your code uses one API, and each database driver implements it.

- **Use when:** two dimensions of variation would otherwise multiply subclasses.
- **Avoid when:** only one side varies.
- **Limitations:** more indirection; hard to add later if the two sides are already mixed; the implementation interface must suit every abstraction.
- **Compare:** Bridge is designed **up front** to separate two sides; Adapter fixes a mismatch **afterwards**.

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

## 1.20 Other Gang of Four Patterns

These come up less often. Know what each is for.

| Pattern | Category | What it does | Use when | Watch out for |
|---|---|---|---|---|
| Flyweight | Structural | Shares the unchanging part of many similar objects (`Integer.valueOf` cache) | Huge numbers of objects repeat the same data | Shared state must be immutable |
| Mediator | Behavioural | Objects talk through one coordinator instead of to each other | Many objects depend on each other | The mediator can grow to do everything |
| Memento | Behavioural | Saves an object's state so it can be restored, without exposing it | Undo or checkpoints | Snapshots use memory |
| Visitor | Behavioural | Adds operations to a fixed set of types without changing them (`FileVisitor` is a looser form) | Types are stable, operations keep growing | Adding a type changes every visitor; a sealed type with a pattern `switch` is often simpler |
| Interpreter | Behavioural | Represents a small grammar as objects and evaluates it | A simple rule or expression language | Does not scale to large grammars; use a parser library |

---

# Section 2: Quick Reference Cheat Sheet

---

## 2.1 Design Patterns Summary

| Pattern | Category | Problem Solved | Java / Spring Example |
|---|---|---|---|
| Singleton | Creational | Only one instance per class loader | Spring beans (default), `Runtime.getRuntime()` |
| Factory (simple / Factory Method) | Creational | Decouple object creation from usage | Spring `BeanFactory`, `WebDriverFactory` |
| Abstract Factory | Creational | Create families of related objects | `java.sql.Connection` creating its statements |
| Builder | Creational | Complex objects with many optional params | Lombok `@Builder`, `Calendar.Builder`, `HttpRequest.newBuilder()` |
| Prototype | Creational | Clone expensive objects | Copy constructors, `Object.clone()` |
| Strategy | Behavioral | Swap algorithms at runtime | `java.util.Comparator`, Spring Security `PasswordEncoder` |
| Observer | Behavioral | Notify dependents of state change | `java.util.EventListener`, Spring `ApplicationEvent` |
| Template Method | Behavioral | Define algorithm skeleton, subclass fills steps | `HttpServlet`, `AbstractController` |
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
