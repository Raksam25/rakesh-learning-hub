# SDET Observability

*Last updated: 2026-12-25.*

> Lead SDET / Test Architect / Principal Test Engineer topics on observability: the three signals, OpenTelemetry, using traces, logs and metrics **inside tests**, testing alerts and dashboards, observing the test pipeline itself, SLOs and error budgets, and debugging with telemetry. It builds on the short sections in [SDET_Framework_Design.md](SDET_Framework_Design.md) (test logging in section 4, shift-right and SLOs in section 9) and ties into the domain guides in [SDET_Domain_Playbook.md](SDET_Domain_Playbook.md).

## Table of Contents
1. [Why an SDET Needs Observability](#1-why-an-sdet-needs-observability)
2. [The Signals: Logs, Metrics and Traces](#2-the-signals-logs-metrics-and-traces)
3. [OpenTelemetry in Practice](#3-opentelemetry-in-practice)
4. [Using Observability Inside Tests](#4-using-observability-inside-tests)
5. [Testing Alerts, Dashboards and the Telemetry Itself](#5-testing-alerts-dashboards-and-the-telemetry-itself)
6. [Observing the Test Pipeline](#6-observing-the-test-pipeline)
7. [SLOs, Error Budgets and Alerting](#7-slos-error-budgets-and-alerting)
8. [Debugging with Telemetry](#8-debugging-with-telemetry)
9. [Domain Examples: What to Watch](#9-domain-examples-what-to-watch)
10. [Interview Questions with Answers](#10-interview-questions-with-answers)

---

## 1. Why an SDET Needs Observability

**Monitoring** checks for problems you predicted (a dashboard and an alert for each known failure). **Observability** is the ability to ask **new** questions of a running system from the data it emits, without shipping new code. Distributed systems fail in ways nobody predicted, so tests alone cannot cover them, and test results alone cannot explain them.

An SDET uses observability in four ways:

| Use | What it gives you |
|---|---|
| **Testing** | Assertions that look inside the system (a query count, a downstream call, an emitted event) that a response body cannot show |
| **Diagnosis** | A failing or flaky test is linked to the exact trace and logs of that run, so a failure is explained, not re-run |
| **Verification in production** | Canary checks, synthetic journeys and SLO tracking show whether a release really works for users |
| **Quality measurement** | Escape rate, time to detect and time to restore come from production signals |

Two frameworks name what to measure:
- **The four golden signals** (Google SRE): **latency**, **traffic**, **errors** and **saturation**.
- **RED** for request-driven services: **rate**, **errors**, **duration**. **USE** for resources (CPU, memory, pools, queues): **utilization**, **saturation**, **errors**.

---

## 2. The Signals: Logs, Metrics and Traces

| Signal | What it is | Best for | Weakness |
|---|---|---|---|
| **Logs** | Timestamped records of discrete events | The detail of what happened in one place | Expensive at volume, hard to follow across services |
| **Metrics** | Numbers aggregated over time (counters, gauges, histograms) | Trends, alerting, SLOs, capacity | Cannot say which request failed |
| **Traces** | The path of one request across services, as a tree of **spans** with timings | Where time went, which dependency failed, the call graph | Sampling hides some requests; needs propagation everywhere |

Related: **events and real-user monitoring** (what the user experienced in the browser or app) and **profiles** (where CPU and memory go). The signals are most useful **together**: a metric alert leads to a trace, and the trace id finds the logs.

### 2.1 Logs

- **Structured** (JSON), one event per line, with fixed field names: timestamp, level, service, environment, message, **trace id and span id**, and the business identifiers that matter (order id, tenant id).
- **Levels** mean something: `ERROR` means a person or a process must act, `WARN` means unexpected but handled. An error logged at every layer of the stack becomes noise, so log it **once**, where it is handled.
- **No secrets or personal data** (tokens, card numbers, full names, health data). Redact at the source.
- **Sampling and retention** control cost; keep errors and slow requests.

```json
{"ts":"2026-12-03T10:15:42.318Z","level":"ERROR","service":"payments","env":"staging",
 "trace_id":"4bf92f3577b34da6a3ce929d0e0e4736","span_id":"00f067aa0ba902b7",
 "msg":"authorization failed","order_id":"o-1042","psp":"acme-pay","reason":"psp_unavailable"}
```

### 2.2 Metrics

- **Counter** (only goes up: requests, errors), **gauge** (goes up and down: queue depth, active sessions), **histogram** (distribution: request duration in buckets).
- **Use percentiles, not averages.** An average hides the slow tail; p95 and p99 come from histograms.
- **Labels** (dimensions) make metrics sliceable: route, status class, region. **Cardinality** is the number of distinct label combinations; a label such as `user_id` or a URL containing an id creates millions of series and breaks the system and its bill. Keep labels to a small bounded set.
- **Naming:** `http_server_request_duration_seconds`, `orders_created_total`, with units in the name.

```promql
# p95 latency per route over 5 minutes
histogram_quantile(0.95, sum by (le, route) (rate(http_server_request_duration_seconds_bucket[5m])))

# error ratio
sum(rate(http_server_requests_total{status=~"5.."}[5m])) / sum(rate(http_server_requests_total[5m]))
```

### 2.3 Traces

- A **trace** is one request's journey; a **span** is one unit of work in it (an HTTP handler, a database query, a call to a supplier) with a start, a duration, attributes and a status.
- **Context propagation** passes the trace id between services in a header. The standard is W3C Trace Context: `traceparent: 00-<trace-id 32 hex>-<parent-span-id 16 hex>-<flags>`, plus `tracestate`. A service that does not forward the header **breaks the trace**.
- **Sampling:** *head* sampling decides at the start (cheap, but may drop the interesting requests); *tail* sampling decides after the trace is complete, so it can keep every error and every slow trace and a small share of the rest.

### 2.4 Which signal answers which question

| Question | Signal |
|---|---|
| Is the service healthy right now? How many errors? | Metrics |
| Why was *this* request slow? | Trace |
| What exactly happened in this component? | Logs, found by the trace id |
| Did the new release change latency or errors? | Metrics, split by version |
| Which dependency is making us slow? | Trace (span durations) and dependency metrics |
| Are we meeting our promise to users? | SLI metrics against the SLO |

---

## 3. OpenTelemetry in Practice

**OpenTelemetry (OTel)** is the vendor-neutral standard for generating and shipping traces, metrics and logs. You instrument once and choose the backend (Prometheus, Grafana Tempo and Loki, Jaeger, a commercial vendor) later.

| Part | Role |
|---|---|
| **API and SDK** | The interfaces your code calls, and the implementation that processes and exports data |
| **Instrumentation** | **Automatic** (a Java agent or library wrappers for HTTP, JDBC, messaging) and **manual** (spans and metrics for your own business logic) |
| **OTLP** | The wire protocol (gRPC on port 4317, HTTP on 4318) |
| **Collector** | A separate process that receives, processes (batching, filtering, sampling) and exports telemetry; keeps vendor choice and sampling out of the application |
| **Semantic conventions** | Standard attribute names (`http.request.method`, `db.system.name`) so tools understand the data |
| **Resource attributes** | Who emitted it: `service.name`, `service.version`, `deployment.environment.name` |

Older instrumentation still emits the previous names `db.system` and `deployment.environment`. Check what your agent version sends before you write queries or assertions.

**A manual span around a business step**

```java
Tracer tracer = GlobalOpenTelemetry.getTracer("checkout");

Span span = tracer.spanBuilder("authorize-payment")
        .setAttribute("psp.name", psp.name())
        .setAttribute("order.id", order.id())          // useful on a span; do NOT use it as a metric label
        .startSpan();
try (Scope ignored = span.makeCurrent()) {
    return psp.authorize(order);
} catch (Exception e) {
    span.recordException(e);
    span.setStatus(StatusCode.ERROR, e.getMessage());
    throw e;
} finally {
    span.end();
}
```

**A Collector configuration that keeps every error and slow trace** (tail sampling is in the contrib distribution):

```yaml
receivers:
  otlp:
    protocols:                                  # the default is localhost, unreachable from other containers
      grpc: { endpoint: 0.0.0.0:4317 }
      http: { endpoint: 0.0.0.0:4318 }
processors:
  tail_sampling:
    decision_wait: 10s
    policies:
      - { name: keep-errors, type: status_code, status_code: { status_codes: [ERROR] } }
      - { name: keep-slow,   type: latency,     latency: { threshold_ms: 1000 } }
      - { name: sample-rest, type: probabilistic, probabilistic: { sampling_percentage: 5 } }
  batch: {}
exporters:
  otlp:
    endpoint: tempo:4317
    tls: { insecure: true }
service:
  pipelines:
    traces: { receivers: [otlp], processors: [tail_sampling, batch], exporters: [otlp] }
```

**In test environments:** run the application with the OTel Java agent and a Collector plus a trace backend (for example Jaeger or Tempo) in the same Docker Compose or Testcontainers setup (see [Automation Reference 7.11](SDET_Automation_Reference.md#711-docker-for-test-automation)), so tests can read the telemetry their own requests produced.

---

## 4. Using Observability Inside Tests

### 4.1 Correlation: tie every test to its telemetry

- Send a **trace id the test controls** (the `traceparent` header) or a `X-Test-Id` header on every request. Services should put it in logs and spans.
- On failure, **attach a link** to the trace and the log query for that id to the test report (Allure, Playwright report, CI summary). The person looking at a red test then starts at the cause, not at a screenshot.
- In parallel runs, the id separates one test's telemetry from the others (the same idea as the `MDC` test logging in [Framework Design 4](SDET_Framework_Design.md#4-observability--logging-in-tests)).

### 4.2 Trace-based assertions: check how, not only what

A response can be correct while the system behaves badly underneath. A trace shows it.

```java
@Test
void checkoutDoesNotDoAnNPlusOneQueryAndCallsPaymentOnce() {
    String traceId = TraceIds.newTraceId();                                   // 32 hex characters
    String traceparent = "00-" + traceId + "-" + TraceIds.newSpanId() + "-01";  // 01 = sampled

    given().header("traceparent", traceparent).body(orderWithItems(20))
           .post("/checkout").then().statusCode(201);

    Trace trace = traces.awaitTrace(traceId, Duration.ofSeconds(15));          // poll the tracing backend

    assertThat(trace.spans()).noneMatch(Span::hasError);
    assertThat(trace.spansWhere(s -> "postgresql".equals(s.attr("db.system.name")))).hasSizeLessThan(8);   // not 20+ queries
    assertThat(trace.spansNamed("POST /payments/authorize")).hasSize(1);       // exactly one payment call
    assertThat(trace.span("POST /payments/authorize").durationMs()).isLessThan(800);
}
```

What trace assertions can verify:
- **The call graph:** the right services were called, in the right order, the right number of times (no duplicate payment call, no call to a service that should be skipped).
- **N+1 queries and chatty calls:** the number of database or HTTP child spans.
- **Retries and timeouts:** how many attempts, with what delays, and that a failed dependency did not cascade.
- **Cross-service flows** that produce no single response: asynchronous processing, events published and consumed.
- **Propagation itself:** a test that sends a trace id and expects the same id downstream catches a service that drops the header.

Tools such as **Tracetest** run this style of test with assertions on spans written declaratively; a small helper that queries the Jaeger or Tempo HTTP API, as above, works too. Keep these assertions on **structure and counts**, and use generous thresholds for timings, since shared environments are noisy.

### 4.3 Log assertions

Test that important failures are **logged correctly**, because that is what people will search at 3 am:

```java
@Test
void pspFailureIsLoggedOnceWithContextAndNoCardData() {
    ListAppender<ILoggingEvent> appender = LogCapture.attach("com.acme.payments");

    pspStub.returnsServerError();                       // a real fault; a declined card is a normal outcome, not an ERROR
    paymentService.authorize(validOrder());             // returns a "failed" result, does not throw

    List<ILoggingEvent> errors = appender.list.stream().filter(e -> e.getLevel() == Level.ERROR).toList();
    assertThat(errors).hasSize(1);                                              // logged once, not at every layer
    assertThat(errors.get(0).getMDCPropertyMap()).containsKeys("trace_id", "order_id");
    assertThat(errors.get(0).getFormattedMessage()).doesNotContainPattern("\\d{13,19}");   // no card number
}
```

### 4.4 Metric assertions

```java
@Test
void creatingAnOrderIncrementsTheBusinessMetric() {
    Counter created = meterRegistry.counter("orders.created", "channel", "web");
    double before = created.count();

    createOrderViaApi();

    assertThat(created.count()).isEqualTo(before + 1);
}
```

At integration level, scrape the metrics endpoint (for example `/actuator/prometheus`) after a scenario and assert that the expected series moved: request counts, error counters on a forced failure, and business counters such as orders created or payments declined. **A feature that emits no metric is invisible in production**, so "emits the right signal" belongs in the definition of done.

### 4.5 Observability as a test oracle for hard-to-assert systems

For asynchronous and event-driven flows, wait for the **signal** and not a fixed sleep: poll for a span, a log line or a metric that says the work completed, with a timeout. This replaces `Thread.sleep` and makes the test both faster and more reliable.

---

## 5. Testing Alerts, Dashboards and the Telemetry Itself

An alert that has never fired is an **untested** alert. Observability needs the same discipline as any other feature.

### 5.1 Unit-test alert rules

Prometheus's `promtool test rules` runs alert rules against synthetic time series.

```yaml
# alerts.yml
groups:
  - name: checkout
    rules:
      - alert: CheckoutHighErrorRate
        expr: |
          sum(rate(http_requests_total{job="checkout",code=~"5.."}[5m]))
            / sum(rate(http_requests_total{job="checkout"}[5m])) > 0.05
        for: 5m
        labels: { severity: page }
        annotations:
          runbook: https://runbooks.example.com/checkout-errors
```

```yaml
# alerts_test.yml
rule_files: [alerts.yml]
evaluation_interval: 1m
tests:
  - interval: 1m
    input_series:
      - series: 'http_requests_total{job="checkout",code="500"}'
        values: '0+60x10'                       # 60 errors per minute
      - series: 'http_requests_total{job="checkout",code="200"}'
        values: '0+40x10'                       # 40 successes per minute
    alert_rule_test:
      - eval_time: 10m
        alertname: CheckoutHighErrorRate
        exp_alerts:
          - exp_labels: { severity: page }
            exp_annotations:                     # compared too: leaving them out fails the test
              runbook: https://runbooks.example.com/checkout-errors
      - eval_time: 1m                            # too early: the 'for' period has not elapsed
        alertname: CheckoutHighErrorRate
        exp_alerts: []
  - interval: 1m                                 # negative case: 1% errors must not alert
    input_series:
      - series: 'http_requests_total{job="checkout",code="500"}'
        values: '0+1x10'
      - series: 'http_requests_total{job="checkout",code="200"}'
        values: '0+99x10'
    alert_rule_test:
      - eval_time: 10m
        alertname: CheckoutHighErrorRate
        exp_alerts: []
```

Run it in CI with `promtool test rules alerts_test.yml`. The second test is the **negative case**: healthy traffic must not alert.

### 5.2 Drill the whole alert path

Unit tests prove the rule; a **drill** proves the chain: the signal is emitted, the rule fires, the alert routes to the right channel and person, the **runbook link works**, and someone can act on it. In a pre-production environment, force the failure (a stopped dependency, an injected error rate, a synthetic failing check) and measure **time to detect** and **time to acknowledge**. Add a **dead-man's switch**, an alert that must always fire, so a broken alerting pipeline itself raises an alarm.

### 5.3 Check dashboards and telemetry quality

- **Dashboards as code** (Grafana JSON or Terraform) can be validated in CI: they load, queries parse, referenced metrics exist.
- **A telemetry checklist** for every service (automate what you can):
  - every inbound request has a trace id, and the id is forwarded on every outbound call;
  - logs carry the trace id and span id;
  - errors are logged once, with context and no personal data;
  - RED metrics exist per route, with a bounded set of labels;
  - **sampling keeps errors and slow traces**;
  - clocks are synchronized, so spans and logs line up;
  - retention and cost are known.
- **Cardinality guard:** a test or a CI check that fails when a metric gets a high-cardinality label (an id or an unbounded value).
- **Redaction tests:** run requests that contain fake secrets and personal data, then search logs and spans for them.

---

## 6. Observing the Test Pipeline

The test system is a production system for developers. Measure it like one.

| Signal | Why |
|---|---|
| Test duration, queue time and pipeline time to feedback (p50, p90) | Slow feedback is the main cost of CI |
| **Flake rate** per test and per suite, retries used | Decides whether anyone trusts the result |
| Failure categories (product bug, test bug, environment, data) | Shows where effort should go |
| Agent and Grid utilization, queue length, session start time | Capacity and leaks (see [Automation Reference 3.9](SDET_Automation_Reference.md#39-operating-grids-and-device-farms)) |
| Time to repair a red `main` | A team health signal |
| Cost per run | The business case for optimization |

**How:** emit one **span per test** (and one trace per pipeline run) with attributes such as suite, test name, result, retry count, environment, commit and branch, or push the same data as metrics to a results store (for example ReportPortal, a time-series database or a warehouse table). A dashboard then shows the slowest tests, the flakiest tests, and trends; **deployment markers** on the charts show whether a release changed the picture.

**Link the test to the application's telemetry:** when a test fails, query the logs and traces for its test id or trace id and attach them to the report. A tester can then see *why* the application failed without reproducing it, which is the biggest single saving in failure analysis (see the workflow in [Automation Reference 7.9](SDET_Automation_Reference.md#79-failure-analysis-workflow)).

---

## 7. SLOs, Error Budgets and Alerting

- **SLI:** a measurement of user-visible behaviour, as a ratio of good events to all events (for example successful checkouts, or requests faster than 500 ms).
- **SLO:** the target for the SLI over a window (99.9 percent over 30 days).
- **Error budget:** the allowed failure, 1 minus the SLO. At 99.9 percent over 30 days that is **43.2 minutes** of full unavailability (30 × 24 × 60 × 0.001); at 99.5 percent about 3.6 hours; at 99.99 percent about 4.3 minutes. When the budget is spent, risky releases pause in favour of reliability work.
- **Pick SLIs users feel:** checkout success rate, search latency at p95, and freshness of data; not CPU usage. Measure them as close to the user as practical (load balancer, or real-user monitoring), and add synthetic journeys for traffic-free periods.

**Burn-rate alerting.** The **burn rate** is how fast the budget is being consumed relative to plan (1 means exactly on budget). Alert on fast and slow burns, each with a long and a short window so the alert fires quickly and also clears quickly:

| Alert | Burn rate | Windows | Budget consumed | Action |
|---|---|---|---|---|
| Page | 14.4 | 1 hour and 5 minutes | 2% in 1 hour | Wake someone |
| Page | 6 | 6 hours and 30 minutes | 5% in 6 hours | Wake someone |
| Ticket | 1 | 3 days and 6 hours | 10% in 3 days | Fix in working hours |

```promql
# Page: error ratio above 14.4 x the allowed 0.1%, over both 1h and 5m
(
  sum(rate(http_requests_total{job="checkout",code=~"5.."}[1h])) / sum(rate(http_requests_total{job="checkout"}[1h])) > (14.4 * 0.001)
)
and
(
  sum(rate(http_requests_total{job="checkout",code=~"5.."}[5m])) / sum(rate(http_requests_total{job="checkout"}[5m])) > (14.4 * 0.001)
)
```

**Alert quality**
- **Alert on symptoms** (users are failing), not on every cause (a CPU spike). Causes go to dashboards.
- Every page must be **actionable** and have a **runbook**; an alert nobody acts on is deleted or fixed.
- Track **precision** (how many alerts were real) and **time to detect**. Alert fatigue is a defect.
- **The SDET's role:** help define the SLIs, write the synthetic journeys, define canary criteria (promote or roll back on error ratio and p95 against the baseline, split by version), test the alerts, and turn each incident into a regression test at the cheapest level that would have caught it. See [Framework Design 9](SDET_Framework_Design.md#9-shift-right-testing-in-production).

---

## 8. Debugging with Telemetry

A repeatable path from symptom to cause:

1. **Start from the symptom** in user terms: which SLI moved, since when, for whom (region, tenant, version, device).
2. **Check recent changes:** deployments, flag flips, config and dependency changes (markers on the charts).
3. **Narrow with RED per service:** which service has the error or latency increase? Compare with the baseline and the previous release.
4. **Open a representative trace** (a slow or failed one, found by filtering on the symptom). Find the span where time goes or the error starts.
5. **Read the logs for that trace id** at the failing span.
6. **Form a hypothesis, check it with data**, and confirm by reproducing it in a test.
7. **Write the regression test** and add the missing signal (log, metric or attribute) that would have shown the cause sooner.

Patterns visible in traces:

| Pattern in the trace | Likely cause |
|---|---|
| Many identical sibling database spans | N+1 query |
| A long span with gaps and then retries | Timeout and retry; check retry budget and back-off |
| A fan-out of calls followed by one slow one | Latency set by the slowest dependency; add timeouts or hedging |
| Time between spans with no child span | Queueing, a lock or garbage collection in the caller |
| Spans that stop at a service boundary | Trace header not propagated |
| Cache span missing before a database span | Cache miss or a bypassed cache |

**Flaky tests:** correlate the failing runs with telemetry from the same window. A flake that only happens when a dependency's p99 spikes, or when the Grid queue is long, or when a node is out of memory, is an **environment signal** and not a test bug, and the right fix is different (see [Automation Reference 1.7](SDET_Automation_Reference.md#17-flaky-tests) and [7.9](SDET_Automation_Reference.md#79-failure-analysis-workflow)).

---

## 9. Domain Examples: What to Watch

| Domain | Signals and SLIs worth having |
|---|---|
| **Travel** ([guide](SDET_Domain_Travel.md)) | Search latency and cache hit rate; **per-supplier** error rate and latency; price-change rate between search and book; booking success rate; ticketing failures and PNRs left without a ticket |
| **Payments** ([guide](SDET_Domain_Fintech.md)) | Authorization success rate by PSP and issuer; webhook lag and duplicate or out-of-order counts; refund latency; a **duplicate-charge detector**; reconciliation mismatches |
| **Banking** ([guide](SDET_Domain_Banking.md)) | Batch duration against its window; records processed versus expected; reconciliation breaks; payment cut-off misses |
| **E-commerce** ([guide](SDET_Domain_Ecommerce.md)) | Checkout conversion and success; payment decline reasons; stock-sync lag and oversold orders; search zero-result rate; cache hit rate during peaks |
| **Telecom** ([guide](SDET_Domain_Telecom.md)) | CDR lag and rejects; mediation backlog; rating errors; online charging latency; order fallout rate |
| **Healthcare** ([guide](SDET_Domain_Healthcare.md)) | HL7 or FHIR message backlog and rejects; critical-result delivery time; failed logins and break-the-glass counts |
| **Insurance** ([guide](SDET_Domain_Insurance.md)) | Quote and bind success; straight-through processing rate; rating errors per product and state; document-generation failures |
| **Logistics** ([guide](SDET_Domain_Logistics.md)) | Event lag and out-of-order rate; inventory accuracy variance; ETA error; exception rate |
| **SaaS** ([guide](SDET_Domain_SaaS.md)) | **Per-tenant** error rate and latency (noisy neighbours); usage-metering lag; SSO failure rate |
| **Gaming and media** ([guide](SDET_Domain_Gaming_Media.md)) | Server tick time, matchmaking wait, crash-free sessions; playback start time and rebuffering ratio |
| **Government** ([guide](SDET_Domain_Government.md)) | Journey completion rate; accessibility regressions; decision-time (SLA) breaches; queue depth at deadlines; batch success and reconciliation gaps |
| **Automotive and IoT** ([guide](SDET_Domain_Automotive_IoT.md)) | Fleet connectivity rate; update success and rollback rates; message lag and duplicate rate; watchdog-reset and crash rate; reconnect rate after an outage |

---

## 10. Interview Questions with Answers

### 10.1 What is the difference between monitoring and observability?
**Answer:** Monitoring watches for failures you predicted: a dashboard and an alert per known problem. Observability is being able to ask new questions of a running system from the telemetry it emits (logs, metrics, traces), without deploying new code. In distributed systems most incidents are new, so I need both: monitoring and SLO alerts to detect, and rich, correlated telemetry to explain.

### 10.2 Explain logs, metrics and traces, and when you would use each.
**Answer:** Metrics are aggregated numbers over time; they are cheap and good for trends, alerting and SLOs but cannot say which request failed. Traces follow one request across services as spans with timings; they show where time went and which dependency failed. Logs are detailed event records, best for the specifics inside one component, found through the trace id. A typical investigation goes metric (something is wrong), trace (where), log (why).

### 10.3 How can an SDET use traces inside automated tests?
**Answer:** The test sends a `traceparent` it controls, then fetches that trace from the tracing backend and asserts on structure: the right services were called in the right order, one payment call and not two, no error spans, a bounded number of database spans (no N+1), and that the trace id propagated downstream. This catches defects that a correct response hides. I keep the assertions on structure and counts and use generous timing limits, since shared environments are noisy. On failure the report links to the trace.

### 10.4 A test fails intermittently in CI. How would you use telemetry to find the cause?
**Answer:** I link each test to its telemetry with a test id or trace id, then compare failing and passing runs. I look at the trace for the failing run (a slow or erroring dependency, a retry), the application logs for that id, and environment signals from the same window: Grid queue length, node memory, dependency p99, a deployment or flag change. If failures correlate with a slow dependency or a loaded agent it is an environment problem, and the fix is capacity, readiness checks or isolation. If the trace shows a race in the application, it is a product bug. Either way I record the category and add the missing signal.

### 10.5 What is OpenTelemetry, and why use it?
**Answer:** It is the vendor-neutral standard for producing and shipping traces, metrics and logs: an API and SDK, automatic and manual instrumentation, the OTLP protocol, a Collector, and semantic conventions. I instrument once and choose or change the backend later without touching application code. The Collector keeps processing such as batching, filtering and tail sampling outside the services. For testing it means every service emits traces in the same format, so test helpers can query them.

### 10.6 What is trace context propagation, and what breaks when it is missing?
**Answer:** Each service passes the W3C `traceparent` header (trace id, parent span id, flags) on its outgoing calls, and creates child spans under it, so one request becomes one trace. If a service drops the header, or a message queue hop does not carry it, the trace splits: you see two partial traces and lose the end-to-end picture. I test it directly: send a known trace id and assert it appears in the downstream spans and logs.

### 10.7 What is a good SLI and SLO for a checkout flow, and what is the SDET's role?
**Answer:** The SLI is the ratio of successful checkouts to attempts, measured near the user, plus a latency SLI such as the share of checkout requests under 800 ms. The SLO might be 99.9 percent over 30 days, which is 43.2 minutes of error budget. The SDET helps choose SLIs that reflect user experience, builds synthetic journeys that exercise them when traffic is low, defines the canary criteria, tests the alerts, and turns incidents into regression tests. When the budget is spent, risky releases pause.

### 10.8 What is burn-rate alerting?
**Answer:** The burn rate is how fast the error budget is being used compared with plan; 1 means on budget exactly. I alert on a fast burn (for example 14.4 over 1 hour and 5 minutes, which uses 2 percent of a 30-day budget in an hour) to page someone, a slower burn (6 over 6 hours and 30 minutes) to page, and a slow one (1 over 3 days) to raise a ticket. Using a long and a short window means the alert fires quickly and also clears soon after the problem ends. It alerts on user-visible impact and not on every internal blip.

### 10.9 How do you test an alert?
**Answer:** At three levels. First, unit-test the rule with synthetic time series (`promtool test rules`), including the negative case where healthy traffic must not alert and the `for` period. Second, drill the whole path in a pre-production environment: force the failure, confirm the signal is emitted, the alert fires, it routes to the right person, the runbook link works, and measure time to detect and acknowledge. Third, run a dead-man's switch so a broken alerting pipeline is itself noticed. An alert that has never fired is untested.

### 10.10 What is metric cardinality, and why does it matter?
**Answer:** It is the number of distinct label combinations of a metric. A label such as `user_id`, a request id or a URL with an id in it creates millions of time series, which makes queries slow and the monitoring bill huge, and can take the metrics backend down. Keep labels to a small, bounded set (route template, status class, region, version), and put high-cardinality identifiers on spans and logs instead. I add a CI check that fails when a new metric has an unbounded label.

### 10.11 How do you keep telemetry from leaking sensitive data?
**Answer:** Redact at the source: do not log tokens, card numbers or personal and health data, and use allow-lists of fields for logs and span attributes. Add a redaction step in the Collector as a second line of defence. Test it by sending requests that contain fake secrets and personal data and then searching logs, traces and metrics for them. Limit who can read production telemetry, set retention, and treat the telemetry store as a regulated system in domains such as payments and healthcare.

### 10.12 What should you observe about the test pipeline itself?
**Answer:** Time to feedback, queue time, flake rate per test, failure categories (product, test, environment, data), Grid and agent utilization, time to repair a red `main`, and cost per run. I emit a span per test and a trace per pipeline run, or push results to a store, and show dashboards of the slowest and flakiest tests with deployment markers. When a test fails, the report links to the application's trace and logs for that run, which turns most failure analysis from re-running into reading.

### 10.13 How would you decide what to monitor for a new feature before it ships?
**Answer:** From the user journey and the risks. I define the SLI for the feature (for example, the success rate and latency of the new step), ensure the code emits the metrics, spans and structured logs needed to compute and debug it, and add a business metric (the feature is actually used). I add a synthetic check for the journey, canary criteria for the rollout, an alert tied to the SLO with a runbook, and a dashboard. "Emits the right signals, with an alert and a runbook" is part of the definition of done, and I test that it works before release.

### Practice prompts (answer aloud)
1. A checkout page is slow for a third of users since Tuesday. Walk through your investigation using metrics, traces and logs.
2. Design the observability for a payment webhook pipeline: which signals, which SLIs, which alerts.
3. Write the assertions for a trace-based test that verifies a booking creates exactly one supplier call and no error spans.
4. Your team has 200 alerts and ignores most. How do you fix it?
5. How would you add per-tenant observability to a multi-tenant SaaS without exploding metric cardinality?
