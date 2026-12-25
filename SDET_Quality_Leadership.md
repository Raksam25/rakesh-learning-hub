# SDET Quality Leadership

*Last updated: 2026-12-25.*

> Lead SDET / Test Architect / Principal Test Engineer topics that are not tools: role scope, quality metrics, tool selection, maturity and roadmap, team models, people leadership, stakeholder communication, test debt and migrations, model answers to leadership interview questions, and planning (OKRs), budget, career ladders, vendor management and compliance evidence. Technical depth is in [SDET_Framework_Design.md](SDET_Framework_Design.md) and [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md).

## Table of Contents
1. [Role Scope: Lead, Architect, Principal](#1-role-scope-lead-architect-principal)
2. [Quality Metrics](#2-quality-metrics)
3. [Tool Selection and Build vs Buy](#3-tool-selection-and-build-vs-buy)
4. [Automation Maturity and Roadmap](#4-automation-maturity-and-roadmap)
5. [Organization Models](#5-organization-models)
6. [Leading People](#6-leading-people)
7. [Stakeholders and Release Readiness](#7-stakeholders-and-release-readiness)
8. [Test Debt, Migrations and the Business Case](#8-test-debt-migrations-and-the-business-case)
9. [Answers to Leadership Questions](#9-answers-to-leadership-questions)
10. [Planning, Budget, Career Growth, Vendors and Compliance](#10-planning-budget-career-growth-vendors-and-compliance)

---

## 1. Role Scope: Lead, Architect, Principal

Titles vary by company. The useful distinction is **scope of influence**, not a different skill list.

| | Senior SDET | Lead SDET | Test Architect | Principal Test Engineer |
|---|---|---|---|---|
| Scope | Own a feature area or suite | One team's quality outcomes and people | Test approach and platform across several teams | Quality direction across a department or company |
| Main output | Reliable tests and frameworks | Team delivery, standards, mentoring | Reference architecture, strategy, tooling decisions | Multi-year direction, hard cross-team problems, other leaders' growth |
| Decisions | How to test a feature | Team tools, priorities, PR gates | Which patterns and tools the organization standardizes on | Which problems are worth solving, and what to stop doing |
| Success looks like | Tests found real bugs and stay green | Team ships with confidence | Teams get faster by reusing the platform | Quality improves without the person being in every room |
| Typical evidence | Code, designs | Metrics, mentored people | RFCs and ADRs adopted by teams | Changes in organization-wide outcomes |

Principal-level answers should show **multiplying others** (platform, standards, coaching) rather than doing more work personally.

---

## 2. Quality Metrics

### 2.1 Principles

- Measure **outcomes** (are fewer defects reaching users, is feedback faster) more than **activity** (how many tests exist).
- **Goodhart's law:** when a measure becomes a target, it stops being a good measure. Coverage targets produce tests with no assertions, and "bugs found" targets produce trivial bug filing. Use several measures that balance each other.
- Every metric needs an **owner, a definition, a data source and a decision it informs**. If no decision changes, stop collecting it.
- Show **trends**, not single numbers.

### 2.2 Useful Metrics

| Metric | Definition | What it tells you |
|---|---|---|
| **Defect escape rate** | Defects found in production divided by all defects found in a period, per area | How much testing misses; the most important lagging measure |
| **Change failure rate** | Share of deployments that cause a failure needing a fix or rollback | Release quality (a DORA metric) |
| **Failed deployment recovery time** (formerly "time to restore service") | Time to recover from a deployment that fails and needs urgent intervention | How well detection and rollback work (a DORA metric) |
| **Deployment rework rate** | Share of deployments that are unplanned and triggered by a production incident | How much delivery capacity goes into repair (a DORA metric) |
| **Lead time for changes** and **deployment frequency** | Commit to production time, and how often you deploy | Whether quality practices slow or enable delivery (DORA metrics) |
| **Time to feedback** | Time from commit to test result developers see | Developer productivity; track per stage |
| **Flaky test rate** | Tests with differing results on the same code, divided by tests run (or share of runs failing then passing on rerun) | Trust in the suite |
| **Quarantine size and age** | Number of quarantined tests and how long they stay there | Whether flakiness is fixed or hidden |
| **Pipeline reliability** | Share of failed builds caused by environment, infrastructure or test problems rather than product defects | Platform health |
| **Escaped defect cause analysis** | For each escape: could a test at some level have caught it? | Points to the next test to write |
| **Mutation score** | Share of injected code mutations that tests detect | Whether tests actually assert behavior (tools: PIT for Java, Stryker for JavaScript and TypeScript) |
| **Coverage on changed code** | Line or branch coverage of the lines changed in a pull request | More useful than overall coverage, which a legacy codebase drags down |
| **Test maintenance cost** | Time spent fixing tests versus writing new ones | Whether the suite is a net asset |
| **Defect detection by level** | Where defects were first found (unit, API, UI, production) | Whether the pyramid is working |

DORA now lists **five** delivery metrics: change lead time, deployment frequency, failed deployment recovery time, change fail rate and deployment rework rate. It refines them over time, so check the current definitions before quoting benchmarks.

### 2.3 Metrics That Mislead

| Metric | Problem |
|---|---|
| Number of test cases | Says nothing about value; encourages duplicates |
| Percentage automated | Automating low-value tests raises it; ignores risk |
| Overall code coverage | Tests without assertions raise it; says nothing about what is checked |
| Bugs found per tester | Rewards quantity and conflicts with preventing bugs |
| Pass rate alone | A high pass rate with retries and quarantined tests hides problems |

### 2.4 A Simple Quality Dashboard

One page, reviewed on a regular cadence with engineering leadership:

1. Escape rate and change failure rate (trend by month).
2. Time to feedback per stage, and total pipeline time.
3. Flaky rate and quarantine age.
4. Top three escaped-defect causes and the actions taken.
5. Coverage of changed code and mutation score for critical services.
6. Open quality risks with owners and dates.

### 2.5 Common Interview Questions

- *How do you measure the effectiveness of testing?* Defect escape rate and change failure rate as outcomes, time to feedback and flake rate as health, and escape analysis to decide what to improve. I avoid test counts and automation percentage as goals.
- *Why is code coverage a poor goal and still useful?* It shows what is never executed, but not whether anything is verified. Use it to find untested code and combine it with mutation score or review of the assertions.
- *What do you do with a metric the team is gaming?* Look at why (pressure, bad incentive), change the metric or pair it with a counterbalancing one, and stop using it for individual performance.

---

## 3. Tool Selection and Build vs Buy

### 3.1 A Repeatable Process

1. **State the problem and constraints** (languages the team knows, systems to test, budget, security rules, scale, timeline).
2. **List options**, including "keep what we have" and "do nothing".
3. **Define weighted criteria** before looking at tools, so preference does not choose the criteria.
4. **Run a time-boxed proof of concept** on a real, hard scenario from your product (not the vendor demo), using the same 2–3 people who will maintain it.
5. **Compare total cost** (see 3.3), including the cost of leaving.
6. **Record the decision** in an architecture decision record (ADR) with the alternatives rejected and the review date.
7. **Pilot, then roll out** with training, migration support and a way to measure whether it worked.

### 3.2 A Weighted Decision Matrix

| Criterion | Weight | Option A | Option B | Option C |
|---|---|---|---|---|
| Fit with the team's languages and skills | 5 | 4 | 3 | 5 |
| Reliability (flakiness in the POC) | 5 | 4 | 5 | 3 |
| Speed and parallelism | 4 | 3 | 5 | 4 |
| CI and reporting integration | 4 | 4 | 4 | 3 |
| Ecosystem, community and maintenance health | 3 | 5 | 4 | 2 |
| Security and data-handling requirements | 4 | 5 | 3 | 3 |
| Total cost of ownership | 4 | 4 | 3 | 2 |

Score each option 1–5, multiply by the weight and sum. **The number supports the discussion; it does not replace judgment.** If the result surprises you, find out which criterion or weight drives it.

### 3.3 Total Cost of Ownership

Count: licenses or subscriptions, infrastructure (runners, grids, cloud devices), **training**, the time to build and migrate, **ongoing maintenance**, support, and **exit cost** if the tool or vendor fails. Open-source tools are free to license but not free to run: you pay in engineering time and infrastructure.

### 3.4 Build vs Buy

| Favors **buying** or adopting | Favors **building** |
|---|---|
| The problem is common (cloud browser grid, visual review, device farm) | The need is specific to your domain (a custom data generator, a company-specific reporting layer) |
| Time to value matters more than control | You need control, deep integration or unusual security handling |
| A vendor already runs it reliably at scale | Vendor pricing grows faster than your usage value |
| You lack the people to maintain it | You have the people and it differentiates you |

Warning signs: building a general-purpose tool that an open-source project already does well, and buying a tool to avoid fixing a process problem.

### 3.5 Example: Selenium or Playwright for a New Suite

A short worked outline, using material from this repository:
- **Constraints:** the team writes Java, the product is a modern web app, parallel CI speed matters.
- **Criteria:** language fit, auto-waiting and flakiness, parallel speed, debugging (trace viewer), browser coverage, grid and cloud needs, team skills, migration cost.
- **Evidence:** port a representative slice (see [Automation Reference 2.11](SDET_Automation_Reference.md#211-worked-example-seleniumtestng-framework-ported-to-playwright)), compare flake rate and run time, and compare the two in [2.2](SDET_Automation_Reference.md#22-selenium-vs-playwright-vs-cypress).
- **Decision:** depends on the measured result and the team's language. Playwright's Java bindings keep the language, while TypeScript has the most complete tooling. Record the alternatives and a review date.

### 3.6 Common Interview Questions

- *How do you choose a test automation tool?* Problem and constraints first, weighted criteria, a time-boxed proof of concept on a real scenario, total cost including exit, then a recorded decision and a pilot.
- *The team wants a tool you disagree with. What do you do?* Make the criteria explicit, run the same proof of concept on both, let the evidence decide, and commit to the outcome. If the choice is reversible and low-risk, let the team try it.
- *When would you build an internal tool?* When the need is specific to your domain, no tool fits, and you can maintain it. Otherwise adopt.

---

## 4. Automation Maturity and Roadmap

### 4.1 A Maturity Model You Can Use

Assess each dimension separately. Teams are rarely at one level everywhere.

| Dimension | Level 1: Ad hoc | Level 2: Repeatable | Level 3: Defined | Level 4: Measured | Level 5: Optimizing |
|---|---|---|---|---|---|
| Strategy | None written | Per-project plans | Documented strategy with risk-based levels | Strategy reviewed against escape data | Strategy adjusted continuously from production data |
| Automation | Manual, scripts by individuals | Some regression automated | Layered suites (unit, API, UI) in CI | Gated by reliable suites; flaky rate tracked | Self-service, parallel, fast feedback |
| Environments and data | Shared, manual | Some scripts | Reproducible environments | Ephemeral environments, managed data | Fully automated, cost-aware |
| Non-functional | Occasional | Before big releases | Automated checks in pipeline | Budgets and SLOs enforced | Production feedback closes the loop |
| Production feedback | None | Bug reports only | Monitoring and alerts | Canary and flags with automated analysis | Quality driven by SLOs and error budgets |
| People and ownership | QA team tests at the end | Shared tasks | Clear roles | Developers own unit and API tests | Whole-team quality, coaching culture |

Use it to **choose the next one or two improvements**, not to score the organization.

### 4.2 Building a Roadmap

1. **Assess** (4.1) and gather data: escape causes, pipeline time, flake rate, where engineers lose time.
2. **Choose a few outcomes** with measures ("PR feedback in 10 minutes, never over 15", "flake rate under 2%", "no payment escapes").
3. **Sequence by value and dependency**: fix flaky tests and pipeline speed before adding more tests; add contract tests before removing E2E tests.
4. **Show it as Now / Next / Later** with owners and the metric each item should move.
5. **Review every quarter** and drop items that stopped being useful.

### 4.3 The First 90 Days in a New Lead or Architect Role

| Period | Focus |
|---|---|
| Days 1–30 | **Listen and measure.** Meet developers, product and operations; read the suites and pipeline; collect flake rate, pipeline time and the last 10 escaped defects. Make no big changes yet. |
| Days 31–60 | **Fix the obvious and agree on direction.** Quarantine or fix the worst flaky tests, shorten the slowest stage, share a short findings document and a draft roadmap. |
| Days 61–90 | **Deliver visible wins and set standards.** Ship one or two measured improvements, publish test standards and an ADR for the key tooling decision, start mentoring and a regular quality review. |

### 4.4 Common Interview Questions

- *You join a team where 40% of tests are flaky. What do you do?* Stop the harm first (quarantine with an owner and a deadline so the gate becomes trustworthy), then find the causes by category (environment, data, waits, shared state), fix the highest-impact ones, add rules to prevent new ones, and report flake rate publicly.
- *How do you create a quality roadmap?* Assess with data, pick a few outcomes with measures, sequence by value and dependency, and review quarterly.

---

## 5. Organization Models

| Model | Description | Strengths | Weaknesses |
|---|---|---|---|
| **Central QA team** | A separate team tests what development hands over | Consistent standards, specialist skills | Handoffs, late feedback, "throw it over the wall" |
| **Embedded SDETs** | An SDET sits inside each product team | Fast feedback, deep product knowledge | Duplicate tooling, isolated people, uneven standards |
| **Platform / enablement team plus embedded** | A small team builds shared frameworks, environments and pipelines; embedded engineers use them | Reuse and consistency with local ownership | Platform can become a bottleneck or drift from users' needs |
| **Developers own quality** | Developers write and own all tests; a coach or architect sets practice | Fastest feedback, shared ownership | Needs strong testing skills and culture; risk of weak exploratory and non-functional testing |
| **Community of practice** | People from different teams meet to share patterns | Low cost, spreads knowledge | No authority; works best alongside one of the above |

Notes:
- There is **no universally correct QA-to-developer ratio**. Be careful with quoted numbers. The right level depends on risk, architecture, automation maturity and who owns tests.
- Trends favor **whole-team quality**: developers own unit and component tests, SDETs build capability (frameworks, environments, strategy) and coach, and testers focus on exploratory and risk analysis.
- Treat the platform as **a product with users**: a roadmap, a feedback channel, documentation, a support rota, and adoption metrics. A framework nobody chooses to use has failed.
- For a shared framework, set rules for **contribution and versioning**: semantic versions, a changelog, deprecation notices and a small review group, so teams can upgrade safely.

### 5.1 Common Interview Questions

- *Embedded or central testers?* A small platform team for shared capability plus embedded engineers for speed and product knowledge, with developers owning unit-level tests.
- *How do you get developers to write more tests?* Make it easy (fast, reliable tooling and templates), make it visible (changed-code coverage in the PR), make it part of "done", and coach through pairing and review rather than mandating a percentage.

---

## 6. Leading People

### 6.1 Mentoring and Growing SDETs

- Define what **good** looks like at each level (a short competency ladder: coding, design, debugging, communication, influence).
- Use **pairing and code review** as the main teaching tools: explain *why* in comments, and ask questions instead of only issuing fixes.
- Give **growing scope**: a flaky-test cleanup, then a small framework feature, then owning a design with a written proposal.
- Hold regular **one-to-ones** about goals and obstacles, not only status.
- **Delegate with context:** explain the outcome and constraints, agree check-ins, and let people choose the method.

### 6.2 Code Review Standards for Test Code

Test code is production code for the test platform. A review checklist:

| Check | Why |
|---|---|
| The test name states the behavior and expected result | Failures are understandable without opening the code |
| One reason to fail per test; assertions are specific | Failures point to causes |
| No sleeps, no shared mutable state, no order dependence | Prevents flakiness (see [Automation Reference 1.7](SDET_Automation_Reference.md#17-flaky-tests)) |
| Test owns its data and cleans up | Parallel safety |
| Right level (could this be an API or unit test?) | Keeps the pyramid healthy |
| Locators and page objects follow the agreed patterns | Maintainability |
| No secrets, personal data or environment-specific values | Security and portability |
| Failure output is useful (screenshots, trace, logs, request and response) | Debugging time |

### 6.3 Hiring SDETs

- Write the **role scorecard first**: the skills and behaviors needed, with examples of evidence.
- Use a **structured process**: the same questions and rubric for every candidate, to reduce bias.
- Include a **practical exercise close to real work**: review a flaky test, design a small framework or test plan for a feature, debug a failing pipeline. A time-boxed pairing session often shows more than a take-home.
- Probe **judgment** as much as syntax: "which tests would you not automate and why".
- Assess **communication and collaboration**, because the role works across teams.
- Make the exercise respectful of the candidate's time, and give feedback.

### 6.4 Onboarding

A new engineer should be able to run the full suite locally, write and merge a small test within the first week, and know who to ask. Keep an up-to-date onboarding guide in the repository (see [Framework Design section 10](SDET_Framework_Design.md#10-framework-design-principles-lead-sdet--architect-level)) and measure **time to first merged test**.

### 6.5 Handling Conflict and Resistance

- **Developer pushback ("tests slow us down"):** show the data (time lost to escapes and reruns), make tests faster and more reliable first, and align on shared goals (change failure rate, recovery time).
- **Disagreement on a technical choice:** write the options and criteria, test with evidence, decide who decides, and commit once decided.
- **A senior person who ignores standards:** raise it privately first, explain the impact on others, and fix the process (automate the rule in a linter or pipeline) so it does not depend on personality.

### 6.6 Common Interview Questions

- *How do you mentor a junior who writes copy-paste tests?* Pair on one refactor to show the pattern, agree a small standard, review with explanations, and give them ownership of a cleanup so they learn the value.
- *What do you look for when hiring an SDET?* Coding ability, test design judgment (what to test and at which level), debugging approach, and communication. I use the same structured exercise and rubric for everyone.
- *Tell me about a time you influenced without authority.* Use a real example: the problem, the data you gathered, how you listened to objections, the pilot you ran, and the measured result.

---

## 7. Stakeholders and Release Readiness

### 7.1 Talking About Quality in Business Terms

| Engineers say | Leaders need to hear |
|---|---|
| "Flaky tests" | "Each rerun costs about X engineer-hours a week, and it delays releases by Y" |
| "Low coverage" | "Untested payment code is where past incidents came from" |
| "Need environments" | "Teams wait an average of Z hours for staging; ephemeral environments remove that wait" |
| "Tests are slow" | "Developers wait 45 minutes for feedback, so changes batch up and failures cost more to fix" |

Lead with **risk, cost and time**, support with data, and offer **options with trade-offs** rather than one demand.

### 7.2 A Release-Readiness Report

A short, honest summary before release:

1. **Scope** of what changed and what was tested.
2. **Results** by area (pass, fail, not tested), with the **risks** noted for anything not tested.
3. **Open defects** with severity and a recommendation for each (fix, accept, defer).
4. **Non-functional status** (performance against budget, security scan findings, accessibility).
5. **Rollback and monitoring plan**: flags, canary, who watches what.
6. **Recommendation**: go, go with conditions, or no-go, and who decides.

The role is to **inform the decision with evidence**, not to be the gatekeeper who owns the decision. Make the risk visible and let the accountable owner accept it.

### 7.3 Defect Triage and Postmortems

- Triage by **severity (impact) and priority (urgency)** with a standing short meeting, and a clear rule that stops debates (for example any data loss or payment defect blocks release).
- Run **blameless postmortems** for escapes: what happened, why it was not caught, and what **specific test, monitor or process** will catch it next time. Track the actions to completion.
- Feed each postmortem into **the escape analysis** (2.2) so improvements follow evidence.

### 7.4 Common Interview Questions

- *How do you decide if a release is ready?* Evidence against exit criteria (see [Framework Design 1.4](SDET_Framework_Design.md#14-entry-and-exit-criteria-and-quality-gates)), a clear list of known risks, and a rollback and monitoring plan. The decision is shared with the accountable owner.
- *A product manager wants to ship with open defects. What do you do?* Quantify the user and business impact, propose options (fix, flag off, phased rollout, accept with monitoring), and document the decision. Escalate only if the risk breaks an agreed rule.

---

## 8. Test Debt, Migrations and the Business Case

### 8.1 Recognizing Test Debt

Symptoms: rising flake rate, long and growing pipeline time, tests nobody dares delete, duplicated page objects and helpers, outdated frameworks and libraries, tests tied to implementation details, and a growing quarantine list. Measure it (maintenance time, flake rate, run time) so you can argue for the work.

**Paying it down:** reserve a fixed share of capacity (for example a part of each sprint) rather than waiting for a "big cleanup"; delete low-value tests; fix the most expensive tests first; and apply the **boy-scout rule** (leave code cleaner than you found it).

### 8.2 Migrating a Framework Safely

Rewriting everything at once (the "big bang") usually fails. Use the **strangler** approach:

1. **Define the target** and the reason (measured benefit), and agree success criteria.
2. **Build the new framework alongside the old** and prove it on a thin slice (a worked example is [Automation Reference 2.11](SDET_Automation_Reference.md#211-worked-example-seleniumtestng-framework-ported-to-playwright)).
3. **Write all new tests in the new framework** from a fixed date.
4. **Migrate old tests by value and pain**: the flakiest and most valuable first; delete the ones that no longer earn their cost instead of porting them.
5. **Run both in CI** until parity, then retire the old one.
6. **Track progress** (percent migrated by risk, flake rate before and after) and communicate it.

### 8.3 Making the Business Case

A simple model for investing in automation or tooling:

```
Annual benefit = (manual hours saved per run x runs per year x hourly cost)
               + (escaped defects avoided x average cost of an escape)
               + (engineer-hours saved from faster, more reliable feedback)

One-time cost  = build or migration time + initial training
Recurring cost = maintenance + infrastructure + licenses + ongoing training   (per year)

First-year net = annual benefit - one-time cost - recurring cost
Payback, years = one-time cost / (annual benefit - recurring cost)
```

- Use **your own data** (escape cost from past incidents, pipeline wait times) and show ranges, not false precision.
- Include **maintenance**, which is the most underestimated cost.
- Compare against doing nothing and against cheaper options.
- Name the **risks and assumptions** so the sponsor can challenge them.

Example: if flaky reruns cost eight engineers 30 minutes each day, that is 20 engineer-hours a week. Fixing the cause with two weeks of work can pay back in a few weeks, and the same figure makes a persuasive argument.

### 8.4 Common Interview Questions

- *A suite built on an old framework is unmaintainable. How do you migrate?* Strangler approach: prove the new framework on a slice, write new tests there, migrate by value and flakiness, delete low-value tests, run both until parity, and report progress.
- *How do you justify the cost of test automation?* Estimate time saved and escapes avoided from your own data, include maintenance, show payback and risk, and compare alternatives.
- *How do you handle technical debt in the test suite?* Measure it, reserve capacity continuously, fix the costliest first, and delete tests that no longer pay for themselves.

---

## 9. Answers to Leadership Questions

These are condensed answers showing structure. Adapt them with real examples from your own experience, because interviewers probe for specifics.

### 9.1 "A junior wrote 500 copy-paste test methods. How do you refactor them into a maintainable, DRY, data-driven suite without losing coverage?"
*(Interview question 127 in [SDET_Interview_Questions.md](SDET_Interview_Questions.md#311-sdet-lead--coding-challenges-hardest).)*

1. **Protect the safety net first.** Record the current results and, if possible, a coverage or mutation baseline. Do not change behavior and structure in the same step.
2. **Group the tests** by what actually varies: data only, steps, or both. Most copy-paste suites reduce to a few templates.
3. **Extract in small, reviewable steps:** common setup into fixtures, repeated actions into page objects or helpers, and varying inputs into a data provider (see the data-driven sections in [Automation Reference 4.5](SDET_Automation_Reference.md#45-data-driven-api-tests) and [6.6](SDET_Automation_Reference.md#66-data-driven-bdd)). Run the suite after each step.
4. **Prove equivalence:** compare the list of executed cases and results before and after; confirm mutation or coverage did not drop; keep failing-case names readable.
5. **Remove real duplicates** only after confirming they test the same thing.
6. **Prevent a repeat:** add a review checklist item, a lint or duplicate-code check, and pair with the junior on the next one. Treat it as coaching, not blame.

### 9.2 "Define a PR gate strategy for a team of 8: what runs on every PR, the maximum acceptable CI time, how do you enforce it?"
*(Interview question 128.)*

- **On every PR:** compile and lint, unit tests, component and contract tests, dependency and secret scans, and a small API and UI smoke subset, plus coverage on changed lines. Aim for **feedback in 10 minutes, with a limit of 15**, and measure it.
- **After merge:** the full API and integration suite and a wider UI subset. **Nightly:** full UI regression, cross-browser, performance and security scans (see [Framework Design 1.5](SDET_Framework_Design.md#15-shift-left-and-where-each-check-runs)).
- **Enforcement:** required status checks on the protected branch, tags or groups (TestNG groups or Maven profiles) to choose the subset, a **time budget alert** when the PR stage exceeds the target, parallel execution and test sharding to stay inside it, and a **flaky-test quarantine** with an owner and deadline so a flaky test cannot block the team indefinitely.
- **Governance:** quarantine entries expire; any test that fails then passes on retry is logged and counted; the budget is reviewed monthly with the team.

### 9.3 "Design the test platform for 40 microservices owned by 8 teams."
1. **Clarify:** languages, deployment target (Kubernetes?), release frequency, biggest pain (escapes, slow pipelines, environment contention), and constraints.
2. **Strategy:** honeycomb shape (service-level tests dominate), **contract tests between services** instead of most cross-service E2E, a few E2E journeys for revenue-critical paths (see [Framework Design 1 and 7](SDET_Framework_Design.md#1-test-strategy)).
3. **Platform capabilities:** shared test libraries (HTTP client, auth, data builders, reporting) with versioning; a **Pact broker** and `can-i-deploy` gate; **ephemeral environments** per pull request with virtual services for third parties; a **test-data service**; central reporting and a flaky-test dashboard.
4. **Pipeline:** fast PR stage per service, merge stage with integration tests, nightly cross-service and non-functional suites, and production checks (canary and synthetic monitoring).
5. **Operating model:** a small platform team with embedded SDETs in product teams, docs and templates, a contribution process and a support channel; success measured by adoption, time to feedback, flake rate and escape rate.
6. **Rollout:** pilot with two teams, measure, adjust, then expand; migrate legacy tests by value.
7. **Risks:** the platform becoming a bottleneck, contract tests adopted without team agreement, and environment cost; mitigations for each.

### 9.4 "Your regression suite takes 3 hours. Get it to under 20 minutes."
Measure before changing: find the slowest tests, the flakiest tests and the wait time. Then, in order of payoff: **delete or merge** low-value tests; **move checks down** to API or unit level; **run in parallel and shard** across runners; **speed up setup** (API-based login and data, not UI); **run only affected tests** per change and keep the full run nightly; **fix environment waits**. Report the time and flake rate after each change.

### 9.5 "Tell me about a failure and what you learned."
Pick a real, modest failure: what you decided, what the evidence was, what went wrong, what you changed in your process (for example a missing proof-of-concept step), and the measured result afterwards. Interviewers look for ownership and learning, not perfection.

### 9.6 "How would you convince leadership to invest in test infrastructure?"
Use the business case from 8.3: quantify the current cost (rerun hours, delayed releases, escape costs from real incidents), propose a **small, time-boxed pilot** with a success metric, show options and risks, and commit to report results. People fund pilots with evidence more readily than large plans.

### 9.7 "Which five metrics would you put on a quality dashboard, and which popular ones would you refuse to report?"
*(Interview question 157, group [3.15](SDET_Interview_Questions.md#315-quality-metrics-leadership--organization--hardest).)*

**Five I would report**, mixing outcomes (is quality improving?) with health (is the system that produces it healthy?):
1. **Change failure rate or escaped defects by severity:** what reached customers. The outcome that matters.
2. **Time to feedback:** how long a developer waits for the pull-request pipeline (median and p90).
3. **Flake rate:** the share of runs that fail and then pass without a code change. It decides whether anyone trusts the suite.
4. **Mean time to repair a red `main`:** whether the team stops and fixes it.
5. **Risk coverage:** changed-line coverage plus mutation score on the critical modules, and the share of the top business risks that have an automated check.

**Ones I would refuse as goals:** number of test cases, "percent automated", bugs found per tester, raw pass rate on its own, and a company-wide coverage target. They reward volume over value and are easy to game (see [2.3](#23-metrics-that-mislead)). Every metric gets a **counter-metric** (speed with change failure rate, coverage with mutation score), and none is used to rank individuals. See [2](#2-quality-metrics).

### 9.8 "Test coverage is 85% but production incidents are rising. How do you investigate?"
*(Interview question 158.)*

Coverage measures what ran, not what was checked, so run an **escape analysis** on the last 20 to 30 incidents and classify each by why the tests did not catch it:
- **No test existed** for that behaviour (a gap in risk coverage).
- **A test ran the code but asserted little** (weak assertions: check with mutation testing on the affected modules).
- **Wrong level:** unit tests pass while integration, contract or configuration defects escape.
- **Environment or data difference:** production data, scale, feature flags and third-party behaviour that test environments do not reproduce.
- **Non-functional:** performance, concurrency, security or resilience that no functional test covers.
- **A detection failure:** the issue was visible in monitoring but no alert fired.

Also check whether volume is the cause (more changes, bigger releases), whether tests are **quarantined or disabled**, and whether coverage is on the **changed** code or only the old code. Then act on the largest category first, for example contract tests for integration escapes, mutation testing on critical modules, production-like data, and alerts. Report the result as a change in the escape rate, not in coverage. See [2](#2-quality-metrics).

### 9.9 "How would you measure the value of the automation suite in money or time?"
*(Interview question 159.)*

Use your own numbers, in three parts.
- **Time saved:** manual regression hours avoided per run × runs per year (plus the earlier feedback: a defect found in the pull request costs far less to fix than one found in staging or production).
- **Losses avoided:** the cost of the escapes that automation caught or would have caught (use real incident costs: engineering hours, support load, refunds, downtime) × the reduction in escape rate.
- **Cost:** building, maintaining (reruns, flaky fixes, upgrades), infrastructure and licences.

A worked example with **illustrative** numbers: manual regression is 120 hours per release, 24 releases a year, at 60 per hour is 172,800. Automation costs 70,000 a year (people, infrastructure, licences) and removes 80 percent of the manual effort, saving about 138,000, plus three avoided incidents at 15,000 each. The net is about 113,000 a year with payback within the year. State the assumptions and ranges, include maintenance honestly, and compare with alternatives (fewer but better tests, shifting checks to unit and API level). See [8.3](#83-making-the-business-case).

### 9.10 "How do you choose between building an in-house tool and buying one? Walk through a decision matrix."
*(Interview question 160.)*

1. **Define the need** and the must-haves, without naming a solution.
2. **Pick weighted criteria** with the stakeholders. For example: fit to our needs (25%), three-year total cost (20%), time to value (15%), integration with our stack (15%), maintenance burden and team skills (15%), vendor risk, lock-in and exit cost (10%).
3. **Score each option 1 to 5** against each criterion, multiply by the weight and add up.
4. **Test the result:** change the weights to see whether the ranking is stable, and run a **time-boxed proof of concept** on a real scenario, because a score is only an opinion until it is tried.
5. **Count total cost of ownership:** build includes the people who maintain it forever; buy includes licences, per-seat growth, customization and what leaving would cost.
6. **Decide and record** it in an ADR (context, options, decision, consequences, review date), then pilot.

**Rule of thumb:** build only what is specific to your domain and gives you an advantage; buy or adopt everything else. See [3.2](#32-a-weighted-decision-matrix) and [3.4](#34-build-vs-buy).

### 9.11 "Define a maturity model for your automation practice and a 12-month roadmap to move up a level."
*(Interview question 161.)*

Five levels: **1 ad hoc** (scripts by individuals), **2 repeatable** (a shared framework, a nightly run), **3 defined** (common patterns, layered suites in CI, reproducible environments), **4 measured** (metrics drive decisions, flake and time budgets, contract tests, ephemeral environments, risk-based selection, canary checks), **5 optimizing** (self-service, and quality steered by SLOs and error budgets). See [4.1](#41-a-maturity-model-you-can-use).

A 12-month plan from level 2 to level 4, each quarter with an outcome and a measure:
- **Q1 Stabilize:** quarantine and fix flaky tests, make the pull-request gate trusted. *Measure:* flake rate under 2 percent, red `main` repaired within an hour.
- **Q2 Standardize:** shared framework and templates, test-data and environment approach, code-review standards for tests. *Measure:* adoption by teams, time to add a new test.
- **Q3 Scale:** parallel and sharded runs, contract tests between services, ephemeral environments. *Measure:* PR feedback at the 10-minute target and never over 15, fewer integration escapes.
- **Q4 Optimize:** a metrics dashboard, risk-based test selection, production checks. *Measure:* escape rate and change failure rate trending down.

Review each quarter with data, and be ready to drop a goal that is not paying back. See [4.2](#42-building-a-roadmap).

### 9.12 "Compare an embedded SDET model, a central QA team and a platform model. Which fits a 150-person engineering organization?"
*(Interview question 162.)*

| | Embedded | Central QA | Platform |
|---|---|---|---|
| **Strength** | Product knowledge, fast feedback, quality owned by the team | Consistent practice, specialist depth, flexible allocation | Reusable tooling, shared infrastructure, scale |
| **Weakness** | Inconsistent standards, isolated engineers | A queue and a hand-off, quality seen as "their job", slow | Can be detached from real team needs, can become a bottleneck |
| **Fits** | Product teams that ship often | Regulated work and large exploratory or compliance testing | Many teams with common needs |

For about 150 engineers (perhaps 12 to 15 teams) I would use a **hybrid**: a small **platform team** (3 to 5 people) that owns frameworks, pipelines, environments and test data as a product, **embedded SDETs** (roughly one per one or two teams) who coach and build with the team, and **developers who own unit and component tests**. A small central group stays only for specialist areas (security, performance, accessibility, regulated testing). I would phase the change in with a pilot, measure adoption and time to feedback, and keep a community of practice across the SDETs. See [5](#5-organization-models).

### 9.13 "A senior developer refuses to write tests and calls them 'QA's job'. How do you handle it?"
*(Interview question 163.)*

1. **Listen first.** Find the real reason: time pressure, bad tooling, a past experience with brittle tests, or a belief about roles.
2. **Use their goals.** Link tests to what they care about: fewer pages at night, faster safe merges, less rework. Show a concrete case where a missing test cost them.
3. **Remove friction:** fast, reliable tooling, templates and examples, and offer to **pair** on the first tests.
4. **Make the expectation structural, not personal:** a shared definition of done and a pull-request checklist agreed by the team, with support from the engineering manager, and changed-code coverage visible in the PR.
5. **Respect the senior's expertise:** ask for their input on the test design and standards so they shape the approach.
6. **Escalate with data, not complaints,** only if the pattern continues (escape rates from their area, time lost), and through the manager.

I do not mandate a coverage percentage as a stick. The goal is a team where quality is everyone's job. See [5.1](#51-common-interview-questions) and [6.5](#65-handling-conflict-and-resistance).

### 9.14 "How do you mentor a junior SDET who writes working but unmaintainable tests?"
*(Interview question 164.)*

Treat it as a skill gap, not a performance problem. **Pair** on one real refactor so they feel the benefit (a page object replacing duplicated locators, a data provider replacing copy-paste). Agree a **small written standard** (naming, one behaviour per test, no sleeps, independent tests, builders for data). In reviews, **explain the reason** behind each comment and link to an example, rather than only fixing it. Keep pull requests small so feedback is quick. Give them **ownership** of a cleanup or a reusable helper, which builds judgment, and hold a regular one-to-one with a few clear goals (for example "no new duplicated locators this month"). Recognize progress publicly. Measure through the review comments that stop recurring. See [6.1](#61-mentoring-and-growing-sdets).

### 9.15 "What do you look for when you review a pull request that contains test code?"
*(Interview question 165.)*

- **Purpose and level:** does it check a real risk, at the cheapest level that can catch it? Is it duplicated elsewhere?
- **Assertions:** meaningful and specific, not just "no exception". Would the test **fail if the feature broke**? (Try a quick mutation.)
- **Reliability:** no fixed sleeps, no dependence on test order or shared state, unique and cleaned-up data, and safe under parallel execution.
- **Readability:** a name that says the behaviour and the condition, a clear arrange, act, assert structure, one reason to fail.
- **Maintainability:** locators and flows in page objects or helpers, no copied blocks, configuration instead of constants.
- **Diagnostics:** a failure message that explains what went wrong, and useful logs or attachments.
- **Cost:** runtime, and whether it belongs in the pull-request suite or the nightly one.
- **Safety:** no secrets or personal data, no calls to production.

The checklist is in [6.2](#62-code-review-standards-for-test-code).

### 9.16 "How do you hire an SDET, and what is your take-home or live exercise?"
*(Interview question 166.)*

Start with a **scorecard** for the role: coding, test design judgment, debugging, systems and tools knowledge, and communication. Then a **structured process** that is the same for every candidate: a short screen, a **practical exercise**, a design or strategy discussion, and a behavioural conversation. The exercise: a **live session of 60 to 90 minutes** where the candidate gets a small service or web page with a failing, flaky test, finds the cause, and adds tests for a new behaviour while talking through their choices; or a **take-home limited to 2 to 3 hours** (with a reviewed rubric, and a follow-up discussion about their choices so I know it is their work). I score with a rubric (does it find the real defect, are the assertions meaningful, is the structure maintainable, how do they handle ambiguity) and compare independently with another interviewer. Avoid trivia and brain-teasers, give feedback, and keep the process respectful of the candidate's time. See [6.3](#63-hiring-sdets).

### 9.17 "Release day: a critical bug is found six hours before the deadline. How do you advise the stakeholders?"
*(Interview question 167.)*

1. **Establish the facts quickly:** who is affected, how severe (data loss, money, security, or a cosmetic issue), how likely, and whether there is a workaround. Reproduce it and identify the cause if possible.
2. **List the options with their cost and risk:** fix and verify (is six hours realistic, with a targeted regression?), **turn the feature off with a flag**, **roll back** or exclude the change, **a phased rollout** with monitoring, **delay** the release, or **ship with a known issue** and mitigation.
3. **Recommend one,** with reasoning, and the evidence it needs (for example "fix in four hours, then risk-based regression of the affected area and a canary at 5 percent").
4. **Make the decision explicit:** the business owner decides; I give the facts, the options and my recommendation, and the decision is recorded.
5. **Communicate** the status on a regular cadence, and prepare monitoring and a rollback plan.
6. **Afterwards:** a blameless review of why it was found late and what check would have found it earlier.

See [7](#7-stakeholders-and-release-readiness) and [7.3](#73-defect-triage-and-postmortems).

### 9.18 "Leadership wants to cut the QA budget by 30%. What do you propose?"
*(Interview question 168.)*

Do not start by cutting; **start with where the money goes** (people, tools, infrastructure, manual regression, environments) and what each part buys in escapes avoided and speed. Then present **options with their consequences** rather than one answer:
- **First, the waste:** unused licences and overlapping tools, slow or flaky suites that cost more than they return, duplicated tests, over-sized infrastructure, and manual regression that can be automated or dropped.
- **Then, rebalance toward risk:** concentrate effort on the highest-risk areas, shift routine checks to developers and the pipeline, and share a platform across teams.
- **Finally, the real cuts:** show what 10, 20 and 30 percent would remove and the **specific risks** that follow (for example "a regression cycle that grows from 2 to 6 days" or "no performance testing before peak season"), and ask leadership to **accept those risks explicitly**.

Protect the work that reduces escapes and time to feedback. Back every point with your own numbers, and propose a review date so the effect of the change is measured. See [8.3](#83-making-the-business-case).

### 9.19 "How do you decide to delete a test suite versus fix it?"
*(Interview question 169.)*

Judge it by **value against cost**, with data:
1. **Does it protect a real risk?** If the behaviour no longer matters or the feature is gone, delete.
2. **Is the risk covered elsewhere** (a lower-level or contract test)? Then delete the duplicate.
3. **What is its track record?** Count the real defects it caught against the false failures, the maintenance time it consumed and its runtime.
4. **Why is it failing or flaky?** If the cause is fixable and the value is high, **fix it within a time box**. If the design is wrong (UI tests checking logic), **rewrite it at a lower level**.
5. **Decide in the open:** record the reasoning, delete with version control as the safety net, and tell the team. Deleting a low-value test is progress, not loss.

Keep a short list of suites by value and cost and review it each quarter. See [8.1](#81-recognizing-test-debt) and [8.2](#82-migrating-a-framework-safely).

### 9.20 "How do you communicate quality risk to a non-technical executive?"
*(Interview question 170.)*

Use business language, one page, in this order: **the decision needed, the recommendation, the risk, the options.** Describe the risk as *what could happen to customers or revenue*, *how likely*, and *what the evidence is*, and avoid test counts and technical terms. Offer two or three options with their cost and time, say what you recommend and what you need from them and by when. For example: *"If we ship on Friday as planned, there is a moderate chance (we saw it in 2 of 20 test runs) that some customers cannot complete payment for a few hours. That is roughly 40,000 in revenue per hour at peak. Options: fix and ship Monday (low risk), ship Friday with the feature off (no risk to payments, the new feature waits), or ship Friday as is with an on-call team and a ten-minute rollback. I recommend the second. I need a decision by 3 pm."* Use a simple status colour for trends, show the same measures every time so executives learn to read them, and be honest about uncertainty. See [7.1](#71-talking-about-quality-in-business-terms).

---

## 10. Planning, Budget, Career Growth, Vendors and Compliance

> The parts of a lead or principal role that code skills do not cover: setting goals, owning a budget, defining levels, managing outside vendors and producing audit evidence.

### 10.1 OKRs and Quarterly Planning for Quality
An objective says where you want to go. Key results prove you got there with numbers. Quality OKRs fail when they measure activity (tests written) instead of outcomes.

| Objective | Weak key result (activity) | Strong key result (outcome) |
|---|---|---|
| Teams ship with confidence | Add 500 automated tests | Change failure rate from 18% to 10%; PR gate feedback in 10 minutes, never over 15 |
| Trustworthy automation | Fix 50 flaky tests | Flake rate under 2%; quarantine older than 14 days is zero |
| Cheaper, faster releases | Migrate to new tool | Regression cycle from 3 days to 4 hours; release without a manual sign-off for low-risk changes |
| Fewer production escapes | Increase coverage to 85% | Customer-reported defects per release down 30% in the top three components |

**Planning rules:**
- Pick **three to five** objectives per quarter and drop the rest. A roadmap with ten priorities has none.
- Reserve **20 to 30% of capacity** for support, flaky-test upkeep and unplanned work. Plans that assume 100% slip.
- Tie each objective to a **business reason** and a **single owner**.
- Review mid-quarter, and report **misses as well as wins** with what you learned.

### 10.2 Budget and Capacity Planning
A test platform has four cost lines. Know each number before you are asked to justify it.

| Cost line | Examples | How to reduce it |
|---|---|---|
| **People** | SDETs, platform engineers, contractors | Raise leverage with shared tooling instead of hiring per team |
| **Infrastructure** | CI minutes, ephemeral environments, device farms, cloud grid | Shard, cache, auto-shutdown environments, right-size runners, run expensive suites less often |
| **Tooling and licences** | Test management, visual testing, device cloud, performance SaaS | Review usage yearly; drop seats and tools with low use |
| **Opportunity cost** | Engineers waiting on slow pipelines, manual regression | Measure wait time and cost per hour of delay |

**A simple cost-of-quality model:**
`cost of quality = prevention (design, tooling) + appraisal (running tests) + internal failure (rework, reruns) + external failure (incidents, refunds, churn)`

Good investment moves money from the last two terms to the first two. Show it with a number: *"CI flaky reruns cost 220 engineer-hours and 9,000 in runner time a quarter; the fix costs 3 weeks."*

**When asked to cut the budget:** rank every spend by *risk reduced per currency unit*, cut the lowest, propose one trade-off to leadership with the risk stated in business terms (see [9.18](#918-leadership-wants-to-cut-the-qa-budget-by-30-what-do-you-propose)).

**FinOps habits for test infrastructure:** tag every resource with team and purpose, set budgets and alerts, expire ephemeral environments automatically, and review the top ten cost drivers monthly.

### 10.3 Career Ladder and Levelling for SDETs
A ladder makes expectations visible and promotions defensible. Define each level by **scope, autonomy and impact**, not by years or tools.

| Level | Scope | Autonomy | Typical evidence |
|---|---|---|---|
| **SDET I** | Tests for a defined feature | Works with guidance | Reliable tests, follows standards |
| **SDET II / Senior** | A feature area end to end | Plans and delivers alone | Designs test approach, fixes flakiness, reviews others' code |
| **Staff / Lead** | One team's quality | Sets team direction | Metrics improved, people grown, standards adopted |
| **Architect / Principal** | Several teams or the organisation | Defines direction, resolves cross-team problems | Reference architecture, ADRs adopted, outcomes changed across teams |

**Dimensions to assess at every level:** technical depth, design and architecture, delivery, influence and communication, and growing others. Evidence comes from work products (designs, reviews, metrics), not from interview performance alone.

**Two tracks:** a **management track** (people and delivery) and an **individual-contributor track** (technical depth and breadth). Moving up the IC track must not require managing people, or you lose your best engineers or promote them into roles they dislike.

**Promotion packet:** a short document with scope, impact with numbers, examples of mentoring, and peer feedback. A calibration meeting across managers keeps the bar consistent.

### 10.4 Vendor and Outsourced QA Management
| Decision | Guidance |
|---|---|
| What to outsource | Repeatable, well-specified work (device matrix runs, manual regression, translation checks). Keep **strategy, architecture and quality ownership** in house. |
| How to select | Pilot with a real task, check references, review the security model, and compare on outcomes and total cost, not hourly rate. |
| Contract | Define **deliverables and acceptance criteria**, response times, a defect-escape clause, knowledge-transfer duties and an exit plan. |
| Governance | A named owner on both sides, a weekly working review, a monthly outcome review (escape rate, defect quality, rework). |
| Risks | Hidden coupling to the vendor's tooling, knowledge loss, security exposure of test data, and rate-card creep. Mitigate with documentation in your repository, synthetic data and periodic re-bids. |
| Quality bar | Vendor tests go through the **same code review and flake policy** as in-house tests. |

### 10.5 Compliance and Audit Evidence
In regulated domains (payments, health, banking, public sector) testing is also **evidence** that controls work. The framework you design should produce that evidence automatically.

| Regulation / standard | What testing must show | Where the evidence comes from |
|---|---|---|
| **PCI DSS** | Security codes (CVV), PINs and full track data are never stored after authorization; card numbers are stored only if needed, unreadable, and never in clear text in logs; segmentation works; vulnerability scans pass | DAST and SAST reports, log-scrubbing tests, network tests |
| **SOX / change control** | Changes are tested, reviewed and approved before release; **segregation of duties** | Pipeline records: who approved, which tests passed, which commit |
| **HIPAA / GDPR** | Access control, audit trail, consent, deletion and export work; no real personal data in test environments | Authorization tests, data-subject-request tests, synthetic data checks |
| **ISO 27001 / SOC 2** | Controls operate consistently over time | Retained pipeline logs, scan history, access reviews |
| **Accessibility law** (European Accessibility Act, ADA) | The product meets the required WCAG level (EN 301 549 is the European standard that builds on WCAG) | Accessibility reports and manual audit notes |

**Design rules:**
1. **Traceability:** link requirement or risk → test → result → release. Test names or tags carry the requirement ID.
2. **Immutable evidence:** store test reports, scan results and approvals with the commit and build ID in a retained, tamper-evident location.
3. **Gates that cannot be bypassed quietly:** protected branches, required checks, and a logged exception process.
4. **No production data in tests** unless masked, and never in logs or screenshots (see [Security Testing 20](SDET_Security_Testing.md#20-security-of-the-test-framework)).
5. **Retention and access:** keep evidence for the required period and limit who can change it.

### 10.6 Interview Questions with Answers

**How do you set quality goals for your team for a quarter?**
Start from business pain (escapes, release delay, incident cost), choose three to five objectives, and write key results as outcomes with a baseline and a target: change failure rate, time to feedback, flake rate, escaped defects. Give each one an owner, reserve capacity for unplanned work, review mid-quarter, and report misses honestly.

**How would you justify a 200,000 yearly investment in a test platform?**
Quantify current cost: engineer-hours lost to slow or flaky pipelines, rerun cost, incident cost, delayed releases. Show the expected saving with a range and the assumptions. Propose a staged rollout with a measurable checkpoint so leadership can stop early (see [8.3](#83-making-the-business-case)).

**How do you decide whether to promote someone to lead?**
By evidence of scope and impact at the next level, not tenure: do they already improve outcomes beyond their own tasks, mentor others, handle ambiguity and influence without authority? I would give a stretch assignment first and collect peer feedback.

**You inherit an outsourced QA vendor that misses defects. What do you do?**
Measure escapes by origin, review a sample of their work against acceptance criteria, share findings, agree on a corrective plan with dates, and add outcome metrics to the contract. In parallel I would document knowledge in our repository so we can change vendor or bring work in house if the plan fails.

**An auditor asks you to prove every release was tested. How is your pipeline set up for that?**
Every release records the commit, the test results, scan results and the approver in a retained system. Required checks on protected branches stop untested changes, tests are tagged with requirement IDs for traceability, and exceptions are logged with a reason. Evidence is produced by the pipeline, not assembled by hand before the audit.

---

## Quick Self-Assessment for Lead, Architect and Principal Roles

Can you, with a real example each:
- [ ] Explain your test strategy and why you chose each level (see [Framework Design 1](SDET_Framework_Design.md#1-test-strategy))?
- [ ] Describe how you reduced flakiness or pipeline time with measured results?
- [ ] Show a tooling decision you made, with alternatives and an ADR?
- [ ] Describe a migration you led and how you managed risk?
- [ ] Explain a contract-testing or environment design you introduced (see [Framework Design 7 and 8](SDET_Framework_Design.md#7-contract-testing-with-pact))?
- [ ] Describe how you added security, accessibility or performance checks to a pipeline (see [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md))?
- [ ] Describe how you mentored someone and what changed?
- [ ] Explain how you influenced a decision without formal authority?
- [ ] Give the numbers: escape rate, change failure rate, time to feedback, flake rate?
- [ ] Set quality OKRs, justify a budget, define a career ladder, or produce audit evidence from a pipeline (see [10](#10-planning-budget-career-growth-vendors-and-compliance))?
