# Spring Boot Reference

*Last updated: 2026-12-25.*

> Spring Boot · REST · Data JPA · Security · Microservices
>
> Related: [Java Complete Reference](Java_Complete_Reference.md) · [Java Design Patterns](Java_Design_Patterns.md)

---

## Table of Contents

- [Section 1: Spring Boot & Microservices](#section-1-spring-boot--microservices)
- [Section 2: Quick Reference Cheat Sheet](#section-2-quick-reference-cheat-sheet)

---

# Section 1: Spring Boot & Microservices

---

## 1.1 IoC & Dependency Injection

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

## 1.2 Spring Boot Auto-configuration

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

## 1.3 Spring MVC REST API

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

## 1.4 Spring Data JPA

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

    @Column(unique = true)
    private String email;

    private BigDecimal salary;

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
    List<Employee> findHighEarners(@Param("minSalary") BigDecimal minSalary);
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

## 1.5 `@Transactional`

Wraps a method in a database transaction. If the method completes normally, transaction is committed. If a `RuntimeException` is thrown, it rolls back.

```java
@Service
public class BankingService {

    // PROPAGATION.REQUIRED (default): joins existing transaction or creates new
    @Transactional
    public void transfer(Long fromId, Long toId, BigDecimal amount) {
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
- **Method visibility:** `@Transactional` on a `private` method is ignored. With class-based proxies (the Spring Boot default), `protected` and package-visible methods also work since Spring 6.0; interface-based proxies need `public` methods.
- **Self-invocation:** If `methodA()` calls `this.methodB()` (both `@Transactional`), the `@Transactional` on `methodB()` is bypassed because the call doesn't go through the proxy.
- **Default rollback:** Only rolls back on `RuntimeException` and `Error`. Checked exceptions do NOT trigger rollback by default.
- **Transaction timeout:** Use `@Transactional(timeout=30)` to auto-rollback long transactions.

---

## 1.6 Spring Security — JWT Authentication Flow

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

### Security configuration (`SecurityFilterChain`)

The filter above does nothing until a filter chain uses it.

```java
@Configuration
@EnableWebSecurity
@EnableMethodSecurity
public class SecurityConfig {

    @Bean
    SecurityFilterChain filterChain(HttpSecurity http, JwtAuthFilter jwtFilter) throws Exception {
        return http
            .csrf(csrf -> csrf.disable())     // safe only because no cookie or session authenticates requests
            .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/api/auth/**", "/actuator/health/**").permitAll()
                .requestMatchers("/api/admin/**").hasRole("ADMIN")
                .anyRequest().authenticated())               // keep the catch-all last
            .exceptionHandling(e -> e.authenticationEntryPoint(new HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED)))
            .addFilterBefore(jwtFilter, UsernamePasswordAuthenticationFilter.class)
            .build();
    }

    // A @Component filter is also auto-registered as a servlet filter; turn that second copy off
    @Bean
    FilterRegistrationBean<JwtAuthFilter> jwtRegistration(JwtAuthFilter filter) {
        FilterRegistrationBean<JwtAuthFilter> registration = new FilterRegistrationBean<>(filter);
        registration.setEnabled(false);
        return registration;
    }

    @Bean
    UserDetailsService users() {      // demo only: real users come from a database
        return new InMemoryUserDetailsManager(
            User.withUsername("asha").password("{noop}unused").roles("USER").build());
    }
}
```

Rules are checked top to bottom and the first match wins. Without the `exceptionHandling` line, a request with no credentials gets **403** rather than 401. Keep CSRF protection **on** for any application that authenticates with cookies.

---

## 1.7 Microservices Architecture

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
// Synchronous REST with RestClient (RestTemplate is deprecated in Spring Framework 7)
@Service
public class OrderService {
    private final RestClient restClient;

    public OrderService(RestClient.Builder builder) {
        this.restClient = builder.baseUrl("http://inventory-service/api").build();
    }

    public boolean checkStock(Long productId, int quantity) {
        StockResponse response = restClient.get()
            .uri("/stock/{id}", productId)
            .retrieve()
            .body(StockResponse.class);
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

// Eureka Client: no annotation needed. Add spring-cloud-starter-netflix-eureka-client
// and set eureka.client.service-url.defaultZone
@SpringBootApplication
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

> Sections 1.8 to 1.15 and the security configuration in 1.6 were compiled and tested with Spring Boot 4.2.1 on Java 21, using H2 and an embedded Kafka broker. They share one example: a small product API.

## 1.8 DTOs and Pagination

Do not expose entities in the API. A **DTO** controls which fields a client can read or set, and lets the database change without breaking the contract.

```java
@Entity
public class Product {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    private String name;
    private BigDecimal price;
    private int stock;

    @Version                 // Hibernate checks and increments this on every update
    private long version;

    protected Product() {}   // required by JPA

    public Product(String name, BigDecimal price, int stock) {
        this.name = name; this.price = price; this.stock = stock;
    }

    public void reserve(int quantity) {
        if (quantity > stock) throw new IllegalStateException("Not enough stock");
        stock -= quantity;
    }
```

```java
// Request DTO: only the fields a client may set (no id, no version)
public record ProductRequest(@NotBlank String name,
                             @NotNull @Positive BigDecimal price,
                             @PositiveOrZero int stock) {}
```

```java
// Response DTO: the API contract stays stable when the entity changes
public record ProductResponse(Long id, String name, BigDecimal price, int stock) {
    static ProductResponse from(Product p) {
        return new ProductResponse(p.getId(), p.getName(), p.getPrice(), p.getStock());
    }
}
```

```java
public interface ProductRepository extends JpaRepository<Product, Long> {
    Page<Product> findByNameContainingIgnoreCase(String name, Pageable pageable);
}
```

```java
@Service
public class ProductService {
    private final ProductRepository repository;

    public ProductService(ProductRepository repository) { this.repository = repository; }

    @Transactional(readOnly = true)
    public Page<ProductResponse> search(String name, Pageable pageable) {
        return repository.findByNameContainingIgnoreCase(name, pageable).map(ProductResponse::from);
    }

    @Cacheable(cacheNames = "products", key = "#id")       // the method runs only on a cache miss
    @Transactional(readOnly = true)
    public ProductResponse get(Long id) {
        return ProductResponse.from(repository.findById(id).orElseThrow());
    }

    @Transactional
    public ProductResponse create(ProductRequest request) {
        Product product = new Product(request.name(), request.price(), request.stock());
        return ProductResponse.from(repository.save(product));
    }

    @CacheEvict(cacheNames = "products", key = "#id")      // drop the stale entry after a change
    @Transactional
    public void reserve(Long id, int quantity) {
        repository.findById(id).orElseThrow().reserve(quantity);   // saved at commit (dirty checking)
    }
}
```

```java
@RestController
@RequestMapping("/api/products")
public class ProductController {
    private final ProductService service;

    public ProductController(ProductService service) { this.service = service; }

    // GET /api/products?name=lap&page=0&size=20&sort=price,desc
    @GetMapping
    public PagedModel<ProductResponse> search(@RequestParam(defaultValue = "") String name,
                                              @PageableDefault(size = 20, sort = "id") Pageable pageable) {
        return new PagedModel<>(service.search(name, pageable));   // stable JSON: content + page
    }

    @PostMapping
    public ResponseEntity<ProductResponse> create(@Valid @RequestBody ProductRequest request) {
        ProductResponse created = service.create(request);
        return ResponseEntity.created(URI.create("/api/products/" + created.id())).body(created);
    }
}
```

`Pageable` is filled from the `page`, `size` and `sort` query parameters, with a maximum size of 2000 by default (`spring.data.web.pageable.max-page-size`). A `Page` runs an extra count query; return a `Slice` when you only need "is there a next page".

---

## 1.9 Optimistic Locking

With `@Version` on the entity (above), the update becomes `UPDATE ... WHERE id = ? AND version = ?`. If someone else changed the row first, nothing matches and Spring throws `OptimisticLockingFailureException`, instead of silently overwriting their change.

```java
@RestControllerAdvice
public class ConflictHandler {
    @ExceptionHandler(OptimisticLockingFailureException.class)
    public ProblemDetail onConflict(OptimisticLockingFailureException ex) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.CONFLICT,
                "The record was changed by someone else. Reload and retry.");
    }
}
```

| | Optimistic (`@Version`) | Pessimistic (`@Lock(PESSIMISTIC_WRITE)`) |
|---|---|---|
| How | Check the version when writing | Lock the row when reading |
| Good when | Conflicts are rare | Conflicts are frequent |
| Cost | The loser retries or gets an error | Others wait; deadlocks are possible |

To protect an edit across two requests, send the version to the client and compare it when the update comes back.

---

## 1.10 Database Migrations with Flyway

Add `spring-boot-starter-flyway` (and the module for your database, such as `flyway-database-postgresql`). Scripts in `src/main/resources/db/migration` run once, in version order, at startup.

`V1__create_product.sql`:

```sql
CREATE TABLE product (
    id      BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    name    VARCHAR(100)   NOT NULL,
    price   NUMERIC(12, 2) NOT NULL,
    stock   INT            NOT NULL,
    version BIGINT         NOT NULL
);
```

Never edit a script that has been applied: Flyway compares checksums and refuses to start. Add `V2__...` instead.

`application.properties` for the example:

```properties
# Flyway owns the schema; Hibernate only checks that the entities match it
spring.jpa.hibernate.ddl-auto=validate

# Actuator: expose only what you need
management.endpoints.web.exposure.include=health,info,metrics
management.endpoint.health.probes.enabled=true

# Kafka JSON messages
spring.kafka.producer.value-serializer=org.springframework.kafka.support.serializer.JacksonJsonSerializer
spring.kafka.consumer.value-deserializer=org.springframework.kafka.support.serializer.JacksonJsonDeserializer
spring.kafka.consumer.properties.spring.json.trusted.packages=demo
spring.kafka.consumer.auto-offset-reset=earliest
```

---

## 1.11 Caching

Add `spring-boot-starter-cache` and enable it:

```java
// Keep these off the @SpringBootApplication class: slice tests such as @WebMvcTest
// load that class and would then fail because they have no CacheManager
@Configuration
@EnableCaching       // without this, @Cacheable does nothing
@EnableScheduling    // without this, @Scheduled never runs
class CachingAndScheduling {}
```

`@Cacheable` and `@CacheEvict` are shown on `ProductService` above.

- The default cache is an in-memory map with **no expiry**, one per instance. Use Caffeine for size and time limits, or Redis to share between instances.
- Like `@Transactional`, it works through a proxy: a call from inside the same class skips the cache.
- A read that runs between the eviction and the commit can cache the old value again, so set a time-to-live on data that changes.

---

## 1.12 Scheduling

```java
@Component
public class StockReport {
    private final ProductRepository repository;
    final AtomicInteger runs = new AtomicInteger();

    public StockReport(ProductRepository repository) { this.repository = repository; }

    // fixedDelay: the next run starts this long after the previous one ends
    @Scheduled(fixedDelayString = "${app.report.delay-ms:60000}")
    public void report() {
        System.out.println("Products in catalogue: " + repository.count());
        runs.incrementAndGet();
    }

    // cron fields: second minute hour day month weekday
    @Scheduled(cron = "0 0 2 * * *", zone = "UTC")
    public void nightly() { /* runs at 02:00 UTC */ }
}
```

By default all `@Scheduled` methods share **one thread**, so a slow job delays the others (`spring.task.scheduling.pool.size`). Every application instance runs the schedule; use a lock such as ShedLock when a job must run only once.

---

## 1.13 Actuator

`spring-boot-starter-actuator` adds operational endpoints.

| Endpoint | Shows |
|---|---|
| `/actuator/health` | UP or DOWN, from the health indicators |
| `/actuator/health/liveness`, `/readiness` | Probes for Kubernetes |
| `/actuator/metrics` | JVM, HTTP and pool metrics (Micrometer) |
| `/actuator/info` | Build and application information |

```java
@Component
public class CatalogHealthIndicator implements HealthIndicator {   // shows up as "catalog"
    private final ProductRepository repository;

    public CatalogHealthIndicator(ProductRepository repository) { this.repository = repository; }

    @Override
    public Health health() {
        return Health.up().withDetail("products", repository.count()).build();
    }
}
```

Health details are hidden by default. Endpoints such as `env` and `heapdump` expose secrets, so expose only what you need and protect the rest.

---

## 1.14 Messaging with Kafka

Add `spring-boot-starter-kafka`. The JSON serializer settings are in the properties file in 1.10.

```java
@Component
public class OrderPublisher {
    private final KafkaTemplate<String, OrderPlaced> kafka;

    public OrderPublisher(KafkaTemplate<String, OrderPlaced> kafka) { this.kafka = kafka; }

    public void publish(OrderPlaced event) {
        // same key, same partition, so events for one order stay in order
        kafka.send("orders", event.orderId(), event);
    }
}
```

```java
@Component
public class OrderListener {
    private final ProductService products;
    // demo only: production code records processed ids in the database, in the same transaction
    private final Set<String> processed = ConcurrentHashMap.newKeySet();

    public OrderListener(ProductService products) { this.products = products; }

    @KafkaListener(topics = "orders", groupId = "inventory")
    public void onOrder(OrderPlaced event) {
        if (processed.contains(event.orderId())) return;    // delivery is at-least-once
        products.reserve(event.productId(), event.quantity());
        processed.add(event.orderId());
    }
}
```

- A **consumer group** shares the partitions of a topic; each partition goes to one consumer in the group, so order is kept per key.
- By default a failing record is retried a few times, then logged and skipped. Send it to a dead-letter topic (`@RetryableTopic` or `DeadLetterPublishingRecoverer`) instead.
- Wrap the deserializer in `ErrorHandlingDeserializer`, so one malformed message cannot block a partition.
- Saving to the database and publishing are not one transaction. Use the **outbox pattern** when an event must not be lost.

---

## 1.15 Testing

| Test | Loads | Use for |
|---|---|---|
| Plain JUnit and Mockito | Nothing | Business logic; fastest |
| `@WebMvcTest` | Web layer | Status codes, validation, JSON, security rules |
| `@DataJpaTest` | JPA and database | Queries, mappings, migrations |
| `@SpringBootTest` | Everything | A few end-to-end wiring checks |

In Spring Boot 4 the slice tests come from per-technology starters: `spring-boot-starter-webmvc-test`, `spring-boot-starter-data-jpa-test` and `spring-boot-starter-security-test`.

```java
@WebMvcTest(ProductController.class)                 // web layer only
@Import({SecurityConfig.class, JwtService.class})    // use the real security rules
class ProductControllerTest {
    @Autowired MockMvc mvc;
    @MockitoBean ProductService service;

    @Test
    void createsProduct() throws Exception {
        when(service.create(any())).thenReturn(new ProductResponse(7L, "Pen", new BigDecimal("1.50"), 3));

        mvc.perform(post("/api/products").with(user("asha"))
                .contentType(MediaType.APPLICATION_JSON)
                .content("""
                        {"name": "Pen", "price": 1.50, "stock": 3}"""))
           .andExpect(status().isCreated())
           .andExpect(header().string("Location", "/api/products/7"))
           .andExpect(jsonPath("$.name").value("Pen"));
    }

    @Test
    void rejectsBlankName() throws Exception {
        mvc.perform(post("/api/products").with(user("asha"))
                .contentType(MediaType.APPLICATION_JSON)
                .content("""
                        {"name": "", "price": 1.50, "stock": 3}"""))
           .andExpect(status().isBadRequest());
    }

    @Test
    void anonymousIsRejected() throws Exception {
        mvc.perform(post("/api/products")).andExpect(status().isUnauthorized());
    }
}
```

```java
@DataJpaTest                                   // JPA only, in-memory database, rolled back after each test
class ProductRepositoryTest {
    @Autowired ProductRepository repository;
    @Autowired jakarta.persistence.EntityManager entityManager;

    @Test
    void searchesByNameOnePageAtATime() {
        repository.save(new Product("Laptop", new BigDecimal("900.00"), 1));
        repository.save(new Product("Lamp", new BigDecimal("20.00"), 1));
        repository.save(new Product("Pen", new BigDecimal("1.50"), 1));

        var page = repository.findByNameContainingIgnoreCase("la", PageRequest.of(0, 1));

        assertThat(page.getContent()).hasSize(1);
        assertThat(page.getTotalElements()).isEqualTo(2);
    }

    @Test
    void staleUpdateFails() {
        Product stale = repository.saveAndFlush(new Product("Pen", new BigDecimal("1.50"), 5));
        entityManager.detach(stale);                                  // our old copy (version 0)

        repository.findById(stale.getId()).orElseThrow().reserve(1);  // someone else updates it
        repository.flush();                                           // version becomes 1

        stale.reserve(2);
        assertThatThrownBy(() -> repository.saveAndFlush(stale))
                .isInstanceOf(OptimisticLockingFailureException.class);
    }
}
```

H2 is convenient but is not your production database; use Testcontainers to run repository tests against the real one.

---

# Section 2: Quick Reference Cheat Sheet

---

## 2.1 Spring Annotations Quick Reference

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
| `@MockitoBean` | Replace bean with Mockito mock (was `@MockBean`, removed in Spring Boot 4) |
| `@MockitoSpyBean` | Replace bean with Mockito spy (was `@SpyBean`, removed in Spring Boot 4) |
| `@AutoConfigureMockMvc` | Configure MockMvc for controller testing |
| `@TestConfiguration` | Additional beans for test context only |

---

*End of Document — Spring Boot Reference*
