# Java Concept Questions

*Last updated: 2026-12-25.*

> **Scope.** Concept-style practice questions on the JVM, exception handling,
> design patterns and Spring Boot, plus classic brain teasers. Split out of
> [Java_DSA_Practice_Questions.md](Java_DSA_Practice_Questions.md) so that file
> stays purely about problem solving.
>
> **Study from:** [Java_Complete_Reference.md](Java_Complete_Reference.md) for the
> concepts behind these questions, plus [Java Design Patterns](Java_Design_Patterns.md)
> and [Spring Boot Reference](Spring_Boot_Reference.md).  Answers here are my own derivations, not an
> official answer key.

## Table of Contents
1. [JVM Architecture & Memory Model](#1-jvm-architecture--memory-model)
2. [Exception Handling](#2-exception-handling)
3. [Design Patterns](#3-design-patterns)
4. [Spring Boot & Microservices](#4-spring-boot--microservices)
5. [Brain Teasers / Classic Puzzles](#5-brain-teasers--classic-puzzles)

---

## 1. JVM Architecture & Memory Model

**Reference:**
- The JVM loads, verifies, and executes bytecode, which is what gives Java its platform independence.
- **Method Area (Metaspace):** stores class metadata and the runtime constant pool; shared by all threads; `OutOfMemoryError` if too many classes are loaded. In HotSpot since Java 8, `static` field values are on the heap with the `Class` object.
- **Heap:** stores all objects and instance variables; shared by all threads; the GC runs here and it is divided into Young and Old Generation.
- **Stack:** per-thread; holds method frames (local variables, operand stack, references); `StackOverflowError` on deep recursion.
- **PC Register:** per-thread; holds the address of the current bytecode instruction; undefined for native methods.
- **Native Method Stack:** per-thread; used for native (C/C++) method calls, i.e. JNI.
- **Young Generation:** holds newly created objects; divided into Eden plus two Survivor spaces (`S0`, `S1`).
- **Old (Tenured) Generation:** holds long-lived objects that survive multiple GC cycles.
- **Minor GC** cleans the Young Generation and is fast; **Major/Full GC** cleans the Old Generation and is slower.
- **Object creation for `Car car = new Car();`:** (1) load `Car.class` into the Method Area if not already present, (2) allocate memory on the Heap (usually Eden), (3) default-initialize fields (`int`→`0`, `boolean`→`false`, object references→`null`), (4) run the constructor, (5) assign the reference so the `car` variable on the Stack points to the Heap object.
- An object is GC-eligible when no live reference points to it.
- G1GC (default since Java 9) divides the heap into regions, handles both Young and Old Generation, and aims for predictable pause times.
- `System.gc()` is only a hint; the JVM decides when GC actually runs.
- `main()` is `static` so the JVM can call `ClassName.main(args)` without creating an object first. Java 25 also allows an instance `main` method.
- In `public static void main(String[] args)`: `public` makes it accessible to the JVM outside the package, `static` means no object is needed, `void` means nothing is returned to the JVM, and `String[] args` carries command-line arguments.
- Naming conventions: keywords are lowercase (`class`, `if`, `return`); class and interface names are PascalCase (`OrderService`, `Runnable`); method and variable names are camelCase (`calculateTotal()`, `userName`); constants are UPPER_SNAKE_CASE (`MAX_VALUE`); package names are all lowercase with dots (`com.company.project`).

- **Q:** Which JVM memory areas are shared among all threads, and which are per-thread?
  - **Example:** Input: `Method Area, Heap, Stack, PC Register, Native Method Stack` → Output: shared: `Method Area`, `Heap`; per-thread: `Stack`, `PC Register`, `Native Method Stack`.
- **Q:** Where do static variables and class metadata live, and what error appears when too many classes are loaded?
  - Key pointer: the textbook answer is "the Method Area". In HotSpot since Java 8, class metadata is in Metaspace and `static` field values are on the heap with the `Class` object.
  - **Example:** Input: `class A { static int count = 0; }` → Output: `A`'s metadata is in Metaspace and `count` is stored with `A.class` on the heap; loading too many classes → `java.lang.OutOfMemoryError: Metaspace`.
- **Q:** Where does an object live, and where does a reference to that object live?
  - **Example:** Input: `void f() { Car c = new Car(); }` → Output: the `Car` object lives on the Heap; the reference `c` lives in the Stack frame of `f()`.
- **Q:** What does the Stack store, and what error results from unbounded recursion?
  - **Example:** Input: `static void f() { f(); }` called as `f();` from `main` → Output: `java.lang.StackOverflowError`.
- **Q:** What does the PC Register hold, and what is its value while a native method runs?
  - **Example:** Input: a thread executing `int x = a + b;` → Output: the PC Register holds the address of the current bytecode instruction; during a native method it is undefined.
- **Q:** What is the Native Method Stack used for, and which technology relies on it?
  - **Example:** Input: `native void log();` declared in a Java class and invoked → Output: the call runs through the Native Method Stack via JNI into C/C++ code.
- **Q:** What are the parts of the Young Generation, and where is a newly created object usually allocated?
  - **Example:** Input: `Car c = new Car();` executed in a fresh program → Output: the Young Generation is Eden plus `S0` and `S1`; the new `Car` object is usually allocated in Eden.
- **Q:** What does the Young Generation hold versus the Old Generation, and which GC cleans each?
  - **Example:** Input: a temporary `Car` created in a loop and dropped at once, versus a `Car` held by a long-lived object across many GC cycles → Output: the temporary one is in the Young Generation (Minor GC); the long-lived one ends up in the Old Generation (Major/Full GC).
- **Q:** What are the five steps of `Car car = new Car();`, in order?
  - **Example:** Input: `Car car = new Car();` → Output: (1) load `Car.class` into the Method Area if absent, (2) allocate memory on the Heap, (3) default-initialize fields, (4) run the constructor, (5) assign the reference `car` on the Stack.
- **Q:** What values do fields hold before the constructor body runs?
  - Key pointer: default initialization (step 3) happens before the constructor (step 4), so fields already hold their defaults when the constructor body starts.
  - **Example:** Input: `class Car { int year; boolean sold; String model; Car() { System.out.println(year + " " + sold + " " + model); } }` followed by `new Car();` → Output: `0 false null`.
- **Q:** When does an object become eligible for garbage collection?
  - **Example:** Input: `Car c = new Car(); c = null;` → Output: the `Car` object is GC-eligible after `c = null`, because no live reference points to it.
- **Q:** What does G1GC do, and since which Java version is it the default collector?
  - **Example:** Input: running a Java 11 program with no GC flag set → Output: G1GC is used; it splits the heap into regions covering both Young and Old Generation and aims for predictable pause times.
- **Q:** Is a call to `System.gc()` a guarantee that garbage collection runs?
  - **Example:** Input: `System.gc();` → Output: no guarantee; it is only a hint, and the JVM decides whether and when GC actually runs.
- **Q:** Why is `main()` traditionally `static`, and is that still required?
  - Key pointer: a `static` method needs no object. A non-static `main` compiles; up to Java 24 the launcher rejects it, and from Java 25 ([JEP 512](https://openjdk.org/jeps/512)) it is allowed.
  - **Example:** Input: `class App { void main(String[] args) {} }` run with `java App` → Output: on Java 21, a launcher error that no valid `main` method was found; on Java 25, it runs.
- **Q:** What does each keyword in `public static void main(String[] args)` mean, and what is the value of `args` for a given run?
  - **Example:** Input: `java App x y` → Output: `args.length` is `2` and `args[0]` is `"x"`; `public` = accessible to the JVM outside the package, `static` = no object needed, `void` = nothing returned.
- **Q:** What naming convention applies to class and interface names?
  - **Example:** Input: `class order_service {}` → Output: compiles, but violates the convention; the expected PascalCase name is `OrderService`.
- **Q:** What naming conventions apply to method names, variable names, and constants?
  - **Example:** Input: `static final int max_retries = 3;` → Output: compiles, but the constant should follow UPPER_SNAKE_CASE, i.e. `MAX_RETRIES`; method and variable names should be camelCase, e.g. `calculateTotal()`.
- **Q:** What naming convention applies to package names, and how are keywords written?
  - **Example:** Input: `package MyCompany.Utils;` → Output: compiles, but violates the convention; the expected form is all lowercase with dots, e.g. `com.mycompany.utils`.

---

## 2. Exception Handling

**Reference:**
- The throwable hierarchy starts at `Throwable`, whose two direct subclasses are `Error` and `Exception`.
- `Error` covers JVM-level failures such as `OutOfMemoryError` and `StackOverflowError`; application code should not catch it.
- `Exception` is the branch for conditions a program can reasonably handle; `RuntimeException` is a subclass of `Exception` and is the root of all unchecked exceptions.
- Unchecked exceptions (subclasses of `RuntimeException`) include `NullPointerException`, `ArrayIndexOutOfBoundsException`, `ClassCastException`, `IllegalArgumentException`, and `ArithmeticException`; the compiler does not require handling them.
- Checked exceptions are subclasses of `Exception` that are not `RuntimeException`, such as `IOException`, `SQLException`, and `ParseException`; the compiler requires a `try`/`catch` or a `throws` declaration.
- `throw` is a statement inside a method body that throws one exception instance, e.g. `throw new IllegalArgumentException("Age cannot be negative")`.
- `throws` sits in the method signature and declares which checked or unchecked exceptions the method may throw; it throws nothing by itself.
- try-with-resources (Java 7+) requires each resource to implement `AutoCloseable`; `close()` is called automatically, replacing the manual `finally { if (br != null) br.close(); }` pattern.
- Multi-catch (Java 7+) uses `catch (IOException | SQLException e)` to handle several types in one block.
- Exception chaining wraps a lower-level exception with `new ServiceException("DB operation failed", e)`, and `getCause()` returns the original `SQLException` later.
- A custom checked exception extends `Exception` (e.g. `InsufficientFundsException` storing an `amount` field with a `getAmount()` getter).
- A custom unchecked exception extends `RuntimeException` and should offer a `(String message, Throwable cause)` constructor that calls `super(message, cause)` so the original cause is kept.
- `finally` always executes, whether an exception was thrown or caught, and runs before the method returns from the `try`.
- `finally` is skipped only if the JVM exits via `System.exit()`, the thread is killed, or the JVM crashes.
- A `return` inside `finally` overrides the `try` block's return value, so `try { return 1; } finally { return 2; }` returns `2`; this is dangerous.

- **Q:** Name the root class of the throwable hierarchy and its two direct subclasses. Which one should application code never catch, and why?
  - Key pointer: `Error` (e.g. `OutOfMemoryError`, `StackOverflowError`) signals JVM-level problems, not recoverable application conditions.
  - **Example:** Input: `System.out.println(Error.class.getSuperclass().getName() + " " + Exception.class.getSuperclass().getName());` → Output: `java.lang.Throwable java.lang.Throwable`
- **Q:** What is the direct superclass of `RuntimeException`, and what does that imply for whether it is checked?
  - Key pointer: `RuntimeException` extends `Exception`, not `Error`, but its subclasses are exempt from the compiler's handle-or-declare rule.
  - **Example:** Input: `System.out.println(RuntimeException.class.getSuperclass().getName());` → Output: `java.lang.Exception`
- **Q:** Classify `NullPointerException`, `IOException`, and `ArithmeticException` as checked or unchecked.
  - **Example:** Input: `NullPointerException, IOException, ArithmeticException` → Output: `unchecked, checked, unchecked`
- **Q:** What exception is thrown by this code, and is it checked? Input: `int[] a = new int[2]; a[5] = 1;`
  - Key pointer: this is an unchecked exception, so the code compiles without a `try` or `throws`.
  - **Example:** Input: `int[] a = new int[2]; a[5] = 1;` → Output: `ArrayIndexOutOfBoundsException` (unchecked, compiles without handling)
- **Q:** Does this method compile? `void read() { new FileReader("a.txt"); }`
  - Key pointer: `FileReader` throws the checked `FileNotFoundException` (a subclass of `IOException`), so the method must catch it or declare it with `throws`.
  - **Example:** Input: `void read() { new FileReader("a.txt"); }` → Output: compile error: unreported exception `FileNotFoundException`; must be caught or declared to be thrown
- **Q:** Given `void checkAge(int age) throws IllegalArgumentException { if (age < 0) throw new IllegalArgumentException("Age cannot be negative"); }`, what happens when `checkAge(-5)` is called with no handler?
  - Key pointer: `throws` in the signature does not throw anything; the exception is only raised by the `throw` statement in the body.
  - **Example:** Input: `checkAge(-5);` → Output: uncaught `java.lang.IllegalArgumentException: Age cannot be negative`
- **Q:** What interface must a resource implement to be used in a try-with-resources statement, and which manual code does it replace?
  - **Example:** Input: `class R {} try (R r = new R()) { }` → Output: compile error (`R` does not implement `AutoCloseable`)
- **Q:** In a try-with-resources statement with a catch clause, when is the resource closed relative to the catch block?
  - Key pointer: the resource's `close()` runs automatically before the `catch` block executes, so no `finally` is needed for it.
  - **Example:** Input: `try (R r = new R()) { System.out.print("body "); throw new IOException(); } catch (IOException e) { System.out.print("catch"); }` (where `R.close()` prints `close `) → Output: `body close catch`
- **Q:** Why is `catch (IOException | Exception e)` rejected by the compiler, and what does the multi-catch syntax require of its alternatives?
  - Key pointer: alternatives in a multi-catch cannot be subclasses of one another, because `IOException` is already a subtype of `Exception`.
  - **Example:** Input: `try { } catch (IOException | Exception e) { }` → Output: compile error (alternative `IOException` is a subclass of `Exception`)
- **Q:** Given a custom `ServiceException(String, Throwable)` constructor, what does the following print? Input: `try { throw new SQLException("conn lost"); } catch (SQLException e) { throw new ServiceException("DB operation failed", e); }` followed by a caller that catches `ServiceException` as `s` and prints `s.getCause().getMessage()`.
  - Key pointer: the original exception is preserved as the cause and retrieved with `getCause()`; the wrapper's own message is `DB operation failed`.
  - **Example:** Input: `s.getCause().getMessage()` (where `s` wraps `new SQLException("conn lost")`) → Output: `conn lost`
- **Q:** Which superclass makes `InsufficientFundsException` a checked exception, and what does `getAmount()` return for `new InsufficientFundsException(25.5)`?
  - **Example:** Input: `new InsufficientFundsException(25.5).getAmount()` → Output: `25.5` (the class extends `Exception`, so it is checked)
- **Q:** Why should a custom unchecked exception such as `InvalidOrderException extends RuntimeException` include a `(String message, Throwable cause)` constructor?
  - Key pointer: without it, there is no way to pass the original cause up to `RuntimeException`'s `super(message, cause)` constructor, so the chain is lost when wrapping.
  - **Example:** Input: `try { throw new InvalidOrderException("bad", new SQLException("x")); } catch (InvalidOrderException e) { System.out.println(e.getCause().getMessage()); }` → Output: `x`
- **Q:** Does `finally` run when an exception propagates out of the `try` block with no catch clause? What is printed by the following code?
  - **Example:** Input: `try { throw new RuntimeException("boom"); } finally { System.out.println("cleanup"); }` → Output: `cleanup`, then the `RuntimeException` propagates uncaught
- **Q:** What does this method print, and what does it return?
  - Key pointer: `finally` runs after the `return` expression is evaluated but before control leaves the method, so its output appears before the call completes.
  - **Example:** Input: `static int f() { try { return 1; } finally { System.out.println("finally"); } }` then `f()` → Output: prints `finally`, returns `1`
- **Q:** What value does this method return, and what happens to the `try` block's return value?
  - Key pointer: a `return` in `finally` overrides the value from the `try` block, and it also discards any exception that was propagating.
  - **Example:** Input: `static int f() { try { return 1; } finally { return 2; } }` then `f()` → Output: `2`
- **Q:** Does the `finally` block run in this code? Input: `try { System.exit(0); } finally { System.out.println("x"); }`
  - Key pointer: `finally` is skipped when the JVM exits through `System.exit()`, a killed thread, or a JVM crash, so nothing is printed here.
  - **Example:** Input: `try { System.exit(0); } finally { System.out.println("x"); }` → Output: (nothing printed)
- **Q:** What does this code print when the checked exception is caught by a matching catch clause? Input: `try { throw new IOException(); } catch (IOException e) { System.out.print("A"); } finally { System.out.print("B"); }`
  - Key pointer: `finally` runs whether the exception was caught or not, so the catch output comes before the finally output.
  - **Example:** Input: `try { throw new IOException(); } catch (IOException e) { System.out.print("A"); } finally { System.out.print("B"); }` → Output: `AB`

---
- **Q:** Which exception is thrown when the Java Virtual Machine runs out of memory? Options: MemoryFullException; MemoryOutOfBoundsException; OutOfMemoryError; MemoryError.
  - Key pointer: `OutOfMemoryError` is a subclass of `Error` (not `Exception`) and is the only one of these names that exists in the standard library.
  - **Example:** Input: a loop that keeps adding new objects to a `List` until the heap is full → Output: `java.lang.OutOfMemoryError: Java heap space`.

## 3. Design Patterns

**Reference:**
- **Creational patterns** (Singleton, Factory, Builder) control how objects are created; **Structural patterns** (Decorator, Proxy, Adapter) control how classes and objects are composed; **Behavioral patterns** (Strategy, Observer, Template Method) control how objects collaborate and distribute behavior.
- **Singleton** (Creational) guarantees one instance per JVM and exposes it through a global access point, typically a `static getInstance()` method backed by a `private` constructor.
- **Eager Singleton** creates the instance at class-loading time with `private static final EagerSingleton INSTANCE = new EagerSingleton();`, which is simple and thread-safe but wastes memory if the instance is never used.
- **Double-Checked Locking** uses a `private static volatile` field, a null check outside `synchronized (LazySingleton.class)`, and a second null check inside the block; `volatile` prevents other threads from seeing a reference to a partially constructed object.
- **Enum Singleton** is declared as `enum DatabaseConnection { INSTANCE; }`; the JVM creates each constant once, it is thread-safe without `synchronized`, serialization returns the existing constant, and reflection cannot create a second enum instance.
- **Factory** (Creational) replaces direct `new ConcreteClass()` calls with a method that returns an interface type, so callers depend only on the abstraction and implementations can change without touching client code.
- **Enum-based Factory** declares one enum constant per product type, overrides an `abstract` factory method in each constant body, and selects the product with `valueOf(name.toUpperCase())`, which throws `IllegalArgumentException` for unknown names.
- **Builder** (Creational) solves telescoping constructors by letting a static nested `Builder` set optional fields through chained methods that `return this`, then call `build()` to construct an immutable object through a `private` constructor.
- **Builder vs Factory**: Factory chooses which concrete type to create and returns it in one call from a few parameters; Builder assembles one complex object step by step, with many optional parts and a final `build()` that can validate the state.
- **Strategy** (Behavioral) encapsulates interchangeable algorithms behind one interface (e.g., `PaymentStrategy`); the context holds a reference and swaps it at runtime through a setter, so the algorithm varies independently of the client.
- **Observer** (Behavioral) defines a one-to-many dependency in which a Subject exposes `registerObserver`, `removeObserver` and `notifyObservers`, and every registered Observer's `update` is called automatically when the subject's state changes.
- **Observer in the JDK**: `java.util.EventListener` subtypes such as `ActionListener` implement it, while `java.util.Observable` is deprecated since Java 9; reactive libraries such as RxJava and Project Reactor are built on the same idea.
- **Template Method** (Behavioral) puts the algorithm skeleton in an abstract class as a `public final` method, so subclasses cannot reorder steps, while `protected abstract` steps must be implemented and `protected` hook methods carry default implementations that may be overridden.
- **Strategy vs Template Method**: Strategy uses composition (a whole algorithm object is injected and swapped at runtime), whereas Template Method uses inheritance (a subclass overrides individual steps and the order is fixed at compile time).
- **Decorator** (Structural) implements the same interface as the component and holds a `wrapped` reference, delegating with `super.send(...)` and adding behavior before or after the call; decorators can be stacked at runtime as an alternative to subclass explosion.
- **Java I/O is the canonical Decorator example**: `new BufferedReader(new InputStreamReader(new FileInputStream("file.txt")))` wraps each stream in another stream that adds buffering or character decoding.
- **Proxy** (Structural) provides a surrogate with the same interface as the real subject to control access to it; its four common forms are Virtual (lazy creation), Protection (role-based access), Remote (RMI, another address space) and Caching (memoized results).
- **Virtual Proxy** in the `ImageProxy` example defers `new RealImage(filename)` (which performs the expensive `loadFromDisk()`) until the first `display()` call, then reuses the cached `realImage` reference.
- **Decorator vs Proxy**: both wrap an object behind the same interface, but a Decorator adds responsibilities supplied by the caller, while a Proxy controls access to a subject it usually creates and manages itself.
- **Spring AOP** implements `@Transactional`, `@Cacheable` and `@Async` by wrapping beans in proxies (JDK dynamic proxies for interfaces, CGLIB subclasses for classes), and Hibernate lazy-loaded entities are proxies until a field is accessed.
- **Adapter** (Structural) converts the interface of an existing class (the Adaptee, e.g., `LegacyLogger.log(int, String)`) into the interface a client expects (e.g., `LoggingService`) by implementing the target interface and translating each call.
- **Adapter vs Decorator**: an Adapter changes the interface a client sees, while a Decorator keeps the same interface and only adds behavior; JDK examples are `Arrays.asList(array)` and `InputStreamReader`, which adapts a byte stream to a character stream.
- **Abstract Factory** (Creational): creates families of related objects that must be used together without the client naming concrete classes. Java/Spring example: `javax.xml.parsers` factories that produce a matched set of parser objects, and Spring `ApplicationContext` implementations that each supply their own family of beans and infrastructure.
- **Prototype** (Creational): creates new objects by copying an existing instance instead of constructing from scratch, useful when construction is expensive or the exact configured state must be duplicated. Java/Spring example: `Object.clone()` (with `Cloneable`) and Spring beans with `prototype` scope, which return a new instance on every lookup.
- **Command** (Behavioral): wraps a request as an object so it can be queued, logged, delayed, or undone, decoupling the invoker from the receiver. Java/Spring example: `java.lang.Runnable` submitted to an `ExecutorService`, and Spring `@Async` methods whose invocation is handed off to a task executor.
- **Chain of Responsibility** (Behavioral): passes a request along a chain of handlers, each of which either processes it or forwards it to the next, so the sender does not need to know which handler responds. Java/Spring example: Servlet filters chained through `FilterChain.doFilter()` and the Spring Security filter chain.
- **Iterator** (Behavioral): provides sequential access to the elements of a collection without exposing its internal representation. Java/Spring example: `java.util.Iterator` and the enhanced for-each loop over any `Iterable`, and JDBC `ResultSet` navigation with `next()`.
- **State** (Behavioral): lets an object change its behavior when its internal state changes by delegating behavior to state objects, replacing large conditional logic on a status field. Java/Spring example: an order lifecycle (pending, paid, shipped) modeled as state classes, and the Spring State Machine library for explicit state transitions.
- **Facade** (Structural): provides a simplified, unified interface to a complex subsystem without preventing direct access to the subsystem. Java/Spring example: SLF4J as a facade over Logback, Log4j, or JUL, and a Spring service class that coordinates several repositories and clients behind one method.
- **Composite** (Structural): composes objects into tree structures so that individual objects and groups of objects are treated uniformly through one interface. Java/Spring example: `java.awt.Container` holding `Component` children in Swing and AWT, `java.io.File` representing both files and directories, and Spring's `CompositePropertySource`.
- **Bridge** (Structural): separates an abstraction from its implementation so that both hierarchies can vary independently, avoiding a class explosion of abstraction-times-implementation subclasses. Java/Spring example: the JDBC API (`java.sql.Connection`, `Statement`) as the abstraction, with vendor drivers such as PostgreSQL or MySQL as interchangeable implementations.

- **Q:** Which of the 9 patterns (Singleton, Factory, Builder, Strategy, Observer, Template Method, Decorator, Proxy, Adapter) is classified as Creational, and what is the one-line intent of Template Method?
  - **Example:** Input: `Classify each pattern and state Template Method's intent in one sentence.` → Output: `Singleton, Factory and Builder are Creational; Template Method defines the skeleton of an algorithm in an abstract class and defers some steps to subclasses.`
- **Q:** [Singleton] In the double-checked locking implementation, what specific problem does the `volatile` modifier on `instance` prevent, and what is the consequence of removing it?
  - Key pointer: The outer null check runs without a lock, so a second thread can observe a non-null reference before the constructor has finished unless the write is ordered and made visible by `volatile`.
  - **Example:** Input: `private static LazySingleton instance;` (no `volatile`) with two threads calling `getInstance()` concurrently → Output: `One thread may return a reference to a partially constructed LazySingleton; declaring the field volatile establishes the happens-before ordering that prevents this.`
- **Q:** [Singleton] Why is `enum DatabaseConnection { INSTANCE; }` recommended over the double-checked locking version, and how does it resist reflection and serialization attacks?
  - Key pointer: The JVM creates enum constants once and refuses reflective construction of enum types, and deserialization returns the existing constant rather than a new object.
  - **Example:** Input: `DatabaseConnection a = DatabaseConnection.INSTANCE; DatabaseConnection b = DatabaseConnection.INSTANCE; System.out.println(a == b);` → Output: `true`
- **Q:** [Singleton] The eager variant creates its instance at class-loading time. What is the trade-off compared with lazy initialization, and what does `getInstance()` return on repeated calls?
  - **Example:** Input: `System.out.println(EagerSingleton.getInstance() == EagerSingleton.getInstance());` → Output: `true`, because the same `INSTANCE` reference is returned every time.
- **Q:** [Factory] `ShapeFactory.create(String type, double... params)` returns a `Shape`. What does the caller gain from this design, and what happens when an unknown type string is passed?
  - **Example:** Input: `Shape s = ShapeFactory.create("circle", 5.0); s.draw(); ShapeFactory.create("triangle", 3.0);` → Output: `Drawing Circle`, then `IllegalArgumentException: Unknown shape: triangle`
- **Q:** [Factory] In the enum-based `BrowserType` factory, why does each constant override `createDriver()` instead of using a single `switch`, and what does `BrowserType.valueOf("safari".toUpperCase())` do?
  - Key pointer: an `abstract` method forces every new constant to supply its own driver, and `valueOf` accepts only the declared constant names.
  - **Example:** Input: `BrowserType.valueOf("chrome".toUpperCase()).createDriver();` → Output: a `ChromeDriver`; with `"safari"` → `IllegalArgumentException` from `valueOf`.
- **Q:** [Builder] The `User` class is constructed through `new User.Builder("Alice", "alice@example.com").phone(...).build()`. What telescoping-constructor problem does this solve, and why does the outer class have a `private` constructor taking a `Builder`?
  - Key pointer: optional fields are set by name in any order, and the private constructor makes the builder the only way to create a `User`.
  - **Example:** Input: `User u = new User.Builder("Alice", "alice@example.com").build();` → Output: `phone` and `address` are `""` and `active` is `true`, the builder's defaults.
- **Q:** [Builder] The `User.Builder` on the patterns page does no validation. Where would you reject an empty name?
  - Key pointer: check in `build()`, before the `User` constructor runs, so an invalid object is never created.
  - **Example:** Input: add `if (name.isBlank()) throw new IllegalStateException("Name is required");` to `build()`, then call `new User.Builder("", "a@b.com").build();` → Output: `IllegalStateException: Name is required`.
- **Q:** [Strategy] In `CheckoutService`, `checkout(amount)` calls `strategy.validate()` and then `strategy.pay(amount)`. How does this differ from an `if/else` on payment type inside `checkout()`, and what happens if no strategy has been set?
  - Key pointer: a new payment method is a new class, with no change to `CheckoutService`; a missing strategy should be checked explicitly in real code.
  - **Example:** Input: `new CheckoutService().checkout(999.0);` → Output: `NullPointerException`, because `strategy` is `null`.
- **Q:** [Strategy] Compare Strategy and Template Method: both vary behavior, so which one is chosen when the variation must be swapped at runtime versus when the algorithm's step order must be fixed and only some steps changed by subclasses?
  - Key pointer: Strategy uses composition (inject an object through a setter), while Template Method uses inheritance (override protected steps); the `final` modifier on `migrate()` is what locks the order in Template Method.
  - **Example:** Input: `checkout.setStrategy(new UPIPayment("alice@upi")); checkout.checkout(299.0);` → Output: `Paid 299.0 via UPI: alice@upi` (strategy swapped on the same object, no subclassing)
- **Q:** [Observer] `StockMarket.updatePrice("RELIANCE", 1750.0)` triggers `notifyObservers()`. With a `MobileApp` registered, what is printed, and why might `notifyObservers()` re-send unchanged symbols?
  - Key pointer: `notifyObservers()` loops over every stored price, so each observer receives all symbols, not only the one that changed; this is a detail of this code, not of the pattern.
  - **Example:** Input: `market.registerObserver(new MobileApp()); market.updatePrice("RELIANCE", 1750.0);` → Output: `[App Alert] RELIANCE = 1750.0`
- **Q:** [Observer] When should a class be an Observer rather than the code calling the subject directly, and what does `removeObserver` need to be called for to avoid memory leaks?
  - **Example:** Input: `market.removeObserver(app); market.updatePrice("RELIANCE", 1800.0);` → Output: `Only observers still in the list are notified; app receives no update after removal.`
- **Q:** [Template Method] In `DataMigration.migrate()`, why is the method declared `public final`, and which of the five steps must a subclass implement?
  - Key pointer: `final` fixes the order. `extractData`, `transformData` and `loadData` are abstract; `connect` and `disconnect` are private to the base class.
  - **Example:** Input: `new CsvToDbMigration().migrate();` → Output: `Connecting to DB...`, `Reading CSV`, `Mapping CSV → entities`, `Inserting into DB`, `Disconnecting...`
- **Q:** [Template Method] What happens if `CsvToDbMigration` declares its own `connect()` method, or its own `migrate()` method?
  - Key pointer: a private method is not overridden, so `migrate()` still calls the base `connect()`; a `final` method cannot be overridden at all.
  - **Example:** Input: add `void connect() {...}` to the subclass → Output: compiles, but `migrate()` never calls it; add `public void migrate() {...}` → Output: compile error.
- **Q:** [Decorator] In `notifier = new SMSDecorator(new SlackDecorator(new EmailNotifier("admin@example.com"), "alerts"), "+91-9876543210");`, what is the order of output when `notifier.send("Server is down!")` is called, and why?
  - Key pointer: Each decorator calls `super.send(message)` first, so the innermost component (email) prints before the outer decorators append their own output.
  - **Example:** Input: `notifier.send("Server is down!");` → Output: `Email to admin@example.com: Server is down!`, `Slack #alerts: Server is down!`, `SMS to +91-9876543210: Server is down!`
- **Q:** [Decorator] How does the Decorator pattern extend a `Notifier` with Slack and SMS delivery without creating a subclass for every combination of channels?
  - **Example:** Input: `new SlackDecorator(new EmailNotifier("a@b.com"), "ops")` vs `new EmailNotifier("a@b.com")` → Output: `Two distinct Notifier objects with the same interface; the decorated one additionally prints the Slack line, and no EmailSlackNotifier class is needed.`
- **Q:** [Proxy] In `ImageProxy`, when is the `RealImage` constructor called, and what is printed by the first and second `display()` calls on the same proxy?
  - **Example:** Input: `Image img = new ImageProxy("photo.jpg"); img.display(); img.display();` → Output: first call prints `Loading photo.jpg from disk...` then `Displaying photo.jpg`; the second call prints only `Displaying photo.jpg`
- **Q:** [Proxy] Name the four Proxy variants (Virtual, Protection, Remote, Caching) and identify which one `ImageProxy` implements, along with the Spring AOP mechanism that uses the same idea.
  - **Example:** Input: `ImageProxy("x.jpg")` → Output: `Virtual Proxy (lazy creation of RealImage); Spring wraps beans with JDK dynamic proxies or CGLIB subclasses so that @Transactional and @Cacheable run around the target method.`
- **Q:** [Decorator vs Proxy] Both `Decorator` and `Proxy` implement the same interface as the object they wrap. What is the key difference in intent, and how would you tell which one a given class is when reading code?
  - Key pointer: A Decorator receives its wrapped object from the caller and adds responsibilities; a Proxy usually creates or manages the real object itself to control access (lazy loading, security, remote calls).
  - **Example:** Input: `Notifier n = new SMSDecorator(emailNotifier, "+91...");` vs `Image img = new ImageProxy("photo.jpg");` → Output: `The Decorator stacks extra behavior on an injected Notifier; the Proxy decides when and whether the RealImage is created.`
- **Q:** [Adapter] `LegacyLoggerAdapter` implements `LoggingService` and holds a `LegacyLogger`. What does the adapter translate, and what does `LegacyLogger.log` receive for `logger.logError("Connection failed", new RuntimeException("timeout"))`?
  - Key pointer: it maps a method per level onto one `log(int level, String msg)` call, and folds the exception into the message.
  - **Example:** Input: `new LegacyLoggerAdapter().logError("Connection failed", new RuntimeException("timeout"));` → Output: `log(2, "Connection failed: java.lang.RuntimeException: timeout")`
- **Q:** [Adapter] `logError` accepts a `Throwable`. What happens if the client passes an `Error` such as `OutOfMemoryError`, and what is lost by the string concatenation?
  - Key pointer: any `Throwable` works because nothing is cast, but only its `toString()` reaches the legacy logger, so the stack trace is lost.
  - **Example:** Input: `logger.logError("Heap full", new OutOfMemoryError());` → Output: `log(2, "Heap full: java.lang.OutOfMemoryError")`
- **Q:** [Abstract Factory] A UI toolkit must create a `Button` and a `Checkbox` that both match either a Windows or a macOS theme. Why is an Abstract Factory a better fit here than a single Factory Method?
  - Key pointer: Factory Method creates one product type through a subclass hook. Abstract Factory exposes several creation methods on one factory interface so that every product it returns belongs to the same family, and the client picks the family once.
  - **Example:** Input: `GuiFactory f = new MacFactory(); f.createButton(); f.createCheckbox();` → Output: both returned widgets are Mac-style, and the client never references `MacButton` or `MacCheckbox` directly. Mixing a Windows button with a Mac checkbox becomes impossible because only one factory instance is used.
- **Q:** [Prototype] A `Order` class implements `Cloneable` and its `clone()` calls only `super.clone()`. `Order` holds a `List<Item> items` field. What goes wrong when a caller clones an order and then adds an item to the copy?
  - Key pointer: `Object.clone()` performs a shallow copy, so both objects reference the same `List`. A deep copy of mutable fields, or a copy constructor, is required when the copy must be independent.
  - **Example:** Input: `Order a = new Order(); Order b = (Order) a.clone(); b.items.add(item1);` → Output: `a.items` also contains `item1`, because both objects share one list instance. Creating `b` with `new ArrayList<>(a.items)` in the clone logic gives `a` its own list and prevents this.
- **Q:** [Prototype] A singleton `@Service` injects a bean annotated `@Scope("prototype")` through a plain constructor parameter. The service calls `worker.run()` on each request. Why does it keep using the same worker instance, and how do you get a fresh one per call?
  - Key pointer: Prototype-scoped beans are created when they are injected or looked up. A singleton that receives one through its constructor keeps that single instance for its whole lifetime. Use `ObjectProvider<Worker>` or a `@Lookup` method to request a new instance on each use.
  - **Example:** Input: `@Service class Svc { @Autowired Worker w; }` called twice → Output: the two `run()` calls operate on the same `Worker` object. With `ObjectProvider<Worker> provider` and `provider.getObject()` per call → Output: each call receives a new `Worker`.
- **Q:** [Chain of Responsibility] A request passes through the chain `AuthHandler → RateLimitHandler → ValidationHandler`, and each handler calls `next.handle(request)` only when it accepts the request. `RateLimitHandler` rejects the request because the quota is exhausted. What happens to `ValidationHandler`?
  - Key pointer: In this chain, a handler that rejects a request stops propagation, so later handlers never see it. The chain is ordered by responsibility, and each handler decides whether to continue.
  - **Example:** Input: request with a valid token, quota exhausted, malformed body → Output: `RateLimitHandler` returns a 429 response and `ValidationHandler.handle()` is never invoked, so the malformed body is not reported.
- **Q:** [Chain of Responsibility] A servlet filter `LoggingFilter.doFilter(req, res, chain)` logs the request and then returns without calling `chain.doFilter(req, res)`. What does the client observe?
  - Key pointer: The `FilterChain` passed into each filter is what moves the request onward. A filter that does not call it terminates the chain, so the downstream servlet and later filters never run.
  - **Example:** Input: `LoggingFilter` placed before `DispatcherServlet`, and it never calls `chain.doFilter` → Output: the request is logged, but the controller is never invoked, and the client receives an empty 200 response unless the filter wrote a response itself.
- **Q:** [Iterator] Code loops over a `List<String>` with an enhanced for-each loop and calls `list.remove(s)` inside the loop body for matching elements. What exception is thrown, and what is the iterator-based fix?
  - Key pointer: The for-each loop uses the collection's `Iterator`, which detects structural modification outside its own methods and throws `ConcurrentModificationException`. Calling `Iterator.remove()` on an explicit iterator removes the element safely.
  - **Example:** Input: `for (String s : list) if (s.isEmpty()) list.remove(s);` → Output: `ConcurrentModificationException` on the next iteration step. Replacing it with `Iterator<String> it = list.iterator(); while (it.hasNext()) if (it.next().isEmpty()) it.remove();` → Output: all empty strings are removed and no exception is thrown.
- **Q:** [State] An `Order` currently has a `String status` field, and `ship()` contains `if (status.equals("PAID")) ... else if (status.equals("SHIPPED")) ...` branches for every operation. How does the State pattern restructure this, and what does `ship()` do when the order is still `PENDING`?
  - Key pointer: Each state becomes its own class that implements the operations valid in that state. The `Order` delegates to its current state object, and a state transition replaces that object. Invalid operations are rejected inside the state class.
  - **Example:** Input: `order.ship()` while the order is in `PendingState` → Output: `PendingState.ship()` throws `IllegalStateException("cannot ship unpaid order")`, and the order's state stays `PendingState`. After `order.pay()` the order holds `PaidState`, and `ship()` then succeeds and sets `ShippedState`.
- **Q:** [Facade] Placing an order requires calls to `InventoryService.reserve()`, `PaymentService.charge()`, `ShippingService.schedule()`, and `NotificationService.send()`, in that order. A `PlaceOrderFacade.placeOrder(cart)` method wraps them. Does the facade prevent controllers from calling the subsystems directly?
  - Key pointer: A facade simplifies the common path and does not hide or lock the subsystem. Clients may still call the subsystem classes directly when they need finer control.
  - **Example:** Input: `controller.checkout(cart)` calls `placeOrder(cart)` → Output: the four subsystem calls run in order from one method call. Input: a batch job calls `ShippingService.schedule()` directly → Output: it still works, because the facade is an optional convenience layer.
- **Q:** [Composite] A file system has a `Node` interface with `long size()`. `File.size()` returns its byte count and `Directory.size()` returns the sum of `size()` across its children. What is the result of `root.size()` for a directory that contains `a.txt` (10 bytes) and a subdirectory `sub` holding `b.txt` (5 bytes) and `c.txt` (7 bytes)?
  - Key pointer: Because leaves and composites share the same interface, a directory's `size()` recurses over its children without the caller checking which kind of node it is.
  - **Example:** Input: `root = Directory[ File(a.txt,10), Directory[ File(b.txt,5), File(c.txt,7) ] ]`, then `root.size()` → Output: `22`. The caller never branches on `instanceof File` or `instanceof Directory`.
- **Q:** [Bridge] A remote control (basic, advanced) must work with both TVs and radios. Using subclasses such as `AdvancedTvRemote`, `BasicRadioRemote`, and so on, how many classes are needed for 2 remote types and 3 devices, and how does Bridge reduce that count?
  - Key pointer: Subclassing across both dimensions multiplies the classes (2 × 3 = 6). Bridge puts the remote hierarchy on one side and a `Device` interface on the other, with the remote holding a reference to a device. The two hierarchies then add up (2 + 3 = 5 classes) and vary independently.
  - **Example:** Input: `Remote r = new AdvancedRemote(new RadioDevice()); r.volumeUp();` → Output: `RadioDevice.setVolume()` is called through the abstraction's reference to the implementation. Adding a fourth device requires one new `Device` class, not one new class per remote type.

---

## 4. Spring Boot & Microservices

**Reference:**
- **IoC (Inversion of Control):** the control of object creation and lifecycle is inverted; the `IoC Container` creates and injects dependencies instead of the class calling `new` itself.
- **Constructor injection** (preferred): dependencies are passed through the constructor and can be `private final`, which enables immutability and easier testing. Since Spring 4.3, `@Autowired` is optional on a single constructor.
- **Field injection:** `@Autowired` is placed directly on a field; the field cannot be `final` and the class is harder to test, so avoid it in production code.
- **Setter injection:** the third DI type, where dependencies are injected through setter methods.
- **Bean scopes:** `singleton` (default) gives one instance per `ApplicationContext` for the app lifetime (for stateless services); `prototype` creates a new instance per injection (for stateful objects).
- **Web-aware scopes:** `request` gives one bean per HTTP request and `session` gives one per HTTP session (e.g. a shopping cart).
- **Stereotype annotations:** `@Component` is the generic bean; `@Service` marks the business layer (functionally same as `@Component`); `@Repository` marks the data access layer and enables exception translation to `DataAccessException`; `@Controller` marks the web layer; `@RestController` is `@Controller` + `@ResponseBody`.
- **`@Configuration` + `@Bean`:** registers beans manually from a method; `@Primary` picks the default when several beans of the same type exist, and `@Profile("test")` registers the bean only when that profile is active.
- **`@SpringBootApplication`:** a composite of `@Configuration`, `@EnableAutoConfiguration` and `@ComponentScan` (scans the current package and its sub-packages).
- **Auto-configuration:** Spring Boot reads `META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports` and each auto-config class is guarded by conditions such as `@ConditionalOnClass` and `@ConditionalOnMissingBean`.
- **Auto-config back-off:** `DataSourceAutoConfiguration` activates only if `DataSource.class` is on the classpath AND no `DataSource` bean is already defined, so a user-defined bean overrides the default.
- **Externalized config:** `application.properties` and the equivalent nested `application.yml` set keys such as `server.port`, `server.servlet.context-path`, `spring.datasource.url` and `spring.jpa.hibernate.ddl-auto`.
- **`@Value("${app.max-retries:5}")`:** injects a single property and falls back to the default after the colon when the key is absent; `@ConfigurationProperties(prefix = "app")` binds a whole group of keys onto a class that needs getters and setters.
- **DispatcherServlet:** the Front Controller through which all HTTP requests pass; it delegates to `HandlerMapping` to find the right controller. Lifecycle: Client -> DispatcherServlet -> HandlerMapping -> Interceptors -> Controller -> ResponseBody -> Client.
- **Mapping annotations:** `@RequestMapping` at class level sets the base path, and method-level shortcuts `@GetMapping`, `@PostMapping`, `@PutMapping`, `@PatchMapping` and `@DeleteMapping` map each HTTP verb to a handler method.
- **Parameter binding:** `@PathVariable` binds a URI template segment such as `{id}`; `@RequestParam` binds a query string value and supports `required = false` and `defaultValue`; `@RequestBody` deserializes the request body into an object.
- **Validation:** `@Valid @RequestBody` triggers bean validation, and a failure raises `MethodArgumentNotValidException`, which a `@ControllerAdvice` class with `@ExceptionHandler` can map to a 400 response.
- **`ResponseEntity`:** builds the full HTTP response with `ResponseEntity.ok(body)`, `ResponseEntity.created(location).body(saved)`, `ResponseEntity.notFound().build()` and `ResponseEntity.status(HttpStatus.X)`.
- **`@ResponseStatus(HttpStatus.NO_CONTENT)`:** sets a fixed status on a handler method, used here on a `void` delete method.
- **JPA vs Spring Data JPA:** JPA is the ORM specification; Spring Data JPA builds on it, with Hibernate as the provider, to reduce boilerplate.
- **Entity mapping:** `@Entity` and `@Table(name = "employees")` declare the entity, `@Id` marks the primary key, and `@GeneratedValue(strategy = GenerationType.IDENTITY)` uses auto-increment; `@Column` sets `name`, `nullable`, `unique`, `length`, `precision` and `scale`.
- **`JpaRepository<Employee, Long>`:** extending this interface gives CRUD methods with no implementation code, and Spring Data generates SQL from derived method names such as `findByDepartmentAndSalaryBetween`.
- **Custom queries:** `@Query` takes JPQL (or `nativeQuery = true` for raw SQL); `@Modifying` plus `@Transactional` is needed for UPDATE queries, which return an `int` row count.
- **Relationships:** `@ManyToOne` with `@JoinColumn(name = "manager_id")` owns the foreign key column, while `@OneToMany(mappedBy = "manager")` is the inverse side and `cascade = CascadeType.ALL` propagates operations to children.
- **FetchType:** `LAZY` (recommended) loads an association only when accessed and can throw `LazyInitializationException` outside a session; `EAGER` always loads with the parent, causing extra queries and the N+1 problem.
- **N+1 fixes:** `JOIN FETCH` in JPQL, `@EntityGraph(attributePaths = {...})`, or `@BatchSize(size = 20)` on a collection to load children in batches instead of one by one.
- **`@Transactional` semantics:** the method commits on normal completion and rolls back when a `RuntimeException` or `Error` escapes it; `rollbackFor = Exception.class` also rolls back on checked exceptions, `readOnly = true` is an optimization hint and `timeout = 30` auto-rolls back long transactions.
- **Propagation:** `REQUIRED` (default) joins an existing transaction or creates one; `REQUIRES_NEW` always starts a new transaction and suspends the current one, which suits audit logging that must persist even if the main transaction rolls back.
- **`@Transactional` pitfalls:** it is ignored on `private` methods (with class-based proxies, `protected` and package-visible methods work since Spring 6.0), and a self-invocation (`this.methodB()`) bypasses the proxy.
- **JWT authentication filter:** a `OncePerRequestFilter` subclass reads the `Authorization` header, strips the `Bearer ` prefix, extracts the username, loads `UserDetails`, validates the token and, if valid, sets an `UsernamePasswordAuthenticationToken` in `SecurityContextHolder` before calling `filterChain.doFilter`.
- **Stateless security config:** `SessionCreationPolicy.STATELESS` creates no session, CSRF is disabled, `/api/auth/**` is `permitAll()`, `/api/admin/**` requires `hasRole("ADMIN")`, and the JWT filter is registered with `addFilterBefore(..., UsernamePasswordAuthenticationFilter.class)`.
- **Method-level security:** `@EnableMethodSecurity` enables `@PreAuthorize`, which can use SpEL expressions such as `hasRole('ADMIN') or #id == authentication.principal.id`.
- **DI disambiguation:** `@Qualifier("name")` selects a bean by name when several beans of the same type exist and takes precedence over `@Primary`, which only sets the default when no qualifier is given.
- **`@Lazy`:** the bean is created on first request instead of at startup; placed on an injection point, Spring injects a lazy proxy that defers creation of the dependency.
- **`@Conditional`:** registers a bean only when a `Condition` implementation (`@Conditional(MyCondition.class)`) returns `true`; the `@ConditionalOnClass`, `@ConditionalOnMissingBean` and `@ConditionalOnProperty` family of auto-configuration annotations are built on it.
- **`@Profile` vs `@Conditional`:** `@Profile` is a special case that matches only the active profile name, while `@Conditional` can test any state (a property, a class on the classpath, an existing bean).
- **`@CrossOrigin`:** enables CORS for the annotated controller or method, with `origins` (and optionally `methods`, `allowedHeaders`); a request from an origin not listed gets no `Access-Control-Allow-Origin` header, so the browser blocks the response.
- **`@Secured` vs `@PreAuthorize`:** `@Secured("ROLE_ADMIN")` is the older role-only check and takes no SpEL, so the `ROLE_` prefix must be written out; it is enforced only when method security enables it (`@EnableMethodSecurity(securedEnabled = true)`).
- **`@PostAuthorize`:** checks the rule after the method returns, so it can inspect the result via `returnObject` (e.g. `returnObject.ownerId == authentication.principal.id`); the method body has already run by the time access is denied, while `@PreAuthorize` blocks before execution.
- **Slice vs full tests:** `@SpringBootTest` loads the complete `ApplicationContext` for integration tests; `@WebMvcTest(Controller.class)` loads only the web layer (controllers, `@ControllerAdvice`, filters), so services and repositories must be supplied as mocks; `@DataJpaTest` loads only JPA repositories and entities on an in-memory database and rolls back each test's transaction.
- **Mock vs spy:** `@MockitoBean` replaces the bean in the context with a Mockito mock whose unstubbed methods return defaults (`null`, `0`, `false`); `@MockitoSpyBean` wraps the real bean in a partial mock so unstubbed methods run real code. These replace `@MockBean` and `@SpyBean`, which were deprecated in Spring Boot 3.4 and removed in 4.0.
- **MockMvc setup:** `@AutoConfigureMockMvc` configures a `MockMvc` bean for controller tests (needed with `@SpringBootTest`, which does not supply one by default), letting tests call endpoints without starting a server.
- **Test-only config:** `@TestConfiguration` declares extra beans that exist only in the test context (e.g. a fixed `Clock` or a stub gateway), and `@TestPropertySource(properties = "...")` overrides property values for the test without editing `application.yml`.
- **Monolith vs microservices:** a monolith is one deployable unit with a shared database and ACID transactions, while microservices deploy and scale independently, each owns its database, and data consistency is eventual (Saga pattern).
- **Synchronous REST between services:** simple, but it couples services, and if the callee is down the caller's request fails; `RestClient` (or `WebClient` for reactive) makes the call; `RestTemplate` is deprecated in Spring Framework 7.
- **Asynchronous messaging (Kafka/RabbitMQ):** the publisher sends an event (e.g. `kafkaTemplate.send("order-events", event)`) and does not wait, a `@KafkaListener` consumes it when ready, giving decoupling and resilience at the cost of eventual consistency.
- **Service discovery with Eureka:** the registry server uses `@EnableEurekaServer`, each client adds the Eureka client starter (no annotation needed) and points `eureka.client.service-url.defaultZone` at it, and `@LoadBalanced` on a `RestTemplate` bean lets calls use a service name such as `http://INVENTORY-SERVICE/...`.
- **Circuit breaker states (Resilience4j):** `CLOSED` passes requests through, `OPEN` fails fast without calling the service once the failure threshold is hit, and `HALF-OPEN` allows a limited number of test calls to check recovery.
- **Resilience4j config:** `@CircuitBreaker(name = "...", fallbackMethod = "...")` and `@Retry` wrap a method, and `slidingWindowSize`, `failureRateThreshold`, `waitDurationInOpenState`, `permittedNumberOfCallsInHalfOpenState` and `maxAttempts` tune the behavior.
- **API Gateway (general microservices concept):** a single entry point that routes client requests to the right backend service and can apply cross-cutting concerns such as authentication before forwarding.
- **Centralized configuration (general concept):** a config server such as Spring Cloud Config serves externalized configuration from one central store, so services fetch their settings from one place instead of each keeping its own copy.

- **Q:** Spring 4.3+ with a single constructor `OrderService(PaymentService p)` and no `@Autowired` annotation: does the container still inject `PaymentService` through that constructor?
  - Key pointer: `@Autowired` is optional on a single constructor since Spring 4.3; with two or more constructors you must annotate one.
  - **Example:** Input: `@Service class OrderService { OrderService(PaymentService p) {...} }` with `PaymentService` as a bean → Output: `OrderService` is created with `p` injected, no annotation needed.
- **Q:** Why is constructor injection preferred over field injection, and what does a `private final` field annotated with `@Autowired` do at compile time?
  - **Example:** Input: `@Autowired private final UserRepository repo;` with no constructor assigning `repo` → Output: compilation fails because the final field is never initialized.
- **Q:** Two injection points reference the same `@Service` bean under the default scope. Are the two references the same object?
  - Key pointer: the default scope is `singleton`, which is one instance per `ApplicationContext`, not per injection point.
  - **Example:** Input: `@Autowired A a1; @Autowired A a2;` where `A` is a default-scoped `@Service` → Output: `a1 == a2` is `true`.
- **Q:** A bean is annotated `@Scope("prototype")`. What happens when two different classes inject it?
  - **Example:** Input: `ctx.getBean(Cart.class) == ctx.getBean(Cart.class)` where `Cart` is `prototype` → Output: `false`, two distinct instances.
- **Q:** What three annotations does `@SpringBootApplication` combine, and what package does its component scan start from?
  - **Example:** Input: `package com.acme.orders;` with `@SpringBootApplication class OrdersApp` → Output: `@Configuration`, `@EnableAutoConfiguration` and `@ComponentScan` are active, scanning `com.acme.orders` and its sub-packages.
- **Q:** Your app has `spring-jdbc` and `HikariCP` on the classpath, and you declare your own `DataSource` `@Bean`. Does `DataSourceAutoConfiguration` create a second `DataSource`?
  - Key pointer: auto-configuration backs off when a user bean of the same type already exists, due to `@ConditionalOnMissingBean`.
  - **Example:** Input: custom `@Bean DataSource ds()` plus `DataSource.class` on classpath → Output: only the user-defined `ds` is used; the auto-configured default is skipped.
- **Q:** With no `app.max-retries` key defined, what does `@Value("${app.max-retries:5}") int maxRetries` hold, and what if the key is set to `3`?
  - **Example:** Input: key absent → Output: `5`; Input: `app.max-retries=3` → Output: `3`.
- **Q:** When an HTTP request arrives, which component receives it first, and which component decides which controller handles it?
  - **Example:** Input: `GET /api/products/5` → Output: `DispatcherServlet` (Front Controller) receives it, then `HandlerMapping` picks the handler, then interceptors run before the controller method.
- **Q:** A controller class has `@RequestMapping("/api/products")` and a method `@GetMapping("/{id}")`. What URL triggers this method with `id` bound to `42`?
  - **Example:** Input: `GET /api/products/42` → Output: `getById(42L)` is invoked, since class and method mappings are concatenated.
- **Q:** For `@RequestParam(required = false, defaultValue = "0") Double minPrice`, what value does `minPrice` receive when the request is `GET /api/products/search?name=laptop`?
  - Key pointer: `@RequestParam String name` without `required = false` is required, so a missing `name` results in a 400 response.
  - **Example:** Input: `GET /api/products/search?name=laptop` → Output: `name = "laptop"`, `minPrice = 0.0`.
- **Q:** A `POST /api/products` body fails bean validation on a field annotated `@NotBlank`. Which exception is raised and what status does the `GlobalExceptionHandler` on the Spring Boot page return?
  - **Example:** Input: body `{"name": ""}` against `@Valid @RequestBody Product` → Output: `MethodArgumentNotValidException` is handled and the response is `400` with an `ErrorResponse` listing `name: ...`.
- **Q:** A successful `create` call returns `ResponseEntity.created(URI.create("/api/products/" + id)).body(saved)`. What status code and headers does the client receive?
  - **Example:** Input: `POST /api/products` with a valid body, saved with id `7` → Output: `201 Created` with `Location: /api/products/7` and the saved product as body.
- **Q:** Given `List<Employee> findByDepartmentAndSalaryBetween(String dept, BigDecimal min, BigDecimal max)` on `EmployeeRepository`, what does Spring Data do with the method name?
  - Key pointer: Spring Data parses the method name into property conditions on the `Employee` entity; no method body is needed.
  - **Example:** Input: `findByDepartmentAndSalaryBetween("IT", 1000, 2000)` → Output: a query equivalent to `WHERE e.department = ?1 AND e.salary BETWEEN ?2 AND ?3`.
- **Q:** An entity has `@Id @GeneratedValue(strategy = GenerationType.IDENTITY) private Long id;`. Who assigns the id when a new entity is saved?
  - **Example:** Input: `employeeRepo.save(new Employee(...))` → Output: the database auto-increment assigns the value, and the returned entity has a non-null `id`.
- **Q:** Suppose in `Employee`, `manager` is `@ManyToOne @JoinColumn(name = "manager_id")` and `subordinates` is `@OneToMany(mappedBy = "manager")`. Which side owns the foreign key column?
  - Key pointer: `mappedBy` marks the inverse side, so the `employees` table's `manager_id` column is owned by the `@ManyToOne` side.
  - **Example:** Input: `Employee boss` with `e.setManager(boss)` and saved → Output: `manager_id` is written on `e`'s row; `boss.getSubordinates()` is not a stored column.
- **Q:** Loading 100 orders with a `LAZY` `items` collection, then calling `order.getItems().size()` in a loop, how many SQL statements run, and what is the standard fix?
  - **Example:** Input: `findAll()` then a loop over 100 orders touching `getItems()` → Output: 101 queries; with `@Query("SELECT o FROM Order o JOIN FETCH o.items ...")` it drops to 1 query.
- **Q:** A `@Transactional` method throws a checked `IOException` and nothing else is configured. Is the transaction rolled back?
  - Key pointer: the default rollback rule covers only `RuntimeException` and `Error`; `rollbackFor = Exception.class` changes that.
  - **Example:** Input: `@Transactional void process() throws IOException { repo.save(x); throw new IOException(); }` → Output: `x` is committed, no rollback occurs.
- **Q:** An outer `@Transactional transfer()` calls `logAudit()` annotated `@Transactional(propagation = Propagation.REQUIRES_NEW)`, then the outer method throws a `RuntimeException`. What persists?
  - **Example:** Input: `logAudit` completes, then `transfer` throws → Output: the audit row is committed in its own transaction, while the transfer's database changes are rolled back.
- **Q:** Inside one class, `public void methodA()` (no annotation) calls `this.methodB()`, which is annotated `@Transactional`. Does `methodB` run inside a transaction?
  - Key pointer: the call bypasses the Spring proxy, so the annotation is ignored; fix by moving `methodB` into another bean.
  - **Example:** Input: `methodA()` called from outside → Output: `methodB` runs without a transaction; its `save` calls each commit on their own.
- **Q:** In the `JwtAuthFilter`, what happens when a request arrives with no `Authorization: Bearer ...` header to a protected endpoint?
  - **Example:** Input: `GET /api/orders` with no header → Output: the filter calls `filterChain.doFilter` without setting authentication, and the `anyRequest().authenticated()` rule denies the request.
- **Q:** A `@PreAuthorize("hasRole('ADMIN') or #id == authentication.principal.id")` annotates `deleteUser(@PathVariable Long id)`. Who can delete user 8?
  - **Example:** Input: user with id `7` and `ROLE_USER` calls `DELETE /api/users/8` → Output: `403`-style denial (method not invoked); the same user deleting `/api/users/7` is allowed.
- **Q:** Two microservices each own a separate database, and an order must reserve stock and charge payment. Why can't a single `@Transactional` boundary cover both, and what pattern handles it?
  - **Example:** Input: `OrderService` writes to `orders_db` and `InventoryService` writes to `inventory_db` → Output: no single local ACID transaction spans both; consistency is reached eventually, typically via the Saga pattern.
- **Q:** `OrderService` calls `inventory-service` over synchronous `RestTemplate`, and it is down. What happens to the order request, and how does publishing an `ORDER_CREATED` event to Kafka change this?
  - **Example:** Input: inventory down, `checkStock` called → Output: the call fails and the order request fails; with `kafkaTemplate.send("order-events", ...)` the publisher returns without waiting and the event waits in the topic for the consumer.
- **Q:** Eureka client with `@LoadBalanced` on a `RestTemplate` bean. Why does `http://INVENTORY-SERVICE/api/products/7` work without a host and port?
  - Key pointer: without `@LoadBalanced`, `RestTemplate` cannot resolve a logical service name and the request fails with an unknown-host error.
  - **Example:** Input: `restTemplate.getForObject("http://INVENTORY-SERVICE/api/products/7", ...)` → Output: Eureka resolves the name to a registered instance and the call is load-balanced across instances.
- **Q:** With `slidingWindowSize: 10` and `failureRateThreshold: 50`, six of the last ten calls to `productService` failed. What state is the circuit breaker in, and what does a caller receive?
  - **Example:** Input: 6 failures out of the last 10 calls (60%) → Output: the circuit moves to `OPEN`; further calls fail fast and `getDefaultProduct(id, ex)` returns the "Default Product".
- **Q:** For `@CircuitBreaker(name = "productService", fallbackMethod = "getDefaultProduct")`, what must the fallback method's signature look like?
  - Key pointer: the fallback must have the same return type and parameters as the protected method, plus an extra trailing exception parameter.
  - **Example:** Input: `getProduct(Long id)` returns `CompletableFuture<Product>` → Output: `getDefaultProduct(Long id, Exception ex)` returning `CompletableFuture<Product>` is a valid fallback.
- **Q:** A client calls one public URL, `https://api.example.com/orders/7`, and the order service runs on a private host. What component routes the request and where can authentication be applied?
  - **Example:** Input: gateway route `/orders/**` to `order-service` → Output: the gateway forwards `GET /orders/7` to `order-service`, and can validate the JWT before forwarding.
- **Q:** Five microservices all need the same database URL and a feature flag, and the team wants one place to change them. Which microservices component provides that, and how do services get their settings?
  - **Example:** Input: each service starts with a config-server URL → Output: each service fetches its externalized properties from the central config server at startup, rather than from local `application.yml` copies.
- **Q:** Two `DataSource` beans exist, `primaryDs` marked `@Primary` and `reportingDs`. A repository constructor has `@Qualifier("reportingDs") DataSource ds`. Which bean is injected?
  - Key pointer: `@Qualifier` overrides `@Primary`; `@Primary` only wins when no qualifier is specified at the injection point.
  - **Example:** Input: constructor parameter `@Qualifier("reportingDs") DataSource ds` → Output: `reportingDs` is injected, not `primaryDs`.
- **Q:** A bean is annotated `@Conditional(FeatureEnabledCondition.class)`, whose `matches()` returns `true` only when `feature.x.enabled=true`. The property is `false`. Is the bean created?
  - Key pointer: `@Conditional` is the base mechanism behind every `@ConditionalOn*` annotation, so a failing condition means the bean is never registered.
  - **Example:** Input: `feature.x.enabled=false` → Output: the bean is not registered; an injection point that requires it fails at startup unless it is optional.
- **Q:** A `@Service` is annotated `@Lazy` and nothing in the context injects it at startup. Does its constructor run when the application starts?
  - **Example:** Input: `@Lazy @Service class ReportService { ReportService() { log("init"); } }` with no injection point → Output: `init` is not logged at startup; it is logged the first time `ReportService` is requested.
- **Q:** A `@WebMvcTest(OrderController.class)` test has `OrderController` depending on `OrderService`, and the test does not declare anything for `OrderService`. What happens, and what annotation fixes it?
  - Key pointer: `@WebMvcTest` loads only the web layer, so services and repositories are absent from the context and must be supplied.
  - **Example:** Input: `@WebMvcTest(OrderController.class)` with no mock for `OrderService` → Output: context startup fails with `NoSuchBeanDefinitionException`; adding `@MockitoBean OrderService orderService` resolves it.
- **Q:** A `@DataJpaTest` method saves an `Employee` and the test ends. Is that row visible to the next test method?
  - Key pointer: `@DataJpaTest` runs each test in a transaction that is rolled back afterwards, and it uses an in-memory database by default.
  - **Example:** Input: test A calls `employeeRepo.save(new Employee("Ana"))`, then test B calls `employeeRepo.count()` → Output: test B sees `0` (assuming it starts empty), because test A's transaction was rolled back.
- **Q:** A test needs the full application wired with real beans and a real datasource, including services and repositories, to check an end-to-end flow. Which annotation fits, and what does it load?
  - **Example:** Input: `@SpringBootTest class CheckoutFlowIT` → Output: the complete `ApplicationContext` is loaded, so every service, repository and controller is a real bean.
- **Q:** A test uses `@MockitoSpyBean EmailService emailService` and does not stub anything, then calls `checkout()` and verifies `emailService.send(...)` was called. Does the real `send()` method execute?
  - Key pointer: `@MockitoSpyBean` wraps the real bean, so unstubbed methods run real code; `@MockitoBean` would return defaults and skip the real logic.
  - **Example:** Input: `@MockitoSpyBean` on `EmailService`, no stubbing, `checkout()` runs → Output: the real `send()` body executes, and `verify(emailService).send(...)` passes.
- **Q:** A `@SpringBootTest` class autowires a `MockMvc` field but has no other annotation. What is the result?
  - **Example:** Input: `@SpringBootTest class ApiTest { @Autowired MockMvc mvc; }` → Output: no `MockMvc` bean is available and context setup fails; adding `@AutoConfigureMockMvc` supplies it.
- **Q:** A test class is annotated `@TestPropertySource(properties = "app.max-retries=1")`, while `application.yml` sets `app.max-retries: 5`. What value does `@Value("${app.max-retries}")` receive inside that test?
  - **Example:** Input: `@Value("${app.max-retries}") int retries` in the test context → Output: `1`; the production `application.yml` value is overridden only for this test.
- **Q:** A controller has `@CrossOrigin(origins = "https://app.example.com")`. A browser request from `https://evil.example` calls the endpoint. Does the response allow the browser to read it?
  - **Example:** Input: `Origin: https://evil.example` → Output: no `Access-Control-Allow-Origin` header matching that origin is returned, so the browser blocks the cross-origin read; `https://app.example.com` requests succeed.
- **Q:** A service method is annotated `@Secured("ADMIN")` and the app has `@EnableMethodSecurity` with default settings. An authenticated user without the admin role calls it. Is the check enforced?
  - Key pointer: `@Secured` needs `securedEnabled = true` on `@EnableMethodSecurity`, and roles are written with the `ROLE_` prefix (e.g. `ROLE_ADMIN`) in the annotation.
  - **Example:** Input: `@Secured("ADMIN")` with default `@EnableMethodSecurity` → Output: the annotation is not enforced by default; with `@EnableMethodSecurity(securedEnabled = true)` and `@Secured("ROLE_ADMIN")`, the call is denied for a non-admin.

---

## 5. Brain Teasers / Classic Puzzles

**Reference:**
- Josephus problem (eliminate every k-th): recurrence `J(n,k) = (J(n-1,k) + k) % n`, 0-indexed, with `J(1,k)=0`. For k=2 specifically, there's a closed form using the highest power of 2 ≤ n.
- "Work backward from the end state" is often faster than forward simulation for doubling/halving puzzles (e.g. spider web, lily pad coverage).
- Parity arguments (odd/even counts) frequently determine the final outcome in ball/token elimination puzzles without needing full simulation.
- For probability puzzles, remember a stopping rule based on outcome (e.g. "stop at first boy") does NOT change the per-trial probability of each individual event.

- **Q:** 100 people in a circle; person 1 kills the next, passes the sword, repeat — who survives? (Josephus, k=2)
  - Key pointer: for n people with k=2, survivor = `2L+1` where `n = 2^p + L`.
  - **Example:** Input: n = 100 → Output: `73` (100 = 64 + 36, so 2 × 36 + 1 = 73).
- **Q:** Generalized Josephus — A people in a circle, person 1 kills the clockwise neighbor and passes the knife; find the last survivor.
  - **Example:** Input: A = 5 → Output: person `3` survives (1 kills 2, 3 kills 4, 5 kills 1, 3 kills 5).
- **Q:** A spider's web doubles in size daily, fully built on day 15 — on what day is it 25% built?
  - Key pointer: work backward: day 14 = 50%, day 13 = 25%.
  - **Example:** Input: 100% on day 15 → Output: day `13` (25%).
- **Q:** Bag has 20 blue + N red balls; each move removes 2, replacing with blue if same color or red if different — what color remains?
  - Key pointer: parity of the red-ball count determines the result (odd→red, even→blue).
  - **Example:** Input: N = 3 red balls → Output: `red` (3 is odd, so the last ball is red).
- **Q:** In a country where families have children until a boy is born (equal probability each birth), what's the long-run boy:girl ratio? → 1:1 (the stopping rule doesn't change per-birth probability).
  - **Example:** Input: 1000 families, each stopping at the first boy → Output: about 1000 boys and about 1000 girls in total, so the ratio is `1:1`.
- **Q:** A bike's service is due at 500km OR 3 months, whichever first — print eligibility.
  - Key pointer: this is an OR condition, not AND.
  - **Example:** Input: 500 km and 1 month since last service → Output: `due` (the km threshold is met, and OR needs only one condition).
- **Q:** Given a land "zone" number, determine max building height per a zone-range table (1-5→30m, 6-10→45m), or "prohibited" outside all ranges.
  - **Example:** Input: zone 7 → Output: `45m`; zone 12 with no matching range → Output: `prohibited`.
