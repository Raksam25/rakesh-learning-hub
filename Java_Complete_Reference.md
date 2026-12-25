# Java Complete Reference Guide

*Last updated: 2026-12-25.*

> Core Java · Concurrency · Java 8–21
>
> Related: [Java Design Patterns](Java_Design_Patterns.md) · [Spring Boot Reference](Spring_Boot_Reference.md)

---

## Table of Contents

- [Section 1: Java Fundamentals](#section-1-java-fundamentals)
- [Section 2: Core Java — Advanced](#section-2-core-java--advanced)
- [Section 3: Concurrency & Multithreading](#section-3-concurrency--multithreading)
- [Section 4: Java 8–21 Features](#section-4-java-821-features)
- [Section 5: Quick Reference Cheat Sheets](#section-5-quick-reference-cheat-sheets)

---

# Section 1: Java Fundamentals

---

## 1.1 JVM Architecture & Memory Model

The JVM (Java Virtual Machine) provides platform independence. It loads, verifies, and executes bytecode.

### JVM Memory Areas

| Memory Area | What it Stores | Shared? | Key Points |
|---|---|---|---|
| Method Area (Metaspace) | Class metadata, runtime constant pool | Yes – all threads | OOM if too many classes loaded |
| Heap | All objects, instance variables, static fields, String Pool | Yes – all threads | GC runs here; divided into Young/Old Gen |
| Stack | Method frames: local vars, operand stack, references | No – per thread | StackOverflowError on deep recursion |
| PC Register | Address of current bytecode instruction | No – per thread | Undefined for native methods |
| Native Method Stack | Native (C/C++) method calls | No – per thread | Used with JNI |

> **Where `static` fields live.** Many interview answers say the Method Area. In HotSpot since Java 8, static field values are stored on the heap with the `Class` object, and Metaspace holds class metadata.

### Heap – Young & Old Generation

- **Young Generation**: newly created objects. Divided into Eden + Survivor (S0, S1).
- **Old (Tenured) Generation**: long-lived objects that survive multiple GC cycles.
- Minor GC cleans Young Gen (fast). Major/Full GC cleans Old Gen (slower).

### Object Creation Step-by-Step

```java
Car car = new Car();
// 1. Class Loading  – Car.class loaded into Method Area if not already present.
// 2. Memory Allocation – JVM allocates memory in Heap (usually Eden space).
// 3. Default Initialization – int→0, boolean→false, Object refs→null.
// 4. Constructor Execution – custom initialization runs.
// 5. Reference Assignment – 'car' variable on Stack points to Heap object.
```

**Project example** — when a new `Order` object is created during checkout, the JVM allocates it in Eden. If the order is short-lived (discarded after validation failure), it is collected by Minor GC. A long-lived `UserSession` object survives multiple GCs and eventually moves to Old Gen.

### Garbage Collection Basics

- Objects are GC-eligible when no live reference points to them.
- **G1GC** (default since Java 9): divides heap into regions; handles both Young and Old Gen, aims for predictable pause times.
- `System.gc()` is only a hint — JVM decides when to actually run GC.

### Why `main()` is static

JVM needs to call `main()` without creating any object. `static` means the method belongs to the class itself, so JVM can invoke `ClassName.main(args)` directly. From Java 25 an instance `main` method is also allowed ([JEP 512](https://openjdk.org/jeps/512)); the launcher then creates the object for you.

```java
public static void main(String[] args) {
    // public  → accessible by JVM outside package
    // static  → no object needed
    // void    → nothing returned to JVM
    // String[] args → command-line arguments
}
```

### Java Naming Conventions

| Item | Convention | Example |
|---|---|---|
| Keywords / reserved words | Lowercase | `class`, `if`, `return`, `void` |
| Class names | PascalCase | `MyClass`, `OrderService` |
| Method & variable names | camelCase | `calculateTotal()`, `userName` |
| Constants | UPPER_SNAKE_CASE | `MAX_VALUE`, `DEFAULT_TIMEOUT` |
| Package names | all lowercase, dots | `com.company.project` |
| Interface names | PascalCase (often noun/adjective) | `Runnable`, `Comparable` |

---

### Class Loading

A class is loaded the first time it is needed, in three steps:

1. **Loading:** find the `.class` bytes and create the `Class` object.
2. **Linking:** verify the bytecode, prepare static fields with default values, resolve references.
3. **Initialization:** run static initializers and static field assignments, once, thread-safely.

Loaders form a chain: **bootstrap** (`java.base`), **platform** (other JDK modules) and **application** (your classpath). Each asks its parent first (**parent delegation**), so your own `java.lang.String` cannot replace the real one.

```java
System.out.println(String.class.getClassLoader());              // null: the bootstrap loader
System.out.println(java.sql.Connection.class.getClassLoader()); // the platform loader
System.out.println(Core.class.getClassLoader());                // the application loader

Class<?> c = Class.forName("java.util.ArrayList");              // load by name at runtime
Object list = c.getDeclaredConstructor().newInstance();         // reflection
```

| Error | Meaning |
|---|---|
| `ClassNotFoundException` | A load by name (`Class.forName`, `loadClass`) found nothing |
| `NoClassDefFoundError` | The class was there at compile time but is missing, or failed to initialize, at run time |

### Memory Leaks & Heap Dumps

The garbage collector frees only objects that are **unreachable**. A leak in Java is an object you no longer need but still reference.

```java
static final Map<String, byte[]> CACHE = new HashMap<>();           // never evicted: a leak

public static void main(String[] args) {
    for (int i = 0; ; i++) CACHE.put("key-" + i, new byte[1_000_000]);
}
```

Common causes: static collections and caches with no eviction, listeners never removed, `ThreadLocal` values left on pool threads, and unclosed resources.

**Finding one:**

| Step | Command |
|---|---|
| Watch the old generation keep growing across full GCs | `jstat -gcutil <pid> 1000` |
| See which classes hold the most objects | `jcmd <pid> GC.class_histogram` |
| Take a heap dump now | `jcmd <pid> GC.heap_dump /tmp/app.hprof` |
| Dump automatically on `OutOfMemoryError` | start with `-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/tmp` |

Open the `.hprof` file in Eclipse MAT or VisualVM and follow the **path to GC roots** of the largest objects. A heap dump contains application data, so handle it as sensitive.

---

## 1.2 Data Types

### Primitive Types

| Type | Size | Range | Default | Wrapper Class |
|---|---|---|---|---|
| `byte` | 1 byte | -128 to 127 | 0 | `Byte` |
| `short` | 2 bytes | -32,768 to 32,767 | 0 | `Short` |
| `int` | 4 bytes | -2³¹ to 2³¹-1 (~2.1 billion) | 0 | `Integer` |
| `long` | 8 bytes | -2⁶³ to 2⁶³-1 | 0L | `Long` |
| `float` | 4 bytes | ~±3.4×10³⁸ (7 decimal digits) | 0.0f | `Float` |
| `double` | 8 bytes | ~±1.8×10³⁰⁸ (15 decimal digits) | 0.0 | `Double` |
| `char` | 2 bytes | 0 to 65,535 (Unicode UTF-16) | `\u0000` | `Character` |
| `boolean` | JVM-dependent (see note) | true or false | false | `Boolean` |

> **Note on `boolean` size.** The JVM spec does not define it. In practice HotSpot
> stores a `boolean` field or local in a 4-byte int slot and packs `boolean[]`
> elements one byte each. "1 byte" is the common interview answer; "unspecified by
> the spec" is the correct one.

```java
int    age      = 25;
long   fileSize = 1_000_000_000L;   // underscore for readability (Java 7+)
double price    = 19.99;
char   grade    = 'A';
boolean active  = true;
```

### Non-Primitive (Reference) Types

Reference types store a reference (memory address) to the object on Heap. Default value is `null`.

```java
String name   = "Java";          // stored in String Pool
int[]  nums   = {1, 2, 3};       // array on Heap
List<String> list = new ArrayList<>();
```

### Type Casting

**Widening (implicit):** `byte → short → int → long → float → double`. No cast needed. `int`/`long` → `float` and `long` → `double` can lose precision: `(float) 16777217` is `16777216.0`.

```java
int i = 100;
long l = i;     // widening, implicit
```

**Narrowing (explicit):** requires cast, may lose data.

```java
double d = 9.9;
int i = (int) d;  // i = 9, decimal lost
```

**Do not use `double` for money.** Binary floating point cannot hold most decimal fractions exactly, so `(int) (19.99 * 100)` gives `1998`, not `1999`. Use `BigDecimal` built from a `String`, or a `long` count of the smallest unit (cents, paise).

```java
BigDecimal amount = new BigDecimal("19.99");
long cents = amount.movePointRight(2).longValueExact();   // 1999
```

---

## 1.3 OOP Pillars

### 1. Encapsulation

Wrapping data (fields) and behavior (methods) into a class, restricting direct access using access modifiers. Achieved via **private fields + public getters/setters**.

```java
class BankAccount {
    private BigDecimal balance = BigDecimal.ZERO;   // hidden state

    public void deposit(BigDecimal amount) {
        if (amount.signum() > 0) balance = balance.add(amount);   // validation before change
    }

    public BigDecimal getBalance() { return balance; }
}
```

**Project example** — `UserProfile` class keeps `passwordHash` as private. No other class can set raw passwords; only `setPassword(String raw)` (which hashes internally) is exposed.

Benefits: data hiding, validation in setters, ability to change internal representation without breaking clients.

### 2. Abstraction

Hiding implementation details; exposing only what is necessary. Achieved via abstract classes and interfaces.

```java
abstract class Shape {
    abstract double area();          // WHAT to do (contract)
    void display() {                 // HOW to do this one thing (shared)
        System.out.println("Area = " + area());
    }
}

class Circle extends Shape {
    double radius;
    Circle(double r) { this.radius = r; }
    @Override double area() { return Math.PI * radius * radius; }
}
```

**Project example** — `PaymentGateway` is an interface with `processPayment(double amount)`. `RazorpayGateway` and `StripeGateway` implement it. The `OrderService` only depends on `PaymentGateway` — it doesn't care which provider is used.

### Abstraction vs Encapsulation

| Aspect | Abstraction | Encapsulation |
|---|---|---|
| Definition | Hides complexity, shows only essentials | Hides internal data, bundles data + behavior |
| Achieved via | Abstract class / Interface | Private fields + public getters/setters |
| Focus | Design – WHAT an object does | Implementation – HOW data is protected |
| Level | Class/Type level | Object/Instance level |
| Example | `Payment` interface with `pay()` | `BankAccount` with private balance |

### Abstract Class vs Interface

| Aspect | Abstract class | Interface |
|---|---|---|
| How many can a class use | Extends one | Implements many |
| Instance fields | Yes | No (only `public static final` constants) |
| Constructors | Yes | No |
| Methods | Abstract and concrete, any access level | Abstract, `default`, `static`, `private` |
| Choose it for | Shared state and code among closely related types (*is-a*) | A capability that unrelated types can have (*can-do*) |

```java
interface Refundable { void refund(long cents); }               // a capability any class can add
interface Auditable  { default String audit() { return "audited " + getClass().getSimpleName(); } }

abstract class Payment {                                  // shared state and a shared algorithm
    protected final long cents;
    protected Payment(long cents) { this.cents = cents; }
    final String receipt() { return channel() + ": " + cents; }
    abstract String channel();
}

final class CardPayment extends Payment implements Refundable, Auditable {
    CardPayment(long cents) { super(cents); }
    @Override String channel() { return "CARD"; }
    @Override public void refund(long amount) { /* ... */ }
}
```

### 3. Inheritance

A child class acquires properties and behavior of a parent class. Promotes code reuse.

```java
class Animal {
    String name;
    void eat() { System.out.println(name + " eats"); }
}

class Dog extends Animal {
    void bark() { System.out.println("Woof!"); }
}

Dog d = new Dog();
d.name = "Rex";
d.eat();   // inherited
d.bark();  // own method
```

Types: Single (`A extends B`), Multi-level (`A extends B extends C`), Hierarchical (B and C both extend A).

Multiple inheritance through classes is **NOT** allowed in Java (Diamond Problem). It **IS** allowed through interfaces.

### Diamond Problem

```java
// NOT allowed in Java with classes
class D extends B, C { }   // Error: classes can't have multiple parents

// Allowed with interfaces — resolved by override or explicit call
interface A { default void hello() { System.out.println("A"); } }
interface B extends A { default void hello() { System.out.println("B"); } }
interface C extends A { default void hello() { System.out.println("C"); } }

class D implements B, C {
    public void hello() { B.super.hello(); }  // explicitly resolve
}
```

### 4. Polymorphism

One interface, many implementations. 'Many forms'.

**Compile-time polymorphism (Method Overloading):** same method name, different parameters resolved at compile time.

```java
class Calculator {
    int add(int a, int b)         { return a + b; }
    double add(double a, double b){ return a + b; }  // overloaded
    int add(int a, int b, int c)  { return a + b + c; }
}
```

**Runtime polymorphism (Method Overriding):** subclass provides specific implementation of parent method. JVM resolves at runtime.

```java
class Animal  { void sound() { System.out.println("..."); } }
class Dog extends Animal { @Override void sound() { System.out.println("Woof"); } }
class Cat extends Animal { @Override void sound() { System.out.println("Meow"); } }

Animal a = new Dog();
a.sound();  // prints "Woof" — decided at runtime
```

**Project example** — `NotificationService` holds a `List<Notifier>` (Email, SMS, Push). Calling `notifier.send(msg)` for each triggers the correct implementation at runtime without any `instanceof` checks.

### Method Overloading vs Overriding

| Aspect | Overloading | Overriding |
|---|---|---|
| When resolved | Compile time | Runtime |
| Class | Same class | Parent and child class |
| Method name | Same | Same |
| Parameters | Must differ (type/count/order) | Must be identical |
| Return type | Can differ | Must be same or covariant |
| Access modifier | Can be anything | Cannot be more restrictive than parent |
| static methods | Can overload | Cannot override (method hiding instead) |
| private methods | Can overload | Cannot override (not visible to child) |
| Annotation | No `@Override` needed | `@Override` recommended |

---

## 1.4 Access Modifiers

| Modifier | Same Class | Same Package | Subclass (other pkg) | Everywhere |
|---|---|---|---|---|
| `private` | ✔ | ✗ | ✗ | ✗ |
| `default` | ✔ | ✔ | ✗ | ✗ |
| `protected` | ✔ | ✔ | ✔ (via inheritance) | ✗ |
| `public` | ✔ | ✔ | ✔ | ✔ |

> **NOTE:** `protected` in another package: accessible ONLY through inheritance (using `this` or child reference). NOT via a parent-type variable in a different package.

---

## 1.5 Static vs Instance Members

| Aspect | Static (Class) Members | Instance Members |
|---|---|---|
| Belongs to | Class | Object (instance) |
| Memory | One copy per class | Heap (one copy per object) |
| Access | `ClassName.member` | `objectRef.member` |
| Object needed? | No | Yes |
| Lifetime | From class load to unload | From object creation to GC |
| Thread safety | Shared → NOT safe by default | Each object has own copy → safer |
| Use case | Utility methods, counters, constants | Object-specific state |

```java
class Counter {
    static int classCount = 0;   // shared across all Counter objects
    int id;                      // unique per object

    Counter() {
        classCount++;
        id = classCount;
    }
}

Counter c1 = new Counter(); // classCount=1, c1.id=1
Counter c2 = new Counter(); // classCount=2, c2.id=2
```

**Project example** — `RequestIdGenerator` uses a `static AtomicInteger` counter to assign unique request IDs across all instances.

---

## 1.6 `this` vs `super`

| Aspect | `this` | `super` |
|---|---|---|
| Refers to | Current class instance | Parent class |
| Constructor | `this()` — calls same-class constructor | `super()` — calls parent constructor |
| Must be | First line if used in constructor | First line in constructor |
| Field access | `this.field` — disambiguate from param | `super.field` — access hidden parent field |
| Method call | `this.method()` — call current instance method | `super.method()` — call overridden parent method |

```java
class Animal {
    String name;
    Animal(String name) { this.name = name; }
    void info() { System.out.println("Animal: " + name); }
}

class Dog extends Animal {
    String breed;

    Dog(String name, String breed) {
        super(name);          // call Animal(String)
        this.breed = breed;   // disambiguate field from param
    }

    @Override void info() {
        super.info();         // call Animal.info()
        System.out.println("Breed: " + breed);
    }
}
```

---

## 1.7 `final` Keyword

| Context | Effect | Example |
|---|---|---|
| `final` variable | Value cannot be reassigned after init | `final int MAX = 100;` |
| `final` method | Cannot be overridden by subclass | `final void lock() {}` |
| `final` class | Cannot be extended (subclassed) | `public final class String {}` |
| `final` parameter | Param value cannot be reassigned inside method | `void show(final int x) {}` |

> **NOTE:** Abstract class cannot be `final` (contradiction). Interface cannot be `final`.

```java
final class ImmutablePoint {
    final int x, y;
    ImmutablePoint(int x, int y) { this.x = x; this.y = y; }
    // No setters — x and y are immutable once set
}
```

**Project example** — `AppConstants.java` defines `static final` fields for timeout values, API version strings, and role names. The class itself is `final` to prevent subclassing that could override constants.

---

## 1.8 String, StringBuilder, StringBuffer

### Why String is Immutable

Once created, a `String`'s internal char array cannot be changed. Any modification creates a **NEW** String object.

Reasons for immutability:
- **Security:** String used in DB URLs, file paths, class loading — mutability would allow attacks.
- **String Pool:** literals can be safely shared (same object) because no thread can modify them.
- **Thread Safety:** immutable objects need no synchronization.
- **hashCode caching:** String caches its hash — safe because value never changes.

```java
String s = "Hello";
s = s.concat(" World");  // creates NEW String "Hello World"; "Hello" is unchanged
// s now points to new object
```

### String Pool

```java
String s1 = "Java";          // stored in String Pool (Heap)
String s2 = "Java";          // reuses same pool object
String s3 = new String("Java");  // new object on Heap, OUTSIDE pool

System.out.println(s1 == s2);   // true  — same pool reference
System.out.println(s1 == s3);   // false — different objects
System.out.println(s1.equals(s3)); // true  — same content
s3 = s3.intern();               // moves to pool; now s1 == s3 is true
```

### StringBuilder vs StringBuffer vs String

| Feature | String | StringBuilder | StringBuffer |
|---|---|---|---|
| Mutability | Immutable | Mutable | Mutable |
| Thread Safe | Yes (immutable) | No | Yes (synchronized) |
| Performance | Slow (new object per modification) | Fast | Slower than SB |
| Use case | Fixed text, map keys | Single-threaded string building | Multi-threaded string building |
| Storage | String Pool (literal) / Heap | Heap | Heap |

Avoid holding passwords in a `String`: it cannot be wiped and may stay in memory until garbage collection. Prefer `char[]` and clear it after use.

```java
// BAD: each iteration builds a new String
String csv = "";
for (String name : names) csv += name + ",";

// GOOD: one mutable buffer
StringBuilder sb = new StringBuilder();
for (String name : names) sb.append(name).append(",");
String result = sb.toString();
```

A single expression such as `"Hello" + " " + "World"` is fine: constants are joined at compile time.

**Project example** — building a dynamic SQL `WHERE` clause from filter params:
```java
StringBuilder sql = new StringBuilder("SELECT * FROM orders WHERE 1=1");
List<Object> params = new ArrayList<>();
if (status != null) { sql.append(" AND status = ?");  params.add(status); }
if (userId != null) { sql.append(" AND user_id = ?"); params.add(userId); }

try (PreparedStatement ps = connection.prepareStatement(sql.toString())) {
    for (int i = 0; i < params.size(); i++) ps.setObject(i + 1, params.get(i));
    ResultSet rs = ps.executeQuery();
}
```

Only fixed text is appended to the SQL. Values go in as `?` parameters, which prevents SQL injection.

### Common String Methods

| Method | Description | Example |
|---|---|---|
| `length()` | Number of characters | `"Java".length()` → 4 |
| `charAt(i)` | Char at index | `"Java".charAt(1)` → `a` |
| `indexOf(str)` | First occurrence index | `"Java".indexOf("a")` → 1 |
| `lastIndexOf(str)` | Last occurrence index | `"Java".lastIndexOf("a")` → 3 |
| `substring(start,end)` | Extract substring [start,end) | `"Hello".substring(1,4)` → `ell` |
| `toLowerCase()` | All lowercase | `"JAVA".toLowerCase()` → `java` |
| `toUpperCase()` | All uppercase | `"java".toUpperCase()` → `JAVA` |
| `trim()` | Remove leading/trailing spaces | `" hi ".trim()` → `hi` |
| `strip()` | Unicode-aware trim (Java 11) | `" hi ".strip()` → `hi` |
| `replace(old,new)` | Replace all occurrences | `"abab".replace("a","x")` → `xbxb` |
| `contains(str)` | True if contains substring | `"Java".contains("av")` → true |
| `startsWith(str)` | Check prefix | `"Java".startsWith("Ja")` → true |
| `endsWith(str)` | Check suffix | `"Java".endsWith("va")` → true |
| `split(regex)` | Split to array | `"a,b,c".split(",")` → `["a","b","c"]` |
| `equals(str)` | Content equality (case-sensitive) | `"Java".equals("java")` → false |
| `equalsIgnoreCase(str)` | Content equality (case-insensitive) | `"Java".equalsIgnoreCase("java")` → true |
| `isEmpty()` | True if length == 0 | `"".isEmpty()` → true |
| `isBlank()` | True if empty or only spaces (Java 11) | `" ".isBlank()` → true |
| `toCharArray()` | Convert to `char[]` | `"Hi".toCharArray()` → `[H,i]` |
| `valueOf(obj)` | Convert to String | `String.valueOf(42)` → `"42"` |
| `intern()` | Return pool reference | `str.intern()` |
| `formatted(args)` | String template | `"Hi %s".formatted("John")` → `Hi John` |

---

## 1.9 Wrapper Classes & Autoboxing / Unboxing

Wrapper classes convert primitive types into objects. Needed because collections work with objects only.

```java
// Autoboxing: primitive → wrapper (automatic, Java 5+)
int a = 10;
Integer obj = a;            // Java compiles to: Integer.valueOf(a)

// Unboxing: wrapper → primitive (automatic)
Integer x = 20;
int y = x;                  // Java compiles to: x.intValue()
```

**Integer cache:** Java caches `Integer` objects for -128 to 127. `==` comparison works in this range but may fail outside it.

```java
Integer a = 127; Integer b = 127;
System.out.println(a == b);   // true  — cached

Integer c = 128; Integer d = 128;
System.out.println(c == d);   // false — different objects!
System.out.println(c.equals(d)); // true — always use equals() for content comparison
```

**Project example** — when storing `int` productQuantity into a `Map<String, Integer>`, autoboxing converts it automatically. But comparing map values with `==` instead of `.equals()` caused a production bug where quantities > 127 were never matched.

---

## 1.10 Upcasting & Downcasting

| Aspect | Upcasting | Downcasting |
|---|---|---|
| Direction | Child → Parent reference | Parent ref → Child type |
| Automatic? | Yes (implicit) | No (explicit cast required) |
| Safe? | Always safe | Risk of `ClassCastException` |
| Methods visible | Only parent methods | All child methods accessible |
| Use case | Runtime polymorphism | Access child-specific methods |

```java
Animal a = new Dog();        // Upcasting — implicit, safe
// a.bark() — ERROR, Animal doesn't know bark()

Dog d = (Dog) a;             // Downcasting — explicit
d.bark();                    // OK — a was actually a Dog

// Safe downcasting pattern
if (a instanceof Dog dog) {  // Java 16+ pattern matching
    dog.bark();
}
```

**Project example** — `List<Vehicle>` contains `Car` and `Truck` objects. Upcasting lets them be stored uniformly. When a specific method like `getTowingCapacity()` is needed, downcast safely with `instanceof` check.

---

## 1.11 IS-A vs HAS-A Relationship

| Relationship | What it means | Java keyword | Example |
|---|---|---|---|
| IS-A | Inheritance: child IS a type of parent | `extends` / `implements` | `Dog IS-A Animal → class Dog extends Animal` |
| HAS-A | Composition: class contains another object as field | field declaration | `Car HAS-A Engine → Engine e = new Engine()` |

Prefer **HAS-A (Composition)** over **IS-A (Inheritance)** for flexibility. Changes to parent break child (fragile base class problem).

```java
// IS-A (Inheritance)
class Dog extends Animal { }       // Dog IS-A Animal

// HAS-A (Composition)
class Car {
    private Engine engine;         // Car HAS-A Engine
    Car() { this.engine = new Engine(); }
    void start() { engine.ignite(); }
}
```

**Project example** — `OrderService` HAS-A `PaymentService` (composition) rather than extending it. If payment logic changes, `OrderService` is not impacted as long as the interface contract holds.

---

## 1.12 Enums

Enums are special classes with a fixed set of named constants. Each constant is an instance of the enum type.

```java
// Basic enum
enum Day { MON, TUE, WED, THU, FRI, SAT, SUN }

Day today = Day.MON;
switch(today) {
    case SAT: case SUN: System.out.println("Weekend"); break;
    default: System.out.println("Weekday");
}

// Enum with fields and methods
enum OrderStatus {
    PENDING("Awaiting Payment"),
    CONFIRMED("Order Placed"),
    SHIPPED("In Transit"),
    DELIVERED("Completed");

    private final String label;
    OrderStatus(String label) { this.label = label; }
    public String getLabel() { return label; }
}

// Usage
OrderStatus status = OrderStatus.SHIPPED;
System.out.println(status.getLabel()); // "In Transit"
```

Enum utilities: `values()` → all constants, `valueOf(String)` → constant by name, `ordinal()` → position (0-based), `name()` → string name.

**Project example** — Using `OrderStatus` enum prevents invalid status strings like `"shiped"` from being stored in DB. JPA `@Enumerated(EnumType.STRING)` stores the name; switching from String to enum required zero DB migration.

---

# Section 2: Core Java — Advanced

---

## 2.1 Generics & Type Erasure

Generics provide type-safe code at compile time; the type parameter is erased at runtime (replaced by `Object` or bound type).

```java
// Generic class
class Box<T> {
    private T value;
    Box(T value) { this.value = value; }
    T get() { return value; }
}
Box<String> sb = new Box<>("Hello");
Box<Integer> ib = new Box<>(42);

// Generic method
<T extends Comparable<T>> T max(T a, T b) {
    return a.compareTo(b) > 0 ? a : b;
}
```

### Wildcards

```java
// Upper bounded — ? extends T: read only (producer)
void printList(List<? extends Number> list) {
    for (Number n : list) System.out.println(n);
}
// Can pass List<Integer>, List<Double>, etc.

// Lower bounded — ? super T: write only (consumer)
void addNumbers(List<? super Integer> list) {
    list.add(1);
    list.add(2);
}
```

> **NOTE:** PECS rule: **Producer Extends, Consumer Super**. If you're only reading from a collection, use `? extends T`. If only writing, use `? super T`.

### Type Erasure

At runtime, all generic type information is erased. `Box<String>` and `Box<Integer>` are both just `Box`. You cannot do: `new T()`, `instanceof Box<String>`, or `T.class`.

---

## 2.2 Comparable vs Comparator

| Aspect | Comparable | Comparator |
|---|---|---|
| Interface | `java.lang.Comparable<T>` | `java.util.Comparator<T>` |
| Method | `compareTo(T o)` | `compare(T o1, T o2)` |
| Implemented in | The class itself | Separate class or lambda |
| Sort order | One natural ordering | Multiple custom orderings |
| Modifies class | Yes | No |
| Used by | `Collections.sort`, `TreeSet`, `TreeMap` | `Collections.sort`, `Stream.sorted` |

```java
// Comparable — natural ordering
class Employee implements Comparable<Employee> {
    String name; int salary;
    @Override
    public int compareTo(Employee other) {
        return Integer.compare(this.salary, other.salary);
    }
}

// Comparator — custom ordering (Java 8 lambda)
Comparator<Employee> byName   = Comparator.comparing(Employee::getName);
Comparator<Employee> bySalary = Comparator.comparingInt(Employee::getSalary).reversed();

employees.sort(byName.thenComparing(bySalary));
```

**Project example** — `Product` implements `Comparable` for default price-based sorting in `TreeSet`. Custom `Comparator` lambdas are passed to `stream().sorted()` for different API endpoints (sort by name, rating, or price).

---

## 2.3 Collections Framework

### Core Interfaces

| Interface | Contract / Guarantee | Key Implementations |
|---|---|---|
| `List<E>` | Ordered, duplicates allowed, index-based | `ArrayList`, `LinkedList`, `Vector` |
| `Set<E>` | No duplicates, no index | `HashSet`, `LinkedHashSet`, `TreeSet` |
| `Queue<E>` | FIFO (head/tail), for processing order | `LinkedList`, `PriorityQueue`, `ArrayDeque` |
| `Deque<E>` | Double-ended queue (stack + queue) | `ArrayDeque`, `LinkedList` |
| `Map<K,V>` | Key→Value pairs, no duplicate keys | `HashMap`, `LinkedHashMap`, `TreeMap`, `ConcurrentHashMap` |

### List: ArrayList vs LinkedList

| Operation | ArrayList | LinkedList |
|---|---|---|
| Internal structure | Dynamic array (`Object[]`) | Doubly-linked list of nodes |
| Random access `get(i)` | O(1) — direct index | O(n) — traverse from head |
| Add at end | O(1) amortized (resize occasionally) | O(1) — append node |
| Add/remove at middle | O(n) — shift elements | O(1) with iterator, O(n) to find position |
| Memory | Less (contiguous array) | More (node + prev/next pointers) |
| Best use case | Frequent reads, rare structural change | Frequent insert/delete at ends |

**Project example** — `productList` in the catalog page uses `ArrayList` (frequent random access by index). A `LinkedList` is used as a `Queue<Task>` for background image-processing jobs where items are always added at tail and removed from head.

### Map: HashMap Internals

- HashMap uses an array of buckets. Each bucket holds a linked list (or red-black tree if size > 8).
- Key hashing: `hash = key.hashCode() XOR (key.hashCode() >>> 16)`, `index = hash & (capacity - 1)`
- **Put:** calculate hash → find bucket → check key exists (`equals()`) → insert/update node.
- **Tree conversion:** if a bucket has > 8 entries AND table size >= 64, linked list converts to red-black tree for O(log n) lookup.
- **Resize:** when `size > capacity × loadFactor` (default 0.75), doubles capacity and rehashes all entries.

### HashMap vs Hashtable vs ConcurrentHashMap

| Feature | HashMap | Hashtable | ConcurrentHashMap |
|---|---|---|---|
| Thread Safe | No | Yes (full sync) | Yes (segment/bucket lock) |
| Null key | 1 null key allowed | Not allowed | Not allowed |
| Null value | Allowed | Not allowed | Not allowed |
| Performance | Best single-thread | Slowest (full lock) | Best multi-thread |
| Legacy? | No | Yes — avoid | No — prefer for concurrency |
| Locking | No locks | Locks entire table | Locks per bucket (Java 8+) |

**Project example** — `sessionCache` uses `ConcurrentHashMap<String, UserSession>` because multiple request threads read/write it. `HashMap` was initially used but caused `ConcurrentModificationException` under load.

### Set: HashSet vs LinkedHashSet vs TreeSet

| Feature | HashSet | LinkedHashSet | TreeSet |
|---|---|---|---|
| Order | No order | Insertion order | Natural / Comparator order (sorted) |
| Null | 1 null allowed | 1 null allowed | null not allowed (`compareTo` throws NPE) |
| Performance | O(1) add/contains | O(1) add/contains | O(log n) add/contains |
| Backed by | `HashMap` | `LinkedHashMap` | Red-Black Tree (`TreeMap`) |
| Use case | Fast lookup, no order | Maintain insertion order | Always sorted output |

### Fail-fast vs Fail-safe Iterators

| Aspect | Fail-fast | Fail-safe |
|---|---|---|
| Throws | `ConcurrentModificationException` if modified during iteration | No exception |
| How it works | `modCount` counter check | Snapshot (`CopyOnWriteArrayList`) or weakly consistent view of the live data (`ConcurrentHashMap`, may or may not show later changes) |
| Memory | No extra memory | A copy on each write for `CopyOnWriteArrayList`; no copy for `ConcurrentHashMap` |
| Examples | `ArrayList`, `HashMap`, `HashSet` | `CopyOnWriteArrayList`, `ConcurrentHashMap` |
| Use case | Single-threaded, debug help | Multi-threaded safe iteration |

```java
// Fail-fast example
List<String> list = new ArrayList<>(Arrays.asList("a","b","c"));
for (String s : list) {
    list.remove(s);      // throws ConcurrentModificationException!
}

// Safe removal with Iterator
Iterator<String> it = list.iterator();
while (it.hasNext()) {
    if (it.next().equals("b")) it.remove();  // safe
}
```

---

### Immutable Collections (`List.of`, Java 9+)

```java
List<String> fixedList = List.of("a", "b");                     // unmodifiable, no nulls
Set<Integer> ids = Set.of(1, 2, 3);                             // duplicates throw, order is unspecified
Map<String, Integer> limits = Map.of("free", 10, "pro", 100);

List<String> source = new ArrayList<>(List.of("x"));
List<String> view = Collections.unmodifiableList(source);       // a read-only VIEW
List<String> copy = List.copyOf(source);                        // an independent COPY
source.add("y");                                                // view.size() is 2, copy.size() is 1

Map<String, List<String>> byTeam = new HashMap<>();
byTeam.computeIfAbsent("qa", k -> new ArrayList<>()).add("Asha");   // create the list on first use
```

`List.of` differs from `Arrays.asList`: `asList` allows `set` and `null` and writes through to the array. Immutable means the collection cannot change; the objects inside it still can.

### Sequenced Collections (Java 21)

`List`, `Deque`, `LinkedHashSet`, `LinkedHashMap` and sorted collections now share one API for the first element, the last element and reverse order.

```java
List<Integer> list = new ArrayList<>(List.of(1, 2, 3));
list.getFirst();              // 1   (was list.get(0))
list.getLast();               // 3   (was list.get(list.size() - 1))
list.addFirst(0);             // [0, 1, 2, 3]
list.removeLast();            // [0, 1, 2]
list.reversed();              // [2, 1, 0], a view backed by the list

LinkedHashSet<String> seen = new LinkedHashSet<>(List.of("a", "b", "c"));
seen.getLast();               // "c"

LinkedHashMap<String, Integer> scores = new LinkedHashMap<>();
scores.put("x", 1);
scores.put("y", 2);
scores.firstEntry();          // x=1
scores.pollLastEntry();       // removes and returns y=2
```

---

## 2.4 Exception Handling

### Hierarchy

```
Throwable
├── Error           (JVM-level: OutOfMemoryError, StackOverflowError — don't catch)
└── Exception
    ├── RuntimeException (Unchecked — compiler does NOT require handling)
    │   ├── NullPointerException
    │   ├── ArrayIndexOutOfBoundsException
    │   ├── ClassCastException
    │   └── IllegalArgumentException
    └── Checked exceptions (compiler REQUIRES try-catch or throws)
        ├── IOException
        ├── SQLException
        └── FileNotFoundException
```

### throw vs throws

| Keyword | Purpose | Location |
|---|---|---|
| `throw` | Actually throw an exception instance | Inside method body |
| `throws` | Declare that method may throw checked exceptions | Method signature |

```java
void checkAge(int age) throws IllegalArgumentException {  // 'throws' in signature
    if (age < 0) throw new IllegalArgumentException("Age cannot be negative"); // 'throw' in body
}
```

### try-with-resources (Java 7+)

Automatically closes resources that implement `AutoCloseable`. No need for `finally` block to close.

```java
// Old way — verbose
BufferedReader br = null;
try {
    br = new BufferedReader(new FileReader("file.txt"));
    System.out.println(br.readLine());
} catch (IOException e) {
    e.printStackTrace();
} finally {
    if (br != null) try { br.close(); } catch (IOException e) { }
}

// New way — try-with-resources
try (BufferedReader br = new BufferedReader(new FileReader("file.txt"))) {
    System.out.println(br.readLine());
} catch (IOException e) {
    e.printStackTrace();
}  // br.close() called automatically
```

**Project example** — `CsvImportService` reads uploaded files using try-with-resources. Previously, unclosed streams caused file descriptor leaks under heavy upload load on the server.

### Multi-catch (Java 7+) & Exception Chaining

```java
// Multi-catch
try {
    // risky code
} catch (IOException | SQLException e) {  // catch multiple in one block
    log.error("DB or IO error", e);
}

// Exception chaining — preserve original cause
try {
    conn = dataSource.getConnection();
} catch (SQLException e) {
    throw new RepositoryException("Failed to connect", e);  // your own RuntimeException subclass
}
```

### Custom Exception

```java
// Custom checked exception
public class InsufficientFundsException extends Exception {
    private final BigDecimal amount;
    public InsufficientFundsException(BigDecimal amount) {
        super("Insufficient funds. Short by: " + amount);
        this.amount = amount;
    }
    public BigDecimal getAmount() { return amount; }
}

// Custom unchecked exception
public class OrderNotFoundException extends RuntimeException {
    public OrderNotFoundException(Long orderId) {
        super("Order not found: " + orderId);
    }
}
```

### Finally Block Behavior

`finally` always executes — even if an exception is thrown or caught.

Skipped only if: JVM exits via `System.exit()`, thread is killed, JVM crash.

```java
try {
    return 1;
} finally {
    System.out.println("This runs even before return!");  // prints
    // return 2;   // DANGEROUS: overrides the try's return value
}
```

---

## 2.5 Inner & Nested Classes

| Type | Declaration | Access Outer? | Object Needed? | Use Case |
|---|---|---|---|---|
| Static Nested Class | `static class` inside class | Only static members | No | Helper class logically grouped with outer |
| Inner Class (non-static) | `class` inside class | All members incl private | Yes — `outer.new Inner()` | Tightly coupled to outer object |
| Local Class | `class` inside a method | Local effectively-final vars | No — created in method | Complex method-level logic |
| Anonymous Class | `new Interface() { }` | Effectively-final vars | Implicit at definition | One-time use, old pre-lambda pattern |

```java
// Static nested class
class Outer {
    private static int x = 10;
    static class StaticNested {
        void show() { System.out.println(x); }  // can access static x
    }
}
Outer.StaticNested ns = new Outer.StaticNested();

// Anonymous class (pre-Java 8 pattern)
Runnable r = new Runnable() {
    public void run() { System.out.println("Running"); }
};
// Java 8+: replaced by lambda
Runnable r2 = () -> System.out.println("Running");
```

---

## 2.6 Object Class Methods

Every class inherits from `java.lang.Object`. Key methods to understand and override:

| Method | Default behavior | When to override | Key rule |
|---|---|---|---|
| `equals(Object o)` | Reference equality (`==`) | Logical equality needed | If you override equals, MUST override hashCode |
| `hashCode()` | Object memory address | When equals is overridden | Equal objects MUST have same hashCode |
| `toString()` | `ClassName@hexHashCode` | Meaningful string representation | Always override for debugging |
| `clone()` | Shallow copy | Need copy of object | Implement `Cloneable`, beware deep copy issues |
| `finalize()` | Called before GC | Avoid — deprecated Java 9 | Unreliable, use try-finally/AutoCloseable instead |

```java
class Point {
    int x, y;
    Point(int x, int y) { this.x = x; this.y = y; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Point)) return false;
        Point p = (Point) o;
        return x == p.x && y == p.y;
    }

    @Override
    public int hashCode() {
        return Objects.hash(x, y);  // consistent with equals
    }

    @Override
    public String toString() { return "Point(" + x + ", " + y + ")"; }
}
```

> **NOTE:** hashCode/equals contract: if `a.equals(b)` is true, then `a.hashCode() == b.hashCode()` must also be true. Violation causes `HashMap`/`HashSet` to break.

**Project example** — `User` entity had `equals` based on `id`, but `hashCode` was the default (memory address). `Set<User>` allowed duplicate users and `HashMap` lookups failed after object state changed. Fix: both based on `id` field.

---

## 2.7 Date and Time (`java.time`)

The `java.time` types are immutable and thread-safe. They replace `Date`, `Calendar` and `SimpleDateFormat`.

| Type | Holds |
|---|---|
| `LocalDate`, `LocalTime`, `LocalDateTime` | Date and/or time with **no** time zone |
| `Instant` | A point on the UTC timeline |
| `ZonedDateTime` | Date, time and zone rules (handles daylight saving) |
| `OffsetDateTime` | Date, time and a fixed UTC offset |
| `Duration` / `Period` | Amount of time in seconds and nanos / in years, months and days |

```java
LocalDate date = LocalDate.of(2026, 1, 31);                     // date only
LocalDate next = date.plusMonths(1);                            // 2026-02-28 (clamped to month end)
long days = ChronoUnit.DAYS.between(date, next);                // 28

Instant now = Instant.now();                                    // a point on the UTC timeline: store this
ZonedDateTime india = ZonedDateTime.of(
        LocalDateTime.of(2026, 3, 1, 9, 30), ZoneId.of("Asia/Kolkata"));
Instant instant = india.toInstant();                            // 2026-03-01T04:00:00Z

Duration timeout = Duration.ofSeconds(90);                      // time based
Period age = Period.between(LocalDate.of(2000, 5, 1), date);    // date based: 25 years, 8 months

DateTimeFormatter fmt = DateTimeFormatter.ofPattern("dd/MM/yyyy");   // immutable, thread-safe
LocalDate parsed = LocalDate.parse("05/04/2026", fmt);          // 5 April 2026

Clock fixed = Clock.fixed(Instant.parse("2026-01-01T00:00:00Z"), ZoneOffset.UTC);
LocalDate today = LocalDate.now(fixed);                         // pass a Clock in to make tests repeatable
```

---

## 2.8 File I/O (`java.nio.file`)

```java
Path file = dir.resolve("orders.csv");
Files.writeString(file, "id,total\n1,20\n2,35\n");               // UTF-8 by default
Files.writeString(file, "3,15\n", StandardOpenOption.APPEND);

List<String> all = Files.readAllLines(file);                     // small files only

int total;
try (Stream<String> lines = Files.lines(file)) {                 // lazy: close it
    total = lines.skip(1).mapToInt(l -> Integer.parseInt(l.split(",")[1])).sum();
}

try (BufferedWriter out = Files.newBufferedWriter(dir.resolve("out.txt"), StandardCharsets.UTF_8)) {
    out.write("total=" + total);
    out.newLine();
}

Files.copy(file, dir.resolve("backup.csv"), StandardCopyOption.REPLACE_EXISTING);
Files.deleteIfExists(dir.resolve("backup.csv"));
```

Use `Files.lines` or a `BufferedReader` for large files, so the whole file is not held in memory. For binary data use `Files.newInputStream` and `newOutputStream`.

---

## 2.9 HTTP Client (Java 11+)

The built-in `java.net.http.HttpClient` supports HTTP/1.1 and HTTP/2, with blocking and asynchronous calls.

```java
HttpClient client = HttpClient.newBuilder()
        .connectTimeout(Duration.ofSeconds(5))
        .build();                                               // immutable: reuse one instance

HttpRequest request = HttpRequest.newBuilder(URI.create(args[0] + "/users"))
        .timeout(Duration.ofSeconds(10))
        .header("Content-Type", "application/json")
        .POST(HttpRequest.BodyPublishers.ofString("{\"name\":\"Asha\"}"))
        .build();

HttpResponse<String> response = client.send(request, HttpResponse.BodyHandlers.ofString());
System.out.println(response.statusCode() + " " + response.body());   // a 4xx or 5xx does not throw

CompletableFuture<Integer> status = client
        .sendAsync(request, HttpResponse.BodyHandlers.discarding())
        .thenApply(HttpResponse::statusCode);
```

---

# Section 3: Concurrency & Multithreading

---

## 3.1 Thread Lifecycle

| State | Meaning | Transition |
|---|---|---|
| NEW | Thread created, not started | After `new Thread()` |
| RUNNABLE | Running or ready to run | After `start()` call |
| BLOCKED | Waiting to acquire a monitor lock | Trying to enter synchronized block held by another thread |
| WAITING | Waiting indefinitely for notification | After `wait()`, `join()` with no timeout |
| TIMED_WAITING | Waiting for specified time | After `sleep(ms)`, `wait(ms)`, `join(ms)` |
| TERMINATED | Execution complete | After `run()` returns or throws |

---

## 3.2 Creating Threads

```java
// Way 1: Extend Thread
class MyThread extends Thread {
    @Override public void run() { System.out.println("Thread: " + getName()); }
}
new MyThread().start();

// Way 2: Implement Runnable (preferred — separates task from execution mechanism)
Runnable task = () -> System.out.println("Runnable thread");
new Thread(task).start();

// Way 3: Callable (returns a value)
Callable<Integer> callable = () -> 42;
FutureTask<Integer> ft = new FutureTask<>(callable);
new Thread(ft).start();
int result = ft.get();  // blocks until complete
```

### start() vs run()

| Method | Effect |
|---|---|
| `start()` | Creates a NEW thread and executes `run()` in that thread |
| `run()` | Executes `run()` in the CURRENT (calling) thread — no new thread created |

---

## 3.3 Synchronization

Ensures only one thread accesses a critical section at a time. Java uses monitor locks.

```java
class Counter {
    private int count = 0;

    // Synchronized method — locks 'this' object
    public synchronized void increment() { count++; }

    // Synchronized block — finer granularity
    public void incrementBlock() {
        synchronized (this) { count++; }
    }

    public int getCount() { return count; }
}
```

> **NOTE:** `count++` is NOT atomic! It's read-modify-write — 3 operations. Without sync, two threads can both read same value, both add 1, and write same result → lost update.

**Project example** — `InventoryService.reserveStock()` must be synchronized to prevent overselling. Two concurrent checkout requests for the last item both passed the `stock > 0` check before synchronization was added, resulting in -1 stock. `synchronized` only protects one JVM: with several application instances, use a database lock or a version check (optimistic locking).

---

## 3.4 `volatile` Keyword

Guarantees **visibility** — every read of a `volatile` variable goes directly to main memory; every write flushes to main memory immediately. Does **NOT** guarantee atomicity.

```java
class StatusChecker {
    private volatile boolean running = true;    // visible across threads

    void stop() { running = false; }            // main thread writes
    void check() {
        while (running) {                       // worker thread reads fresh value
            doWork();
        }
    }
}
```

**Use case:** `volatile` is sufficient for a simple boolean flag. NOT sufficient for `count++` (use `AtomicInteger` or `synchronized` instead).

---

## 3.5 `wait()`, `notify()`, `notifyAll()`

Used for thread communication. Must be called inside `synchronized` block on the same object.

```java
class Buffer {
    private int data;
    private boolean hasData = false;

    public synchronized void produce(int val) throws InterruptedException {
        while (hasData) wait();    // release lock and wait
        data = val;
        hasData = true;
        notify();                  // wake up consumer
    }

    public synchronized int consume() throws InterruptedException {
        while (!hasData) wait();   // wait for producer
        hasData = false;
        notify();                  // wake up producer
        return data;
    }
}
```

---

## 3.6 ExecutorService & Thread Pools

Creating a new Thread per task is expensive. ThreadPool reuses threads.

```java
// Common pool types
ExecutorService fixed   = Executors.newFixedThreadPool(4);     // fixed # threads
ExecutorService cached  = Executors.newCachedThreadPool();     // grows/shrinks
ExecutorService single  = Executors.newSingleThreadExecutor(); // 1 thread, queued
ScheduledExecutorService sched = Executors.newScheduledThreadPool(2);

// Submit tasks
Future<String> future = fixed.submit(() -> fetchDataFromAPI());
String result = future.get();  // blocks until done

// Always shut down
fixed.shutdown();                             // stops accepting tasks; does not wait
fixed.awaitTermination(30, TimeUnit.SECONDS); // waits for submitted tasks to finish
fixed.shutdownNow();                          // interrupts running tasks, returns queued ones
```

**Project example** — `ReportGenerationService` uses a fixed thread pool of 4 to process report export jobs. Without it, each report request spawned a new thread and the server ran out of memory under load.

---

## 3.7 CompletableFuture (Java 8+)

Non-blocking async computation with a fluent API. Can chain, combine, handle errors.

```java
// Basic async
CompletableFuture<String> cf = CompletableFuture.supplyAsync(() -> {
    // runs in ForkJoinPool
    return fetchDataFromDB();
});

// Chain operations
cf.thenApply(data -> data.toUpperCase())     // transform result
  .thenAccept(System.out::println)           // consume result
  .exceptionally(ex -> { log.error(ex); return null; });  // handle error

// Combine two futures
CompletableFuture<User>    userFuture    = CompletableFuture.supplyAsync(this::fetchUser);
CompletableFuture<Account> accountFuture = CompletableFuture.supplyAsync(this::fetchAccount);

CompletableFuture.allOf(userFuture, accountFuture)
    .thenRun(() -> {
        User user = userFuture.join();
        Account acc = accountFuture.join();
        buildDashboard(user, acc);
    });
```

**Project example** — order confirmation flow: user details, inventory check, and payment validation are fetched in parallel with `CompletableFuture.allOf()`, reducing response time from ~900ms (sequential) to ~350ms.

---

## 3.8 Concurrent Utilities

### CountDownLatch

A thread waits until other threads complete a set of operations.

```java
CountDownLatch latch = new CountDownLatch(3);  // wait for 3 tasks

// Worker threads
for (int i = 0; i < 3; i++) {
    executor.submit(() -> {
        doWork();
        latch.countDown();   // each worker decrements
    });
}

latch.await();  // main thread blocks until count reaches 0
System.out.println("All workers done");
```

**Use case:** wait for multiple microservice health checks before starting the application.

### CyclicBarrier

All threads wait at a barrier point until ALL have reached it, then proceed together.

```java
CyclicBarrier barrier = new CyclicBarrier(3, () -> System.out.println("All at barrier"));

// Each of 3 threads calls barrier.await() — all block until all 3 arrive
// Then all 3 continue together
// barrier can be reset and reused (unlike CountDownLatch)
```

**Use case:** parallel data partitions must each finish processing before the merge step.

### Semaphore

Controls number of threads that can access a resource concurrently.

```java
Semaphore semaphore = new Semaphore(5);  // max 5 concurrent connections

semaphore.acquire();   // blocks if no permits
try {
    useDBConnection();
} finally {
    semaphore.release();  // always release in finally
}
```

**Project example** — `ExternalApiClient` uses a `Semaphore(10)` to cap calls to a third-party API that allows 10 concurrent requests. A semaphore limits concurrency, not requests per second; use a rate limiter for that.

---

## 3.9 Deadlock

Two or more threads waiting indefinitely for locks held by each other.

```java
// Deadlock example
synchronized (lockA) {
    synchronized (lockB) { /* Thread 1 */ }
}
synchronized (lockB) {
    synchronized (lockA) { /* Thread 2 */ }  // deadlock!
}
```

### Deadlock Prevention

- **Lock ordering:** always acquire locks in the same consistent order.
- Use `tryLock()` with timeout (`ReentrantLock`): if you can't get the lock in time, back off.
- Avoid nested locks where possible.
- Use higher-level concurrent utilities (`ConcurrentHashMap`, `BlockingQueue`) instead of manual locking.

```java
ReentrantLock lockA = new ReentrantLock();
ReentrantLock lockB = new ReentrantLock();

if (lockA.tryLock(100, TimeUnit.MILLISECONDS)) {
    try {
        if (lockB.tryLock(100, TimeUnit.MILLISECONDS)) {
            try {
                // critical section
            } finally { lockB.unlock(); }
        }
    } finally { lockA.unlock(); }
}
```

---

## 3.10 `ThreadLocal`

Gives each thread its own copy of a variable. Typical uses: request or trace ids, and one `WebDriver` per thread in parallel tests.

```java
ThreadLocal<String> requestId = ThreadLocal.withInitial(() -> "none");

ExecutorService pool = Executors.newFixedThreadPool(1);
pool.submit(() -> {
    requestId.set("req-42");
    try {
        handle(requestId.get());          // any method on this thread can read it
    } finally {
        requestId.remove();               // pool threads are reused: without this the value leaks
    }
}).get();
String after = pool.submit(requestId::get).get();   // "none"
pool.shutdown();
```

---

## 3.11 Virtual Threads (Java 21)

A **virtual thread** is scheduled by the JVM, not the operating system. When it blocks on I/O it is unmounted from its **carrier** (platform) thread, so millions of them are possible.

```java
try (ExecutorService exec = Executors.newVirtualThreadPerTaskExecutor()) {   // one thread per task
    List<Future<Integer>> results = IntStream.range(0, 10_000)
            .mapToObj(i -> exec.submit(() -> {
                Thread.sleep(Duration.ofMillis(100));       // blocking parks the virtual thread only
                return i;
            }))
            .toList();
    System.out.println(results.getLast().get());            // 9999
}                                                           // close() waits for all tasks

Thread t = Thread.ofVirtual().name("worker").start(() -> System.out.println("hi"));
t.join();
```

| Do | Avoid |
|---|---|
| Use them for blocking, I/O-bound work | Using them to speed up CPU-bound work |
| Create one per task | Pooling them |
| Limit access to a scarce resource with a `Semaphore` | Relying on pool size as the limit |
| Keep `ThreadLocal` values small | Caching expensive objects per thread |

**Pinning:** on Java 21, blocking inside a `synchronized` block keeps the carrier thread occupied; prefer `ReentrantLock` around blocking calls. Java 24 removed most of this limitation.

---

# Section 4: Java 8–21 Features

---

## 4.1 Lambda Expressions

Concise way to represent a single-method interface (functional interface).

```java
// Syntax: (parameters) -> expression   OR   (parameters) -> { statements; }

// Before Java 8 — anonymous class
Runnable r = new Runnable() {
    public void run() { System.out.println("Running"); }
};

// Java 8+ — lambda
Runnable r = () -> System.out.println("Running");

// With parameters
Comparator<String> byLength = (a, b) -> Integer.compare(a.length(), b.length());

// With block body
Consumer<String> printer = s -> {
    String upper = s.toUpperCase();
    System.out.println(upper);
};
```

**Project example** — `orderList.sort((o1, o2) -> o1.getCreatedAt().compareTo(o2.getCreatedAt()))` replaces a verbose `Comparator` anonymous class.

---

## 4.2 Functional Interfaces

An interface with exactly ONE abstract method. Can have multiple `default`/`static` methods.

| Interface | Abstract Method | Use Case |
|---|---|---|
| `Predicate<T>` | `boolean test(T t)` | `filter()`, `removeIf()` |
| `Function<T,R>` | `R apply(T t)` | `map()`, transformation |
| `Consumer<T>` | `void accept(T t)` | `forEach()`, logging |
| `Supplier<T>` | `T get()` | lazy evaluation, factory |
| `BiFunction<T,U,R>` | `R apply(T t, U u)` | merge two values |
| `UnaryOperator<T>` | `T apply(T t)` | `replaceAll()`, same-type transform |
| `BinaryOperator<T>` | `T apply(T t1, T t2)` | `reduce()`, combining same type |
| `Comparator<T>` | `int compare(T o1, T o2)` | sort, ordered collections |

```java
Predicate<String>  isEmpty  = String::isEmpty;       // method reference
Predicate<String>  notEmpty = isEmpty.negate();      // composed predicate
Predicate<Integer> between  = n -> n > 0 && n < 100;

Function<String, Integer> strlen = String::length;
Function<Integer, String> intStr = String::valueOf;
Function<String, String>  strLen = strlen.andThen(intStr);  // compose
```

**Project example** — `validationRules` is a `List<Predicate<Order>>`. Each rule is checked with `rules.stream().allMatch(rule -> rule.test(order))`. New validation logic is added as a new predicate without changing existing code.

---

## 4.3 Method References

| Type | Syntax | Lambda Equivalent | Example |
|---|---|---|---|
| Static method | `Class::staticMethod` | `(x) -> Class.method(x)` | `Math::abs` |
| Instance method (specific) | `instance::method` | `(x) -> instance.method(x)` | `System.out::println` |
| Instance method (arbitrary) | `Class::instanceMethod` | `(obj) -> obj.method()` | `String::toLowerCase` |
| Constructor | `Class::new` | `(args) -> new Class(args)` | `ArrayList::new` |

```java
List<String> names = Arrays.asList("Alice", "Bob", "Charlie");

names.stream()
    .map(String::toUpperCase)        // instance method — arbitrary
    .forEach(System.out::println);   // instance method — specific

// Constructor reference
List<StringBuilder> builders = names.stream()
    .map(StringBuilder::new)         // new StringBuilder(name)
    .collect(Collectors.toList());
```

---

## 4.4 Streams API

Pipelines for processing sequences of elements. **Lazy:** intermediate ops run only when terminal op is called.

```java
// Stream pipeline: source → intermediate ops → terminal op
List<String> names = Arrays.asList("Alice","Bob","Charlie","Dave","Anna");

List<String> result = names.stream()
    .filter(n -> n.startsWith("A"))   // intermediate — filter
    .map(String::toUpperCase)          // intermediate — transform
    .sorted()                          // intermediate — sort
    .collect(Collectors.toList());     // terminal — collect
// result: ["ALICE", "ANNA"]
```

### Key Intermediate Operations

```java
stream.filter(predicate)            // keep elements matching predicate
stream.map(function)                // transform each element
stream.flatMap(function)            // flatten nested structures
stream.sorted()                     // natural order
stream.sorted(comparator)           // custom order
stream.distinct()                   // remove duplicates
stream.limit(n)                     // take first n
stream.skip(n)                      // skip first n
stream.peek(consumer)               // debug side-effect (doesn't change stream)
```

### Key Terminal Operations

```java
stream.collect(Collectors.toList())
stream.collect(Collectors.toSet())
stream.collect(Collectors.joining(", "))           // join strings
stream.collect(Collectors.groupingBy(Employee::getDept))   // group to Map
stream.forEach(consumer)
stream.count()
stream.findFirst()                                 // returns Optional
stream.anyMatch(predicate)                         // short-circuit
stream.allMatch(predicate)
stream.reduce(identity, BinaryOperator)
```

### flatMap Example

```java
// Problem: List of sentences, find all unique words
List<String> sentences = Arrays.asList("hello world", "java streams");

List<String> words = sentences.stream()
    .flatMap(s -> Arrays.stream(s.split(" ")))  // flatten to single stream
    .distinct()
    .sorted()
    .collect(Collectors.toList());
// ["hello", "java", "streams", "world"]
```

**Project example** — `orderItems` is a `List<Order>` where each order has a `List<Item>`. `flatMap(order -> order.getItems().stream())` flattens to a single `Stream<Item>` for total revenue calculation.

### Collectors.groupingBy

```java
Map<String, List<Employee>> byDept =
    employees.stream()
             .collect(Collectors.groupingBy(Employee::getDepartment));

// Count per group
Map<String, Long> countByDept =
    employees.stream()
             .collect(Collectors.groupingBy(Employee::getDepartment, Collectors.counting()));
```

### Parallel Streams

```java
list.parallelStream()   // or: list.stream().parallel()
    .map(this::expensiveOp)
    .collect(Collectors.toList());
```

| Aspect | Sequential Stream | Parallel Stream |
|---|---|---|
| Thread usage | Single thread | ForkJoinPool common pool |
| Performance | Better for small data | Better for large data, CPU-bound tasks |
| Order | Maintains encounter order | `collect` keeps encounter order; `forEach` does not (use `forEachOrdered`) |
| State sharing | Safe | Unsafe with shared mutable state |
| Overhead | None | Thread coordination overhead |

---

## 4.5 Optional (Java 8)

A container for a nullable value. Eliminates explicit null checks and prevents `NullPointerException`.

```java
// Creating
Optional<String> empty   = Optional.empty();
Optional<String> of      = Optional.of("Java");      // throws NPE if null
Optional<String> nullable = Optional.ofNullable(getNameOrNull());

// Using
nullable.isPresent()                     // true if value present
nullable.isEmpty()                       // true if empty (Java 11)
nullable.get()                           // value or NoSuchElementException
nullable.orElse("default")              // value or default
nullable.orElseGet(() -> compute())     // value or lazy default
nullable.orElseThrow(() -> new NotFoundException())

// Transform
nullable.map(String::toUpperCase)        // apply if present
nullable.filter(s -> s.length() > 3)    // keep if matches
nullable.flatMap(s -> findUser(s))       // avoid nested Optional

// Real-world pattern
Optional<User> userOpt = userRepository.findById(id);
userOpt.orElseThrow(() -> new UserNotFoundException(id));
```

**Project example** — `findByEmail()` returns `Optional<User>`. The caller chains `.orElseThrow(...)` for authenticated endpoints and `.orElse(null)` for optional profile lookups, eliminating null checks throughout the service layer.

---

## 4.6 Java 10+ — `var` (Local Variable Type Inference)

```java
var list = new ArrayList<String>();       // inferred as ArrayList<String>
var map  = new HashMap<String, Integer>(); // inferred as HashMap<String,Integer>

// OK in for loops
for (var entry : map.entrySet()) {
    System.out.println(entry.getKey() + "=" + entry.getValue());
}

// NOT allowed: fields, method params, return types, or without initializer
// var x;               // Error — no initializer
// var list = null;     // Error — can't infer from null
```

---

## 4.7 Java 14/15 — Text Blocks

```java
// Before — messy string escaping
String json = "{\n  \"name\": \"Java\"\n}";

// After — text block (Java 15 standard)
String json = """
        {
          "name": "Java",
          "version": 21
        }
        """;

// SQL query example
String sql = """
        SELECT u.id, u.name, o.total
        FROM users u
        JOIN orders o ON u.id = o.user_id
        WHERE u.active = true
        """;
```

---

## 4.8 Java 16 — Records

Records are immutable data classes. Compiler auto-generates constructor, getters, `equals`, `hashCode`, `toString`.

```java
// Before (verbose)
public class Point {
    private final int x, y;
    public Point(int x, int y) { this.x = x; this.y = y; }
    public int x() { return x; }
    public int y() { return y; }
    @Override public boolean equals(Object o) { ... }
    @Override public int hashCode() { ... }
    @Override public String toString() { ... }
}

// After — Record (Java 16+)
public record Point(int x, int y) {}

// Custom compact constructor for validation
public record OrderRequest(String productId, int quantity) {
    public OrderRequest {
        if (quantity <= 0) throw new IllegalArgumentException("Quantity must be > 0");
    }
}
```

**Project example** — `ApiResponse<T>` record replaces a 50-line boilerplate class: `record ApiResponse<T>(T data, String message, int statusCode) {}`.

---

## 4.9 Java 17 — Sealed Classes

Restrict which classes can extend or implement a type. Improves modeling of closed hierarchies.

```java
abstract sealed class Shape permits Circle, Rectangle, Triangle {}

final class Circle    extends Shape { double radius; }
final class Rectangle extends Shape { double width, height; }
non-sealed class Triangle extends Shape { }  // can be further extended

// Works great with pattern matching switch
double area = switch (shape) {
    case Circle c    -> Math.PI * c.radius * c.radius;
    case Rectangle r -> r.width * r.height;
    case Triangle t  -> computeTriangleArea(t);
};
```

---

## 4.10 Java 21 — Pattern Matching for switch

```java
// Old style
if (obj instanceof String s) {
    System.out.println(s.toUpperCase());
} else if (obj instanceof Integer i) {
    System.out.println(i * 2);
}

// Java 21 pattern matching switch
String result = switch (obj) {
    case String s  -> s.toUpperCase();
    case Integer i -> String.valueOf(i * 2);
    case null      -> "null value";
    default        -> "unknown: " + obj;
};
```

---

## 4.11 Java 21 — Record Patterns

A record pattern checks the type and takes the record apart in one step. Patterns nest, and `when` adds a condition.

```java
record Point(int x, int y) {}
record Line(Point from, Point to) {}

static String describe(Object o) {
    return switch (o) {
        case Line(Point(var x1, var y1), Point(var x2, var y2)) when x1 == x2 -> "vertical line at x=" + x1;
        case Line(Point from, Point to) -> "line from " + from + " to " + to;
        case Point(int x, int y) when x == 0 && y == 0 -> "origin";
        case Point(int x, int y) -> "point " + x + "," + y;
        default -> "unknown";
    };
}

static int sumOf(Object o) {
    return (o instanceof Point(int x, int y)) ? x + y : 0;    // binds x and y in one step
}
```

With a `sealed` interface the compiler knows every subtype, so the `switch` needs no `default` and fails to compile when a new subtype is not handled.

---

# Section 5: Quick Reference Cheat Sheets

---

## 5.1 Primitive Data Types

| Type | Size | Range | Default | Wrapper Class |
|---|---|---|---|---|
| `byte` | 1 byte (8 bits) | -128 to 127 | 0 | `Byte` |
| `short` | 2 bytes (16 bits) | -32,768 to 32,767 | 0 | `Short` |
| `int` | 4 bytes (32 bits) | -2^31 to 2^31-1 | 0 | `Integer` |
| `long` | 8 bytes (64 bits) | -2^63 to 2^63-1 | 0L | `Long` |
| `float` | 4 bytes (32 bits) | ~1.4e-45 to ~3.4e38 (7 decimal digits) | 0.0f | `Float` |
| `double` | 8 bytes (64 bits) | ~4.9e-324 to ~1.8e308 (15 decimal digits) | 0.0 | `Double` |
| `char` | 2 bytes (16 bits) | 0 to 65,535 (Unicode `\u0000` to `￿`) | `\u0000` | `Character` |
| `boolean` | JVM-dependent — see [1.2](#12-data-types) | `true` / `false` | false | `Boolean` |

---

## 5.2 Collections Time Complexity

| Collection | get / containsKey | add / put | remove | Notes |
|---|---|---|---|---|
| `ArrayList` | O(1) | O(1) amortized | O(n) | Dynamic array; fast random access |
| `LinkedList` | O(n) | O(1) at head/tail | O(1) with iterator | Doubly linked; good for ends |
| `HashSet` | O(1) avg | O(1) avg | O(1) avg | No duplicates; no order |
| `LinkedHashSet` | O(1) avg | O(1) avg | O(1) avg | No duplicates; insertion order |
| `TreeSet` | O(log n) | O(log n) | O(log n) | No duplicates; always sorted |
| `HashMap` | O(1) avg | O(1) avg | O(1) avg | Key-value; no order |
| `LinkedHashMap` | O(1) avg | O(1) avg | O(1) avg | Key-value; insertion order |
| `TreeMap` | O(log n) | O(log n) | O(log n) | Key-value; sorted by key |
| `PriorityQueue` | O(n) | O(log n) | O(log n) | Min-heap; `peek()` is O(1) |
| `ArrayDeque` | O(n) | O(1) amortized | O(1) at ends | Faster than LinkedList for stack/queue |

---

## 5.3 Stream Operations Reference

| Operation | Type | Description | Example |
|---|---|---|---|
| `filter()` | Intermediate | Keep elements matching predicate | `.filter(x -> x > 5)` |
| `map()` | Intermediate | Transform each element | `.map(String::toUpperCase)` |
| `flatMap()` | Intermediate | Flatten nested streams | `.flatMap(List::stream)` |
| `sorted()` | Intermediate | Sort | `.sorted(Comparator.reverseOrder())` |
| `distinct()` | Intermediate | Remove duplicates | `.distinct()` |
| `limit(n)` | Intermediate | Take first n | `.limit(10)` |
| `skip(n)` | Intermediate | Skip first n | `.skip(5)` |
| `peek()` | Intermediate | Debug side-effect | `.peek(System.out::println)` |
| `collect()` | Terminal | Gather into collection | `.collect(Collectors.toList())` |
| `forEach()` | Terminal | Consume each element | `.forEach(System.out::println)` |
| `reduce()` | Terminal | Fold all to one value | `.reduce(0, Integer::sum)` |
| `count()` | Terminal | Count total elements | `.count()` |
| `findFirst()` | Terminal | First element as Optional | `.findFirst()` |
| `anyMatch()` | Terminal | True if any match (short-circuit) | `.anyMatch(x -> x > 0)` |
| `allMatch()` | Terminal | True if all match | `.allMatch(x -> x > 0)` |
| `noneMatch()` | Terminal | True if none match | `.noneMatch(x -> x < 0)` |
| `min()` / `max()` | Terminal | Find min/max | `.max(Comparator.naturalOrder())` |
| `groupingBy()` | Collector | Group into Map | `Collectors.groupingBy(Employee::getDept)` |
| `partitioningBy()` | Collector | Split into true/false | `Collectors.partitioningBy(e -> e.getSalary() > 50000)` |
| `joining()` | Collector | Concatenate strings | `Collectors.joining(", ", "[", "]")` |
| `counting()` | Collector | Count per group | `Collectors.groupingBy(dept, Collectors.counting())` |
| `toMap()` | Collector | Collect to Map | `Collectors.toMap(e -> e.getId(), e -> e.getName())` |

---

## 5.4 Functional Interfaces Reference

| Interface | Abstract Method | Use Case | Example Lambda |
|---|---|---|---|
| `Predicate<T>` | `boolean test(T t)` | `filter()` — test a condition | `x -> x > 0` |
| `Function<T,R>` | `R apply(T t)` | `map()` — transform | `String::length` |
| `Consumer<T>` | `void accept(T t)` | `forEach()` — consume | `System.out::println` |
| `Supplier<T>` | `T get()` | Lazy init, factory | `ArrayList::new` |
| `BiFunction<T,U,R>` | `R apply(T t, U u)` | Combine two inputs | `(a, b) -> a + b` |
| `BiConsumer<T,U>` | `void accept(T t, U u)` | `forEach` on Map entries | `(k, v) -> map.put(k, v*2)` |
| `UnaryOperator<T>` | `T apply(T t)` | Same type in/out | `String::toUpperCase` |
| `BinaryOperator<T>` | `T apply(T t1, T t2)` | `reduce()` | `Integer::sum` |
| `Comparator<T>` | `int compare(T o1, T o2)` | Sorting | `Comparator.comparing(Person::getAge)` |
| `Runnable` | `void run()` | Thread tasks, no return | `() -> System.out.println("Hello")` |
| `Callable<V>` | `V call()` | Thread tasks with return | `() -> fetchData()` |

---

*End of Document — Java Complete Reference Guide*
