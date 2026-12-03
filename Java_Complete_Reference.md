# Java Complete Reference Guide

*Last updated: 2026-12-03.*

> Core Java · Concurrency · Java 8–21 · Design Patterns · Spring Boot

---

## Table of Contents

- [Section 1: Java Fundamentals](#section-1-java-fundamentals)
- [Section 2: Core Java — Advanced](#section-2-core-java--advanced)
- [Section 3: Concurrency & Multithreading](#section-3-concurrency--multithreading)
- [Section 4: Java 8–21 Features](#section-4-java-821-features)
- [Section 5: Design Patterns](#section-5-design-patterns)
- [Section 6: Spring Boot & Microservices](#section-6-spring-boot--microservices)
- [Section 7: Quick Reference Cheat Sheets](#section-7-quick-reference-cheat-sheets)

---

# Section 1: Java Fundamentals

## 1.1 JVM Architecture & Memory Model

The JVM (Java Virtual Machine) provides platform independence. It loads, verifies, and executes bytecode.

### JVM Memory Areas

| Memory Area | What it Stores | Shared? | Key Points |
|---|---|---|---|
| Method Area (Metaspace) | Class metadata, static variables, constant pool | Yes – all threads | OOM if too many classes loaded |
| Heap | All objects and instance variables | Yes – all threads | GC runs here; divided into Young/Old Gen |
| Stack | Method frames: local vars, operand stack, references | No – per thread | StackOverflowError on deep recursion |
| PC Register | Address of current bytecode instruction | No – per thread | Undefined for native methods |
| Native Method Stack | Native (C/C++) method calls | No – per thread | Used with JNI |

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

JVM needs to call `main()` without creating any object. `static` means the method belongs to the class itself, so JVM can invoke `ClassName.main(args)` directly.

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

**Widening (implicit):** `byte → short → int → long → float → double`. Safe, no data loss.

```java
int i = 100;
long l = i;     // widening, implicit
```

**Narrowing (explicit):** requires cast, may lose data.

```java
double d = 9.9;
int i = (int) d;  // i = 9, decimal lost
```

**Project example** — in a payment module, `totalAmount` is stored as `double`. When converting to `int` paise/cents for DB storage, explicit narrowing `(int)(amount * 100)` is needed and must be handled carefully to avoid truncation errors.

---

## 1.3 OOP Pillars

### 1. Encapsulation

Wrapping data (fields) and behavior (methods) into a class, restricting direct access using access modifiers. Achieved via **private fields + public getters/setters**.

```java
class BankAccount {
    private double balance;          // hidden state

    public void deposit(double amount) {
        if (amount > 0) balance += amount;    // validation before change
    }

    public double getBalance() { return balance; }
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
| Memory | Method Area (one copy) | Heap (one copy per object) |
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
| Use case | Fixed text, keys, passwords | Single-threaded string building | Multi-threaded string building |
| Storage | String Pool (literal) / Heap | Heap | Heap |

```java
// BAD: creates 3 intermediate String objects
String result = "Hello" + " " + "World";

// GOOD: single mutable buffer
StringBuilder sb = new StringBuilder();
sb.append("Hello").append(" ").append("World");
String result = sb.toString();
```

**Project example** — building a dynamic SQL `WHERE` clause from filter params:
```java
StringBuilder query = new StringBuilder("SELECT * FROM orders WHERE 1=1");
if (status != null)   query.append(" AND status = '").append(status).append("'");
if (userId != null)   query.append(" AND user_id = ").append(userId);
```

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
| How it detects | `modCount` counter check | Iterates over a copy of collection |
| Memory | No extra memory | Extra memory for copy |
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
    throw new DataAccessException("Failed to connect", e);  // wrap and rethrow
}
```

### Custom Exception

```java
// Custom checked exception
public class InsufficientFundsException extends Exception {
    private double amount;
    public InsufficientFundsException(double amount) {
        super("Insufficient funds. Short by: " + amount);
        this.amount = amount;
    }
    public double getAmount() { return amount; }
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

# Section 3: Concurrency & Multithreading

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

**Project example** — `InventoryService.reserveStock()` must be synchronized to prevent overselling. Two concurrent checkout requests for the last item both passed the `stock > 0` check before synchronization was added, resulting in -1 stock.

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
fixed.shutdown();              // waits for tasks to complete
fixed.shutdownNow();           // attempts to cancel running tasks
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

**Project example** — `ExternalApiClient` uses a `Semaphore(10)` to cap concurrent calls to a third-party API that rate-limits at 10 req/s.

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

# Section 4: Java 8–21 Features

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
List<List<Integer>> lists = Stream.of(1, 2, 3)
    .map(ArrayList::new)             // new ArrayList(element)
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
| Order | Maintains encounter order | May not maintain order |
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
sealed class Shape permits Circle, Rectangle, Triangle {}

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

# Section 5: Design Patterns

Design patterns are reusable solutions to commonly occurring problems in software design. They represent best practices evolved over time by experienced object-oriented software developers.

---

## 5.1 Singleton Pattern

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

### Enum Singleton (Best Practice — thread-safe, handles serialization automatically)

```java
public enum DatabaseConnection {
    INSTANCE;

    private Connection connection;

    DatabaseConnection() {
        // Initialize connection here
        this.connection = DriverManager.getConnection("jdbc:postgresql://...");
    }

    public Connection getConnection() { return connection; }
}

// Usage
Connection conn = DatabaseConnection.INSTANCE.getConnection();
```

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

## 5.2 Factory Pattern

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

## 5.3 Builder Pattern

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

## 5.4 Strategy Pattern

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
- Spring Security `AuthenticationStrategy` — switch between auth mechanisms
- `javax.servlet.http.HttpServlet` — `doGet`/`doPost` strategies

---

## 5.5 Observer Pattern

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

## 5.6 Template Method Pattern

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

## 5.7 Decorator Pattern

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
- Spring Security filter chain — each filter decorates the next

---

## 5.8 Proxy Pattern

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

## 5.9 Adapter Pattern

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

# Section 6: Spring Boot & Microservices

## 6.1 IoC & Dependency Injection

**Inversion of Control (IoC):** The control of object creation and lifecycle is inverted — instead of your code creating dependencies, the IoC Container creates and injects them.

### Constructor Injection (Preferred — enables immutability and easier testing)

```java
@Service
public class OrderService {
    private final PaymentService paymentService;
    private final InventoryService inventoryService;

    // @Autowired is optional in Spring 4.3+ for single constructor
    public OrderService(PaymentService paymentService, InventoryService inventoryService) {
        this.paymentService   = paymentService;
        this.inventoryService = inventoryService;
    }
}
```

### Field Injection (Avoid in production — makes testing harder)

```java
@Service
public class UserService {
    @Autowired  // directly injected into field
    private UserRepository userRepository;  // cannot be final, harder to test
}
```

### Bean Scopes

| Scope | Instances Created | Lifetime | Use Case |
|---|---|---|---|
| `singleton` (default) | One per ApplicationContext | App lifetime | Stateless services |
| `prototype` | New instance per injection | Until GC | Stateful objects |
| `request` | One per HTTP request | HTTP request | Web: request-scoped beans |
| `session` | One per HTTP session | HTTP session | Web: shopping cart |

### Stereotype Annotations

- `@Component` — generic Spring-managed component
- `@Service` — marks business logic layer (functionally same as `@Component`)
- `@Repository` — marks data access layer; enables exception translation (`DataAccessException`)
- `@Controller` — marks web layer; used with `@RequestMapping`
- `@RestController` — `@Controller + @ResponseBody` combined

### `@Configuration` + `@Bean` for manual bean registration

```java
@Configuration
public class AppConfig {

    @Bean
    @Primary  // used when multiple beans of same type exist
    public DataSource primaryDataSource() {
        HikariConfig config = new HikariConfig();
        config.setJdbcUrl("jdbc:postgresql://localhost:5432/mydb");
        config.setMaximumPoolSize(10);
        return new HikariDataSource(config);
    }
}
```

---

## 6.2 Spring Boot Auto-configuration

`@SpringBootApplication` is a composite annotation equivalent to:

```java
@Configuration          // marks as config class
@EnableAutoConfiguration // triggers auto-config
@ComponentScan          // scans current package and sub-packages
public class MyApplication {
    public static void main(String[] args) {
        SpringApplication.run(MyApplication.class, args);
    }
}
```

### application.properties

```properties
# Server
server.port=8080
server.servlet.context-path=/api

# Database
spring.datasource.url=jdbc:postgresql://localhost:5432/mydb
spring.datasource.username=postgres
spring.datasource.password=secret
spring.jpa.hibernate.ddl-auto=update
spring.jpa.show-sql=true
```

### application.yml (equivalent, more readable)

```yaml
server:
  port: 8080
  servlet:
    context-path: /api
spring:
  datasource:
    url: jdbc:postgresql://localhost:5432/mydb
    username: postgres
    password: secret
  jpa:
    hibernate:
      ddl-auto: update
    show-sql: true
```

### Property Injection

```java
// Single property injection
@Value("${app.name}")
private String appName;

@Value("${app.max-retries:5}")  // with default value
private int maxRetries;

// Grouped config with @ConfigurationProperties
@ConfigurationProperties(prefix = "app.payment")
@Component
public class PaymentConfig {
    private String apiKey;
    private String baseUrl;
    private int timeoutSeconds;
    // getters + setters
}
```

---

## 6.3 Spring MVC REST API

`DispatcherServlet` is the Front Controller — all HTTP requests go through it. It delegates to `HandlerMapping` to find the right controller, then processes the response.

**Request lifecycle:** `Client → DispatcherServlet → HandlerMapping → Interceptors → Controller → ResponseBody → Client`

### Full CRUD REST Controller

```java
@RestController
@RequestMapping("/api/products")
public class ProductController {

    private final ProductService productService;

    public ProductController(ProductService productService) {
        this.productService = productService;
    }

    @GetMapping
    public ResponseEntity<List<Product>> getAll() {
        return ResponseEntity.ok(productService.findAll());
    }

    @GetMapping("/{id}")
    public ResponseEntity<Product> getById(@PathVariable Long id) {
        return productService.findById(id)
            .map(ResponseEntity::ok)
            .orElseThrow(() -> new ResourceNotFoundException("Product not found: " + id));
    }

    @PostMapping
    public ResponseEntity<Product> create(@RequestBody @Valid ProductRequest request) {
        Product created = productService.create(request);
        URI location = URI.create("/api/products/" + created.getId());
        return ResponseEntity.created(location).body(created);
    }

    @PutMapping("/{id}")
    public ResponseEntity<Product> update(@PathVariable Long id, @RequestBody @Valid ProductRequest req) {
        return ResponseEntity.ok(productService.update(id, req));
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> delete(@PathVariable Long id) {
        productService.delete(id);
        return ResponseEntity.noContent().build();
    }
}
```

### Global Exception Handler with `@ControllerAdvice`

```java
@ControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(ResourceNotFoundException.class)
    public ResponseEntity<ErrorResponse> handleNotFound(ResourceNotFoundException ex) {
        return ResponseEntity.status(HttpStatus.NOT_FOUND)
            .body(new ErrorResponse(ex.getMessage(), 404));
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ErrorResponse> handleValidation(MethodArgumentNotValidException ex) {
        String msg = ex.getBindingResult().getFieldErrors().stream()
            .map(e -> e.getField() + ": " + e.getDefaultMessage())
            .collect(Collectors.joining(", "));
        return ResponseEntity.badRequest().body(new ErrorResponse(msg, 400));
    }
}
```

---

## 6.4 Spring Data JPA

JPA (Java Persistence API) is a specification for ORM. Spring Data JPA builds on top of JPA (using Hibernate as provider) to reduce boilerplate.

```java
@Entity
@Table(name = "employees")
public class Employee {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "full_name", nullable = false, length = 100)
    private String name;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "dept_id")
    private Department department;

    @OneToMany(mappedBy = "employee", cascade = CascadeType.ALL, fetch = FetchType.LAZY)
    private List<Address> addresses;
}

// Repository
public interface EmployeeRepository extends JpaRepository<Employee, Long> {
    List<Employee> findByDepartmentName(String dept);
    Optional<Employee> findByEmail(String email);

    @Query("SELECT e FROM Employee e WHERE e.salary > :minSalary")
    List<Employee> findHighEarners(@Param("minSalary") double minSalary);
}
```

### FetchType Comparison

| FetchType | When Loaded | Performance Impact | Risk |
|---|---|---|---|
| `LAZY` (recommended) | Only when accessed | Better - avoids unnecessary queries | `LazyInitializationException` outside session |
| `EAGER` | Always with parent | Worse - always joins/extra queries | N+1 problem, loading unwanted data |

### N+1 Problem and Fix

```java
// N+1 PROBLEM: Loading 100 orders + each order.getItems() fires query = 101 queries
List<Order> orders = orderRepository.findAll();  // 1 query
for (Order order : orders) {
    order.getItems().size();  // each fires separate SELECT — 100 extra queries!
}

// FIX 1: @EntityGraph
@EntityGraph(attributePaths = {"items"})
List<Order> findAll();  // 1 JOIN query fetching orders + items together

// FIX 2: JPQL JOIN FETCH
@Query("SELECT o FROM Order o JOIN FETCH o.items")
List<Order> findAllWithItems();
```

---

## 6.5 `@Transactional`

Wraps a method in a database transaction. If the method completes normally, transaction is committed. If a `RuntimeException` is thrown, it rolls back.

```java
@Service
public class BankingService {

    // PROPAGATION.REQUIRED (default): joins existing transaction or creates new
    @Transactional
    public void transfer(Long fromId, Long toId, double amount) {
        Account from = accountRepo.findById(fromId).orElseThrow();
        Account to   = accountRepo.findById(toId).orElseThrow();

        from.debit(amount);
        to.credit(amount);

        accountRepo.save(from);
        accountRepo.save(to);
        txRepo.save(new Transaction(fromId, toId, amount));
    }

    // PROPAGATION.REQUIRES_NEW: always starts a new transaction
    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void logAudit(String action) { ... }

    // Read-only: optimization hint to DB; prevents accidental writes
    @Transactional(readOnly = true)
    public List<Account> findAll() { return accountRepo.findAll(); }

    // Rollback for checked exceptions too
    @Transactional(rollbackFor = Exception.class)
    public void processOrder() throws IOException { ... }
}
```

**Common Pitfalls:**
- **Private methods:** `@Transactional` on private methods is IGNORED. AOP proxy can only intercept public methods called from outside the class.
- **Self-invocation:** If `methodA()` calls `this.methodB()` (both `@Transactional`), the `@Transactional` on `methodB()` is bypassed because the call doesn't go through the proxy.
- **Default rollback:** Only rolls back on `RuntimeException` and `Error`. Checked exceptions do NOT trigger rollback by default.
- **Transaction timeout:** Use `@Transactional(timeout=30)` to auto-rollback long transactions.

---

## 6.6 Spring Security — JWT Authentication Flow

```java
@Component
public class JwtAuthFilter extends OncePerRequestFilter {

    @Autowired private JwtService jwtService;
    @Autowired private UserDetailsService userDetailsService;

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain filterChain) throws ServletException, IOException {
        String authHeader = request.getHeader("Authorization");
        if (authHeader == null || !authHeader.startsWith("Bearer ")) {
            filterChain.doFilter(request, response);
            return;
        }

        String jwt = authHeader.substring(7);
        String username = jwtService.extractUsername(jwt);

        if (username != null && SecurityContextHolder.getContext().getAuthentication() == null) {
            UserDetails userDetails = userDetailsService.loadUserByUsername(username);
            if (jwtService.isTokenValid(jwt, userDetails)) {
                UsernamePasswordAuthenticationToken authToken =
                    new UsernamePasswordAuthenticationToken(userDetails, null, userDetails.getAuthorities());
                authToken.setDetails(new WebAuthenticationDetailsSource().buildDetails(request));
                SecurityContextHolder.getContext().setAuthentication(authToken);
            }
        }
        filterChain.doFilter(request, response);
    }
}
```

---

## 6.7 Microservices Architecture

### Monolith vs Microservices

| Aspect | Monolith | Microservices |
|---|---|---|
| Deployment | Single deployable unit | Each service deployed independently |
| Scaling | Scale entire application | Scale only the bottleneck service |
| Teams | One large team | Small autonomous teams per service |
| Database | Shared database | Each service owns its database |
| Failure | One failure can crash all | Failures isolated to one service |
| Technology | Single stack | Each service can use different tech |
| Testing | Simpler to test end-to-end | Complex integration testing |
| Latency | In-process calls | Network calls between services |
| Data consistency | ACID transactions | Eventual consistency (Saga pattern) |

### Communication Patterns

- **Synchronous REST:** Service A calls Service B's REST API directly. Simple but creates coupling. If B is down, A's request fails.
- **Asynchronous Messaging (Kafka/RabbitMQ):** Service A publishes event to queue. Service B consumes when ready. Decoupled, resilient, but eventual consistency.

```java
// Synchronous REST with RestTemplate
@Service
public class OrderService {
    private final RestTemplate restTemplate;
    private final String inventoryServiceUrl = "http://inventory-service/api";

    public boolean checkStock(Long productId, int quantity) {
        String url = inventoryServiceUrl + "/stock/" + productId;
        StockResponse response = restTemplate.getForObject(url, StockResponse.class);
        return response != null && response.getAvailable() >= quantity;
    }
}
```

### Service Discovery with Eureka

```java
// Eureka Server
@SpringBootApplication
@EnableEurekaServer
public class ServiceRegistryApplication {
    public static void main(String[] args) { SpringApplication.run(ServiceRegistryApplication.class, args); }
}

// Eureka Client
@SpringBootApplication
@EnableEurekaClient
public class OrderServiceApplication { ... }
```

### Circuit Breaker with Resilience4j

```java
@Service
public class ProductService {

    // Circuit breaker states:
    // CLOSED: Normal operation, requests pass through
    // OPEN: Failure threshold hit — requests fail fast (no actual calls)
    // HALF_OPEN: Test if service recovered — allow limited requests through

    @CircuitBreaker(name = "productService", fallbackMethod = "getDefaultProduct")
    @Retry(name = "productService")
    @TimeLimiter(name = "productService")
    public CompletableFuture<Product> getProduct(Long id) {
        return CompletableFuture.supplyAsync(() -> externalProductApi.fetch(id));
    }

    public CompletableFuture<Product> getDefaultProduct(Long id, Exception ex) {
        return CompletableFuture.completedFuture(new Product(id, "Default Product", 0.0));
    }
}
```

---

# Section 7: Quick Reference Cheat Sheets

## 7.1 Primitive Data Types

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

## 7.2 Collections Time Complexity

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

## 7.3 Stream Operations Reference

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

## 7.4 Functional Interfaces Reference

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

## 7.5 Spring Annotations Quick Reference

### Core Stereotype (register as beans)

| Annotation | Purpose |
|---|---|
| `@Component` | Generic Spring-managed bean |
| `@Service` | Business logic layer bean |
| `@Repository` | Data access layer; enables JPA exception translation |
| `@Controller` | Web layer bean; used with `@RequestMapping` |
| `@RestController` | `@Controller + @ResponseBody`; returns data directly |

### Dependency Injection

| Annotation | Purpose |
|---|---|
| `@Autowired` | Inject bean by type |
| `@Qualifier("name")` | Disambiguate when multiple beans of same type exist |
| `@Primary` | Prefer this bean when multiple match |
| `@Value("${prop}")` | Inject single property value |
| `@ConfigurationProperties(prefix)` | Bind group of properties to a POJO |

### Configuration

| Annotation | Purpose |
|---|---|
| `@Configuration` | Marks class as source of bean definitions |
| `@Bean` | Method-level; declares a Spring-managed bean |
| `@Profile("env")` | Bean only active for specified profile |
| `@Lazy` | Bean created only when first requested |
| `@Scope("prototype")` | Override default singleton scope |

### Spring MVC

| Annotation | Purpose |
|---|---|
| `@RequestMapping` | Map request to handler |
| `@GetMapping` / `@PostMapping` / `@PutMapping` / `@DeleteMapping` | HTTP method-specific mappings |
| `@PathVariable` | Extract value from URI template `/{id}` |
| `@RequestParam` | Extract query string parameter `?name=value` |
| `@RequestBody` | Deserialize HTTP body to Java object |
| `@ResponseBody` | Serialize Java object to HTTP response |
| `@ResponseStatus(HttpStatus.CREATED)` | Set HTTP status code |
| `@ControllerAdvice` | Global exception handling across controllers |
| `@ExceptionHandler(Exception.class)` | Handle specific exception type |
| `@CrossOrigin` | Enable CORS |

### Spring Data JPA

| Annotation | Purpose |
|---|---|
| `@Entity` | Marks class as JPA entity |
| `@Table(name="...")` | Specify table name |
| `@Id` | Marks primary key field |
| `@GeneratedValue(strategy=...)` | Auto-generate primary key |
| `@Column(name, nullable, length)` | Customize column mapping |
| `@OneToMany` / `@ManyToOne` / `@OneToOne` / `@ManyToMany` | JPA relationships |
| `@JoinColumn(name="fk_id")` | Specify foreign key column |
| `@Query("JPQL or SQL")` | Custom query on repository method |
| `@Transactional` | Wrap method in database transaction |
| `@Modifying` | Required with `@Query` for UPDATE/DELETE |

### Spring Security

| Annotation | Purpose |
|---|---|
| `@EnableWebSecurity` | Enable Spring Security's web security support |
| `@EnableMethodSecurity` | Enable `@PreAuthorize`, `@PostAuthorize` on methods |
| `@PreAuthorize("hasRole('ADMIN')")` | Check authorization before method executes |
| `@PostAuthorize` | Check authorization after method returns |
| `@Secured("ROLE_ADMIN")` | Older annotation; specify required roles |

### Testing

| Annotation | Purpose |
|---|---|
| `@SpringBootTest` | Full integration test; loads complete `ApplicationContext` |
| `@WebMvcTest(Controller.class)` | Web layer slice test only |
| `@DataJpaTest` | JPA layer slice test; uses in-memory DB |
| `@MockBean` | Replace bean with Mockito mock |
| `@SpyBean` | Replace bean with Mockito spy (partial mock) |
| `@AutoConfigureMockMvc` | Configure MockMvc for controller testing |
| `@TestConfiguration` | Additional beans for test context only |

---

## 7.6 Design Patterns Summary

| Pattern | Category | Problem Solved | Java / Spring Example |
|---|---|---|---|
| Singleton | Creational | Only one instance per JVM | Spring beans (default), `Runtime.getRuntime()` |
| Factory Method | Creational | Decouple object creation from usage | Spring `BeanFactory`, `WebDriverFactory` |
| Abstract Factory | Creational | Create families of related objects | Spring `ApplicationContext` implementations |
| Builder | Creational | Complex objects with many optional params | Lombok `@Builder`, `StringBuilder`, `HttpRequest.newBuilder()` |
| Prototype | Creational | Clone expensive objects | Spring prototype scope, `Object.clone()` |
| Strategy | Behavioral | Swap algorithms at runtime | `java.util.Comparator`, Spring Security auth strategies |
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

*End of Document — Java Complete Reference Guide*
