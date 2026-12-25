# SDET Domain: Government and Public Sector

*Last updated: 2026-12-25.*

> Public services: eligibility rules that follow legislation, accessibility as a legal duty, citizen identity, legacy back-ends, deadline-driven peaks and strict audit. Part of the [SDET Domain Playbook](SDET_Domain_Playbook.md), which has the method for approaching an unfamiliar domain and the cross-domain comparison. Related domains: [Insurance](SDET_Domain_Insurance.md), [Healthcare](SDET_Domain_Healthcare.md), [Banking](SDET_Domain_Banking.md). General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [Vocabulary](#1-vocabulary)
2. [The citizen journey](#2-the-citizen-journey)
3. [Top risks](#3-top-risks)
4. [Test scenarios worth having](#4-test-scenarios-worth-having)
5. [Test strategy](#5-test-strategy)
6. [Example: eligibility rules with effective dates](#6-example-eligibility-rules-with-effective-dates)
7. [Example: accessibility checks in a pipeline](#7-example-accessibility-checks-in-a-pipeline)
8. [Case study: an online benefit application with an overnight payment batch](#8-case-study-an-online-benefit-application-with-an-overnight-payment-batch)
9. [Interview Questions with Answers](#9-interview-questions-with-answers)

---

## 1. Vocabulary

| Term | Meaning |
|---|---|
| **Citizen / user / claimant** | The person using the service. The population is everyone, so it includes people with disabilities, low bandwidth, old devices and little confidence online. |
| **Eligibility rules** | The conditions in law or policy that decide whether someone qualifies (age, income, residence period, household). Often changing on a fixed **effective date**. |
| **Rules as code** | Turning legislation into executable rules and tests, with each rule traceable to the clause it implements. |
| **Case management** | The back-office system where caseworkers review, request information, decide and record each application. |
| **Caseworker / four-eyes** | The official who handles a case / a control where a second person approves sensitive decisions. |
| **Digital identity** | Proving who the user is. Levels of assurance describe how strongly (for example NIST 800-63 IAL/AAL, or eIDAS low, substantial and high). |
| **Assisted digital** | Help for people who cannot complete the online route: phone, in person, paper. |
| **WCAG / Section 508 / EN 301 549** | Accessibility standards and the laws that require them (US federal, EU public sector). |
| **Service standard** | A published bar a service must meet (for example the UK Service Standard or the US Digital Service Playbook): user research, accessibility, open standards, monitoring. |
| **ATO / FedRAMP / accreditation** | Formal approval to operate a system, based on security evidence. |
| **Procurement (RFP, tender)** | The formal buying process; often several suppliers build parts of one service. |
| **Records retention / legal hold** | Rules for how long records are kept, when they must be deleted, and when they must not be. |
| **FOI / subject access request** | A right for the public to request information held by government, or for a person to see their own data. |
| **Data sovereignty** | A requirement that data stays in a country or approved infrastructure. |

## 2. The citizen journey

```
Find the service -> Prove identity (login, assurance level) -> Apply (form, documents, save and resume)
  -> Validate (automatic checks, data matching with other agencies)
  -> Decide (rules engine, caseworker review, four-eyes where required)
  -> Notify (letter, email, SMS) -> Pay or issue (benefit, licence, refund)
  -> Appeal or review -> Archive (retention rules)
```

Typical case states: `Draft -> Submitted -> In review -> Information requested -> Approved / Rejected -> Paid or issued -> Appealed -> Closed`. The same case may be handled through **several channels** (web, phone, paper, counter), and every channel must give the same result.

## 3. Top risks

| Risk | Why it happens |
|---|---|
| **Wrong eligibility decisions** | Rules mis-read from legislation, wrong effective dates, boundary errors on age or income. A wrong decision harms a person and creates legal exposure. |
| **Inaccessible service** | Missing labels, keyboard traps, poor contrast, timeouts, complex language. A legal failure and exclusion of the people who need the service most. |
| **Identity and fraud** | Weak proofing allows fraud; strict proofing rejects genuine people. Account recovery, delegation (acting for another person), name changes, the deceased. |
| **Deadline-driven peaks** | Tax and filing deadlines, benefit windows, emergencies and election results concentrate traffic into hours. |
| **Legacy integration** | Mainframes, nightly batches, fixed-width files and other agencies' systems that cannot be changed or called freely. |
| **Privacy and security** | Sensitive data about everyone; insider access ("who looked at my record"); breach consequences are severe. |
| **Digital exclusion** | Low bandwidth, old browsers, assistive technology, language needs, no smartphone. |
| **Multi-supplier delivery** | Several vendors, unclear ownership of integration, and late discovery of mismatches between parts. |
| **Auditability and records** | Every decision must be explainable and reproducible later, sometimes years later. |
| **Change in law** | New rules take effect on a fixed date, may apply retroactively, and cannot slip. |
| **Migration** | Decades of records moved to a new platform without changing anyone's entitlements. |
| **Constrained environments** | Accredited or air-gapped environments, with limited tools and slow change control. |

## 4. Test scenarios worth having

**Eligibility and decisions**
- A **decision table for each rule**, built from the legislation and agreed with the policy owner, with boundary values (the day before, the day of and the day after a threshold; income exactly at the limit).
- **Effective dating:** the rules in force on the application date, the decision date and the claim period start; a change in law applied to existing cases or only to new ones, as the law says.
- Combinations: household changes, part-year residence, multiple benefits that interact, overpayments and recovery.
- **Traceability:** each test links to the clause it checks, so a policy change shows which tests to update.

**Accessibility**
- Automated scanning in the pipeline (see section 7) **plus** manual checks, because tools find only part of the problems: keyboard-only completion, screen reader on the main journeys, zoom to 200 percent and reflow, focus order, error messages that explain how to fix the problem, and a session timeout that warns and does not lose data.
- Plain-language and content checks, and testing with users of assistive technology.

**Identity and access**
- Login at each assurance level, step-up authentication, account recovery, lockout, and delegation (a carer, an agent, power of attorney).
- Edge identities: name changes, shared addresses, twins, minors, the deceased, duplicate accounts.
- Caseworker roles: a worker sees only the cases they should; every access to a citizen's record is logged and reviewable.

**Forms and journeys**
- Save and resume, back-button behaviour, session timeout, large and wrong-type file uploads, virus scanning, multi-language, and low-bandwidth behaviour.
- **Channel parity:** the same application entered on paper (keyed by staff) and online gives the same decision.

**Case management and payments**
- Workflow transitions, service-level timers (a decision within the statutory period), escalation, assignment, appeals, and four-eyes approval.
- Payment runs: cut-off dates and bank holidays, partial payments, overpayment recovery, reconciliation with the finance system, and a **reprocessed batch file that does not pay twice** (idempotency as in the [Banking guide](SDET_Domain_Banking.md)).

**Integration**
- Data matching with other agencies (income, residence, death records): matches, near-matches, no match, service down, partial files, and late replies.
- Legacy batch interfaces: format validation, restart after a failure in the middle, duplicate and missing files, and a controllable clock for scheduled runs.

**Non-functional**
- **Deadline peak:** load profiles built from the previous year's busiest day plus a safety margin, a waiting room or queue, graceful degradation (a static page, read-only mode), and a rehearsal before the deadline.
- **Security and privacy:** access control and audit trail tests, redaction in exports and letters, retention and deletion jobs, subject-access and FOI flows, penetration testing, and evidence for accreditation.
- **Resilience:** disaster recovery drills and manual fallback procedures, because the service may be essential.

## 5. Test strategy

| Layer | Approach |
|---|---|
| **Rules engine** | Table-driven tests from the legislation, traced to clauses, with effective-date cases. The highest-value, cheapest tests. |
| **Accessibility** | Automated checks on every build for the main pages and components, plus scheduled manual audits and assistive-technology sessions. |
| **Journeys** | A few end-to-end flows per service, run across channels where possible; the rest at API level. |
| **Integration** | Contract tests and virtualized versions of other agencies and legacy systems; batch tests with a controllable clock. |
| **Load** | Deadline-based profiles rehearsed well in advance, and a plan for degradation. |
| **Security and privacy** | Role and audit tests, scans, and accreditation evidence collected as a by-product of the pipeline. |
| **Test data** | **Synthetic citizens only.** No real personal data in test environments; named scenario personas for the awkward cases (carer, twins, name change, the deceased). |
| **Evidence** | Test results kept in an auditable form (requirement, test, result, who and when). |

## 6. Example: eligibility rules with effective dates

The rule: an applicant is eligible if aged **65 or over on the application date** and annual income is **at or below the limit in force on that date**. The limit is 20,000 for applications before 1 April 2026 and 21,000 from that date.

```java
@ParameterizedTest(name = "{0}")
@CsvSource(delimiter = '|', textBlock = """
    # case                                | birthDate  | income | applicationDate | expected
    turns 65 on the application day       | 1961-06-01 | 18000  | 2026-06-01      | ELIGIBLE
    one day short of 65                   | 1961-06-02 | 18000  | 2026-06-01      | NOT_ELIGIBLE
    income exactly at the old limit       | 1950-01-01 | 20000  | 2026-03-31      | ELIGIBLE
    income above the old limit            | 1950-01-01 | 20500  | 2026-03-31      | NOT_ELIGIBLE
    same income under the new limit       | 1950-01-01 | 20500  | 2026-04-01      | ELIGIBLE
    income above the new limit            | 1950-01-01 | 21001  | 2026-04-01      | NOT_ELIGIBLE
    """)
void decisionFollowsTheRulesInForceOnTheApplicationDate(String name, LocalDate birthDate, int income,
                                                        LocalDate applicationDate, String expected) {
    Decision decision = eligibility.decide(new Applicant(birthDate, income), applicationDate);
    assertThat(decision.name()).isEqualTo(expected);
}
```

Each row should name the clause of the legislation it comes from, and the policy owner should have approved the table. The rows on either side of the change date are the ones most often missed.

## 7. Example: accessibility checks in a pipeline

```ts
import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

for (const path of ['/', '/apply/step-1', '/apply/step-2', '/status']) {
  test(`no detectable WCAG A or AA violations on ${path}`, async ({ page }) => {
    await page.goto(path);
    const results = await new AxeBuilder({ page })
      .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'])
      .analyze();
    expect(results.violations).toEqual([]);
  });
}

test('the application can be completed with the keyboard alone', async ({ page }) => {
  await page.goto('/apply/step-1');
  await page.getByLabel('Full name').focus();
  await page.keyboard.type('Alex Example');
  await page.keyboard.press('Tab');                       // moves to the next field in a sensible order
  await expect(page.getByLabel('Date of birth')).toBeFocused();
  // ... continue to the final step and submit using only Tab, Space and Enter
  await expect(page.getByRole('heading', { name: 'Application received' })).toBeVisible();
});
```

Automated scanners catch only a portion of accessibility problems (published estimates vary widely); they cannot judge whether a label makes sense or the reading order is logical. Treat the scan as a regression guard and keep manual and user testing in the plan.

## 8. Case study: an online benefit application with an overnight payment batch

> A **composite reference architecture** built from common industry patterns, not any one agency's system. Names and numbers are illustrative.

### 8.1 Context

A public agency lets citizens apply online for a means-tested benefit. The citizen proves identity, submits an application, and an eligibility engine applies rules that change on fixed dates. Approved cases are paid by an overnight batch to a legacy payments system, and the citizen receives a notice. The site must be accessible by law, handle a deadline-day peak, and keep a full audit trail.

### 8.2 Architecture

```mermaid
flowchart TD
    Cit["Citizen"] --> Portal["Web portal"]
    Portal --> IdP["National identity provider"]
    Portal --> App["Application service"]
    App --> Rules["Eligibility rules engine"]
    Rules --> RV[("Rules by effective date")]
    App --> Case["Case management"]
    Case --> Ext["Other agencies: tax, population register"]
    Case --> Staff["Caseworker console"]
    Case --> Batch["Overnight batch"]
    Batch --> Pay["Legacy payments system"]
    Pay --> Bank["Bank files"]
    Case --> Notice["Notices by post and online"]
    Case --> Audit[("Audit log")]
```

### 8.3 End-to-end flow

```mermaid
sequenceDiagram
    participant C as Citizen
    participant P as Portal
    participant I as Identity provider
    participant A as Application service
    participant R as Rules engine
    participant B as Batch
    participant Y as Payments
    C->>P: Start application
    P->>I: Verify identity
    I-->>P: Verified
    C->>A: Submit with documents
    A->>R: Evaluate on application date
    R-->>A: Eligible with amount
    A->>A: Create case and audit entry
    B->>A: Nightly export of approved cases
    B->>Y: Payment file
    Y-->>B: Accepted and rejected lines
    A-->>C: Decision notice
```

| Step | State change | What can go wrong |
|---|---|---|
| Identity | Session verified | Identity provider outage; level of assurance too low is accepted |
| Submit | Application `Received` | Partial saves lose data; the form fails with assistive technology |
| Evaluate | Decision made | Wrong rule version applied; boundary dates (the day a rate changes) mishandled |
| Batch | Payment file built | Rerun pays twice; a rejected line is lost; file cut-off missed |
| Notice | Letter or message sent | Wrong amount or wrong appeal deadline in the notice |
| Audit | Entry written | Caseworker changes a decision without a recorded reason |

### 8.4 Test map

| Layer | What it proves | How |
|---|---|---|
| Unit | Eligibility rules with effective dates | Decision tables with the day before, on and after each change |
| Contract | Identity provider and other agencies | Stubs with recorded replies; timeouts |
| Component | Case state and audit | Every decision change produces an audit entry |
| Accessibility | WCAG conformance | Automated checks (axe) plus keyboard and screen-reader checks |
| Integration | Application to batch to payments | Legacy test region with seeded cases |
| Batch | Nightly run correctness | Run twice; assert no double payment; assert rejects are tracked |
| Load | Deadline-day peak | Realistic mix with identity calls; queueing and saved drafts |
| Production | Citizens are paid correctly | Reconciliation of cases, payment file and bank confirmations |

Not tested end to end: every household combination (covered by rule tables) and other agencies' systems beyond the agreed interface.

### 8.5 A traced end-to-end test

1. Set the rule table: limit 20,000 before 1 April and 21,000 from 1 April.
2. Submit applications dated 31 March and 1 April with the same income of 20,500. Assert the first is refused and the second approved, with notices that state the correct reasons.
3. Run the keyboard and axe checks on every page of the journey; assert no blocking violations.
4. Run the nightly batch, then rerun it. Assert one payment per approved case; reject one line and assert the case returns to a work queue.
5. Assert the audit log shows who changed what, when and why for the whole case.

### 8.6 Lessons

- The law changes on a date, so test **every boundary date** and keep old versions of rules for appeals.
- Accessibility is a legal requirement, so run it in the pipeline, not once before launch.
- Legacy batches need idempotency and a reject path; both are rarely specified and often broken.

### 8.7 Inside the eligibility rules engine and payment batch

> The service that carries the most risk in this design, opened up one level (C4 level 3). Names are illustrative.

#### Internals

```mermaid
flowchart TD
    Intake["Application intake"] --> Eval["Evaluator"]
    Loader["Rule loader by effective date"] --> Eval
    Rules[("Rule versions")] --> Loader
    Eval --> Dec[("Decision store")]
    Eval --> Expl["Explanation generator"]
    Expl --> Notice["Notice builder"]
    Dec --> Exp["Batch exporter"]
    Exp --> File["Payment file"]
    File --> Legacy["Legacy payments system"]
    Legacy --> Rej["Reject handler"]
    Rej --> Dec
    Eval --> Aud[("Audit log")]
    Rej --> Aud
```

#### Lifecycle of a case

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Submitted : citizen submits
    Submitted --> UnderReview : documents need checking
    Submitted --> Approved : rules met
    Submitted --> Refused : rules not met
    UnderReview --> Approved : caseworker approves
    UnderReview --> Refused : caseworker refuses
    Approved --> Paid : payment confirmed
    Approved --> PaymentFailed : payment rejected
    PaymentFailed --> Approved : corrected and resubmitted
    Refused --> Appealed : citizen appeals
    Appealed --> Approved : appeal upheld
    Appealed --> Refused : appeal dismissed
```

An appeal is decided with the rules in force on the **application date**, not today's rules.

#### Contracts and data ownership

| Item | Owner or interface | Test |
|---|---|---|
| Rule versions | Policy team, with effective dates | Boundary dates for each change; old versions stay readable |
| Decisions and reasons | Decision store (append-only) | Every decision has a rule version and a reason code |
| Payment file | Batch exporter, format defined by the legacy system | Golden files; one record per approved case |
| Bank confirmations | Legacy system returns accepted and rejected lines | Rejected line returns the case to a work queue |

#### Failure path

```mermaid
sequenceDiagram
    participant B as Batch exporter
    participant L as Legacy payments
    participant R as Reject handler
    participant C as Caseworker queue
    B->>L: Payment file with 1000 lines
    L-->>B: 998 accepted and 2 rejected
    B->>R: Rejected lines
    R->>C: Two cases back to a work queue
    B->>L: Rerun of the same file after a crash
    L-->>B: Duplicate file id so no second payment
```

#### Where the tests attach

- **Evaluator:** decision tables for the day before, on and after each rule change; assert the stated reason.
- **Rule loader:** an application dated in the past uses the old version, even when decided today.
- **Batch exporter:** run twice, one payment per case; kill it halfway and resume.
- **Audit:** every state change and every caseworker override has who, when and why.

## 9. Interview Questions with Answers

### Q1. How would you test an eligibility rules engine when the legislation changes?
**Answer:** I treat the legislation as the specification. I get the rules as decision tables approved by the policy owner, link each row to the clause it implements, and run them as table-driven tests on the rules engine, which is the cheapest layer. A change in law adds effective-dated rows and I test both sides of the change date, plus whether it applies to existing cases or only to new applications, as the law says. Traceability lets me see which tests to change when a clause changes. I then run a few end-to-end journeys to prove the engine is wired in, and compare outputs before and after the change on a large synthetic population to see the effect of the change.

### Q2. How do you test accessibility for a public service?
**Answer:** In layers. Automated scans (axe) in the pipeline on the main pages and components catch regressions. Manual testing covers what tools cannot: keyboard-only completion, screen reader use on the key journeys, zoom and reflow, focus order, meaningful error messages and a timeout that warns and keeps the data. I add content and plain-language review and sessions with users of assistive technology. The target is the legal standard (WCAG AA, Section 508 or EN 301 549 depending on the jurisdiction), and I report issues with the user impact, not only the guideline number.

### Q3. How would you prepare a tax or benefits portal for a deadline-day peak?
**Answer:** Start from last year's busiest day and the forecast, and turn it into load profiles for login, form pages and submission. Test to find the first bottleneck (identity provider, database, a downstream agency), then test degradation: a waiting room, read-only mode, and static fallback pages. Check that dependencies on other agencies fail safely. Rehearse the whole thing well before the deadline, freeze risky changes, and agree monitoring, escalation and rollback with the operations team. Measure the percentage of users who complete the journey, not only response times.

### Q4. What changes when you test in an accredited or air-gapped environment?
**Answer:** Tools and data movement are constrained, change control is slow and the environment may differ from where developers work. I plan for it: package the test framework and dependencies so it runs offline, keep most checks in lower environments where I can run freely, use synthetic data, and reserve the accredited environment for a smaller set of high-value checks. I automate evidence collection (test results with requirement links) because accreditation needs proof, and I schedule time for change approvals in the plan.

### Q5. How do you test with no real citizen data?
**Answer:** With synthetic personas built to cover the awkward cases: a carer acting for someone, twins at one address, a name change, a deceased person, a household that changes mid-claim, a long non-Latin name. A generator produces larger populations with realistic distributions for load and comparison testing. Where realistic values matter, I use masked or de-identified data under the agreed rules, never copies of production. Personas are named and documented so tests and manual testers use the same ones, and test records are clearly marked so they cannot be mistaken for real people.

### Practice prompts (answer aloud)
1. A new law changes the income limit from the first day of next quarter and applies to claims already in progress. Design the tests.
2. A caseworker reports that a citizen's application was approved on the web but rejected when the same data was entered from a paper form. How do you investigate, and what test would have caught it?
