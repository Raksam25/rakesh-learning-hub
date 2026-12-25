# Learning Hub

Long-form engineering notes I keep for my own reference and interview prep —
Java, SDET practice, and AI-assisted development tooling. Everything here is
plain Markdown, written to be read on GitHub: no build, no dependencies,
nothing to install.

Roughly 34,700 lines across 38 documents, each with its own table of
contents.

**Read it as a website:** https://raksam25.github.io/rakesh-learning-hub/ —
same content, with a sidebar and full-text search. See
[Publishing this as a website](#publishing-this-as-a-website) below for how
it's set up.

## Start here

**Learning or revising Java?** Read `Java_Complete_Reference.md` for the
concepts (`Java_Design_Patterns.md` and `Spring_Boot_Reference.md` cover those
topics), then drill with `Java_DSA_Practice_Questions.md`.

**Preparing for an SDET interview?** `SDET_Testing_Fundamentals.md` for test
design and defects, `SDET_Java_Reference.md` for the material that actually
comes up in test-automation roles, then
`SDET_Interview_Questions.md` to rehearse answering it out loud.
For tool depth, see `Selenium_Complete_Guide.md` and
`Playwright_Complete_Guide.md`.

**Preparing for a domain-specific round (travel, payments, banking, and so on)?** Start at `SDET_Domain_Playbook.md`, then open the guide for the domain.

**Picking up Claude Code or MCP?** `Claude_Code_Guide.md` first, then
`Agent_Skills_And_Subagents_Guide.md` and `MCP_Guide.md`.

**Using AI for test design, Jira and automation?** `SDET_AI_Assisted_QA.md`.

**Testing AI products, or preparing for an AI QE role?** `SDET_AI_Testing.md`.

## Contents

### Java

The Java and SDET documents overlap on topics but differ in what they're *for* —
pick by the job you're doing, not the subject:

| File | What it's for | Size |
|---|---|---|
| [`Java_Complete_Reference.md`](Java_Complete_Reference.md) | **Learn / revise the concept.** Prose explanations with worked code: JVM memory model, OOP, collections, concurrency, Java 8–21 features (including virtual threads), `java.time`, file I/O, the HTTP client and memory-leak basics, plus cheat-sheet tables. | 1.9k lines, 5 sections |
| [`Java_Design_Patterns.md`](Java_Design_Patterns.md) | **Design patterns in Java.** 18 creational, behavioural and structural patterns and the SOLID principles with worked code and guidance on when to use each, short notes on the other five, plus a summary table. | 996 lines, 2 sections |
| [`Spring_Boot_Reference.md`](Spring_Boot_Reference.md) | **Spring Boot and microservices.** IoC and dependency injection, auto-configuration, REST, Data JPA, transactions, JWT security, microservices, DTOs and pagination, locking, Flyway, caching, scheduling, Actuator, Kafka and testing, plus an annotations quick reference. | 1.1k lines, 2 sections |
| [`Java_DSA_Practice_Questions.md`](Java_DSA_Practice_Questions.md) | **Drill problem-solving.** ~620 practice problems grouped by topic, from loops and digit manipulation to trees, graphs and DP, each with constraints, a worked example and a "key pointer" where there's a non-obvious trick. Ends with reusable solution templates. | 2.6k lines, 21 topics |
| [`Java_Concept_Questions.md`](Java_Concept_Questions.md) | **Drill the concepts.** Question-style practice on the JVM, exceptions, design patterns, Spring Boot, OOP, collections and concurrency, plus brain teasers (split out of the DSA bank). | 855 lines, 8 topics |
| [`SDET_Testing_Fundamentals.md`](SDET_Testing_Fundamentals.md) | **Testing basics.** Vocabulary, principles, STLC, levels and types, equivalence partitioning, boundaries, decision tables, state transitions, pairwise, test cases, exploratory testing, defect life cycle, severity vs priority, traceability and answers. | 286 lines, 10 sections |
| [`SDET_Java_Reference.md`](SDET_Java_Reference.md) | **Apply Java to test automation.** The same language features framed around testing: POM encapsulation, `ThreadLocal` for parallel safety, collections for test data, design patterns in frameworks, Spring Boot for API tests, plus modern Java 17/21, JUnit 5, Mockito, AssertJ, build tools and logging. | 1.9k lines, 15 sections |
| [`Selenium_Complete_Guide.md`](Selenium_Complete_Guide.md) | **Selenium (Java) in depth.** Day-to-day calls and what each one sends, waits, BiDi, event listeners, Grid 4, Page Factory, moving from Selenium 3, a JUnit 5 example, and high-level and low-level design diagrams. | 1.6k lines, 24 sections |
| [`Playwright_Complete_Guide.md`](Playwright_Complete_Guide.md) | **Playwright (TypeScript) in depth.** Day-to-day calls, locators, waits and assertions, network and API, the test runner, configuration and CI, debugging, AI tooling, an end-to-end example, and high-level and low-level design diagrams. | 1.8k lines, 25 sections |
| [`SDET_Automation_Reference.md`](SDET_Automation_Reference.md) | **Tool-level automation.** Selenium (Java) and Playwright (TypeScript); Grid, cloud and mobile testing (Appium in depth, device farms, model answers); REST Assured API testing; SQL/database testing; BDD (Cucumber); CI/CD with Docker, Testcontainers and model answers; JMeter performance testing; AI/LLM in testing; and event-driven (Kafka), GraphQL, gRPC and WebSocket testing. Maps the Selenium, SQL, API, BDD, JMeter, CI/CD and AI interview questions to sections. | 3.2k lines, 10 sections |
| [`SDET_Framework_Design.md`](SDET_Framework_Design.md) | **Lead SDET / architect level.** Test strategy (levels, risk-based testing, gates), test data, Testcontainers, observability, test code quality, microservices and Pact contract testing, test environments and test data at scale, shift-right (flags, canary, synthetic monitoring, chaos), multi-team framework architecture (layering, shared libraries, extension points, governance), test impact analysis, mutation testing and flaky-test management. | 858 lines, 10 sections |
| [`SDET_NonFunctional_Testing.md`](SDET_NonFunctional_Testing.md) | **Beyond functional.** Testable non-functional requirements, a security summary, accessibility (WCAG, axe), visual regression, performance with k6/Gatling/Locust, other quality attributes, a pipeline placement table, and resilience, localization and data-migration testing in depth. | 406 lines, 8 sections |
| [`SDET_Security_Testing.md`](SDET_Security_Testing.md) | **Security testing for SDETs.** OWASP lists, threat modeling, access control, sign-in and tokens, OAuth, injection, XSS, SSRF, uploads, business abuse, proxy sessions, scanners with real results, CI, GraphQL, cloud, mobile, triage and answers. Includes a practice app with 24 switchable flaws and a test for each. | 1.4k lines, 23 sections |
| [`SDET_Observability.md`](SDET_Observability.md) | **Observability for SDETs.** Logs, metrics and traces, OpenTelemetry, trace-based and log and metric assertions in tests, testing alerts with promtool, observing the test pipeline, SLOs and burn-rate alerting, debugging with telemetry, and domain signals. Answers included. | 464 lines, 10 sections |
| [`SDET_Quality_Leadership.md`](SDET_Quality_Leadership.md) | **Lead / architect / principal leadership.** Role scope, quality metrics (DORA, escape rate, flake rate, mutation score), tool selection and build vs buy, maturity model and roadmap, team models, mentoring and hiring, stakeholder communication, test debt and migrations, 20 model answers to leadership questions, and OKRs, budget, career ladders, vendor management and compliance evidence. | 657 lines, 10 sections |
| [`JavaScript_Reference.md`](JavaScript_Reference.md) | **JavaScript for SDETs.** Scope, `this`, closures, prototypes, async/await and the event loop, JavaScript in Selenium/Playwright/Cypress, Node.js for SDETs, concurrency patterns, and TypeScript basics. | 496 lines, 10 sections |
| [`TypeScript_Reference.md`](TypeScript_Reference.md) | **TypeScript for SDETs.** Types for test code, tsconfig and lint setup, Playwright config (projects, environments), typed fixtures and page objects, Zod/OpenAPI contracts, reliable waiting, network control, visual/accessibility/clock, `fast-check`, CI sharding and report merging, and a lead-level framework design. | 545 lines, 13 sections |
| [`Python_Reference.md`](Python_Reference.md) | **Python for SDETs.** Fundamentals that cause test bugs, decorators and context managers, generators, dataclasses and `Protocol`, typing and pydantic, exceptions, GIL/threads/asyncio, packaging, pytest hooks and plugins, retry/polling/time control, and a lead-level framework design. | 506 lines, 12 sections |
| [`SDET_Python_Reference.md`](SDET_Python_Reference.md) | **Python and TypeScript working examples** (language background: [Python](Python_Reference.md), [TypeScript](TypeScript_Reference.md)). The Java-to-Python-to-TypeScript tool map, pytest (fixtures, parametrize, xdist), API and UI tests, mocking and containers, Hypothesis, domain examples (money, state machines, idempotency) and CI. Answers included. | 776 lines, 11 sections |
| [`SDET_Interview_Questions.md`](SDET_Interview_Questions.md) | **Rehearse the interview.** ~700 questions sorted Easy → Hard → Hardest across Java (incl. modern Java, JUnit 5, Mockito), Python, TypeScript, Kafka/GraphQL/gRPC testing, resilience and migration, Selenium, Playwright, REST Assured, SQL, BDD, JMeter, CI/CD, test strategy, contract testing, non-functional testing, leadership and framework design. Mostly unanswered on purpose: every group opens with a **Study from** line linking to the section that answers it, and the file closes with worked framework-design scenarios. | 1.5k lines, 3 tiers, 69 groups |

### Domain testing

How to test inside a specific industry. Each guide has the same shape, so they can be read in any order; the playbook is the index.

| File | Contents | Size |
|---|---|---|
| [`SDET_Domain_Playbook.md`](SDET_Domain_Playbook.md) | **Start here for domains.** The method for approaching an unfamiliar domain, the index of the guides below, the cross-domain comparison and general domain questions. | 122 lines, 5 sections |
| [`SDET_Domain_Travel.md`](SDET_Domain_Travel.md) | Travel and booking: GDS/NDC, the PNR lifecycle, fare rules, refunds and exchanges, supplier testing, state machines. Vocabulary, lifecycle, risks, scenarios, strategy, Java examples, a case study with Mermaid diagrams, answers. | 377 lines, 9 sections |
| [`SDET_Domain_Fintech.md`](SDET_Domain_Fintech.md) | Payments: auth, capture and refund, idempotency keys, webhooks, money correctness, PCI, reconciliation. Vocabulary, lifecycle, risks, scenarios, strategy, Java examples, a case study with Mermaid diagrams, answers. | 349 lines, 9 sections |
| [`SDET_Domain_Banking.md`](SDET_Domain_Banking.md) | Banking: ledger conservation, interest and day-count, batch and end-of-day, ISO 20022, KYC/AML, migration. Vocabulary, lifecycle, risks, scenarios, strategy, Java examples, a case study with Mermaid diagrams, answers. | 329 lines, 9 sections |
| [`SDET_Domain_Ecommerce.md`](SDET_Domain_Ecommerce.md) | E-commerce: promotions, inventory and overselling, checkout, returns, search relevance, peak load. Vocabulary, lifecycle, risks, scenarios, strategy, Java examples, a case study with Mermaid diagrams, answers. | 346 lines, 9 sections |
| [`SDET_Domain_Telecom.md`](SDET_Domain_Telecom.md) | Telecom: rating and billing, mediation and CDRs, order-to-activate, real-time charging, revenue assurance. Vocabulary, lifecycle, risks, scenarios, strategy, Java examples, a case study with Mermaid diagrams, answers. | 358 lines, 9 sections |
| [`SDET_Domain_Healthcare.md`](SDET_Domain_Healthcare.md) | Healthcare: patient safety, HL7/FHIR, patient matching, privacy and audit, regulated validation. Vocabulary, lifecycle, risks, scenarios, strategy, Java examples, a case study with Mermaid diagrams, answers. | 340 lines, 9 sections |
| [`SDET_Domain_Insurance.md`](SDET_Domain_Insurance.md) | Insurance: rating and rate versions, policy lifecycle, claims as of date of loss, cancellation refunds, migration. Vocabulary, lifecycle, risks, scenarios, strategy, Java examples, a case study with Mermaid diagrams, answers. | 361 lines, 9 sections |
| [`SDET_Domain_Logistics.md`](SDET_Domain_Logistics.md) | Logistics: inventory conservation, tracking events, EDI, route optimizer property tests, devices and labels. Vocabulary, lifecycle, risks, scenarios, strategy, Java examples, a case study with Mermaid diagrams, answers. | 317 lines, 9 sections |
| [`SDET_Domain_SaaS.md`](SDET_Domain_SaaS.md) | SaaS and B2B: tenant isolation, SSO and SCIM, entitlements and metering, migrations, data lifecycle. Vocabulary, lifecycle, risks, scenarios, strategy, Java examples, a case study with Mermaid diagrams, answers. | 349 lines, 9 sections |
| [`SDET_Domain_Gaming_Media.md`](SDET_Domain_Gaming_Media.md) | Gaming and media: netcode and anti-cheat, virtual economy, IAP, device performance, streaming QoE and DRM. Vocabulary, lifecycle, risks, scenarios, strategy, Java examples, a case study with Mermaid diagrams, answers. | 371 lines, 9 sections |
| [`SDET_Domain_Government.md`](SDET_Domain_Government.md) | Government and public sector: eligibility rules with effective dates, accessibility, citizen identity, legacy batch, deadline peaks, audit. Vocabulary, lifecycle, risks, scenarios, strategy, examples, a case study with Mermaid diagrams, answers. | 353 lines, 9 sections |
| [`SDET_Domain_Automotive_IoT.md`](SDET_Domain_Automotive_IoT.md) | Automotive, IoT and embedded: MIL/SIL/HIL, safety evidence, over-the-air updates, connectivity, fleet simulation, device security. Vocabulary, lifecycle, risks, scenarios, strategy, examples, a case study with Mermaid diagrams, answers. | 362 lines, 9 sections |

### AI-assisted development

| File | Contents | Size |
|---|---|---|
| [`Claude_Code_Guide.md`](Claude_Code_Guide.md) | Install and auth through daily workflows, permission modes, context management, CLAUDE.md, settings, hooks, CI integration. | 1.7k lines, 5 parts |
| [`Agent_Skills_And_Subagents_Guide.md`](Agent_Skills_And_Subagents_Guide.md) | Writing Agent Skills (`SKILL.md` frontmatter, arguments, tool access, sharing, evaluation) and Subagents (scope, per-agent models, memory, hooks). | 1.4k lines, 2 parts |
| [`MCP_Guide.md`](MCP_Guide.md) | Model Context Protocol end to end: architecture, primitives, transports, lifecycle, building a Python server, security, debugging. | 797 lines, 17 sections |
| [`SDET_AI_Assisted_QA.md`](SDET_AI_Assisted_QA.md) | **Using AI in QA work, end to end.** Jira story to test plan, approval, generated Playwright and REST Assured tests, a gate that proves the tests catch defects, failure sorting, bug drafts and results back to Jira. A runnable project that needs no AI or Jira account, CI with separated secrets, daily prompts, limits, security, measures and answers. | 1.6k lines, 19 sections |
| [`SDET_AI_Testing.md`](SDET_AI_Testing.md) | **Testing AI products (AI QE / SDET).** Set up a test project that runs without an API key, then evaluation sets, pass-rate statistics, LLM judges, RAG, agents and tools, prompt injection and red teaming, classic ML models, CI gates, monitoring, tool choice with limits, and answers. | 1.1k lines, 19 sections |

## Sourcing

These are study notes, not original research, and they're written for me — so
they state things the way I want to remember them rather than the way a
specification does.

- The Java and DSA material comes from my own practice and revision, including
  problems I worked through on Scaler Academy's programming and DSA tracks.
  Every problem statement and explanation is my own restatement; no course
  material or official solution is reproduced. Answers are my derivations, not
  an answer key.
- The Claude Code, Agent Skills and MCP guides are written up from Anthropic
  Academy courses and the official documentation, both linked at the top of
  each file. Where they disagree with the current docs, the docs are right —
  these are a snapshot.

Corrections are welcome via an issue.

## Publishing this as a website

The site at the link above is built with [Docsify](https://docsify.js.org/):
no build step, no dependencies — GitHub serves these `.md` files as-is and
`index.html` renders them client-side, in the visitor's browser, from a CDN
script.

**Files involved:**

| File | Purpose |
|---|---|
| `index.html` | Docsify bootstrap: theme, search, copy-code, pagination, syntax highlighting, and a custom heading-anchor fix (see below). |
| `_sidebar.md` | The left-hand nav — grouped links to all 37 docs. |
| `.nojekyll` | Tells GitHub Pages not to run Jekyll over the repo, so files starting with `_` or `.` (like `_sidebar.md`) are served untouched. |
| `scripts/check_links.py` | Checks every internal link and in-page anchor, and that each document is in the sidebar. Run by the *Check links* GitHub Action on every push and pull request. |
| `scripts/readme_stats.py` | Refreshes the line and section counts in this README from the files on disk. |

**To publish (one-time setup):** Settings → Pages → Source: *Deploy from a
branch* → branch `main`, folder `/ (root)`. The site goes live at
`https://raksam25.github.io/rakesh-learning-hub/` within a minute or two, and
every push to `main` updates it automatically — no further steps.

**Why `index.html` overrides the heading renderer.** These files' own
in-page tables of contents use GitHub-style anchors (e.g. `## 1. What Are
Skills?` → `#1-what-are-skills`). Docsify's *default* anchor slugs disagree
with that in two ways that would silently break every numbered or
emoji-prefixed heading's link:

1. It prefixes a digit-leading slug with `_` (`1-what-are-skills` →
   `_1-what-are-skills`), to keep the id a valid CSS selector.
2. It keeps emoji where GitHub's own slugger strips them.

Rather than rewrite every anchor in every file (and lose GitHub's own
rendering of them), `index.html` overrides Docsify's heading renderer to
reproduce GitHub's slug algorithm exactly, so the existing links work
unchanged in both GitHub's file view and the published site. That in turn
exposed a real Docsify bug: its built-in scroll-to-anchor code calls
`document.querySelector('#' + id)`, which throws on any id starting with a
digit (not a valid CSS selector) and silently cancels the jump — which is
*why* Docsify's own default prefixes with `_` in the first place.
`index.html` works around this by patching `querySelector`/
`querySelectorAll` to CSS-escape a leading-digit id before it reaches the
browser's native implementation, instead of changing the ids themselves.

When this was first set up it was verified end-to-end in a real browser: all
107 in-page anchor links (then across 7 content pages) were clicked and
confirmed to scroll to their heading with zero console errors. It was
re-run on 2026-12-19 against all 31 pages: all 499 in-page links point to an
existing heading, all 60 Mermaid diagrams render, and there were no console
errors. The static check below now runs automatically; the browser check is
manual and worth repeating after any change to `index.html`.

## Keeping it consistent

```bash
python3 scripts/check_links.py      # broken links, missing anchors, docs missing from the sidebar
python3 scripts/readme_stats.py     # refresh the line and section counts in this README
```

`check_links.py` also runs in GitHub Actions (`.github/workflows/check-links.yml`)
on every push to `main` and every pull request, so a renamed heading can't
silently break a link. It needs only Python 3, no packages. After editing a
document, run `readme_stats.py` and commit the result; `readme_stats.py --check`
reports whether the README is out of date without changing it.
