# SDET Testing Fundamentals

*Last updated: 2026-12-25.*

The ideas every testing interview and every test review rests on: which tests to
write, how to derive them, and how to talk about what you find. Examples use a
flight and hotel booking site.

## Table of Contents

- [1. Core Vocabulary](#1-core-vocabulary)
- [2. Testing Principles](#2-testing-principles)
- [3. Software Testing Life Cycle (STLC)](#3-software-testing-life-cycle-stlc)
- [4. Levels and Types of Testing](#4-levels-and-types-of-testing)
- [5. Test Design Techniques](#5-test-design-techniques)
- [6. Writing Test Cases](#6-writing-test-cases)
- [7. Exploratory Testing](#7-exploratory-testing)
- [8. Defects: Reports, Life Cycle, Severity and Priority](#8-defects-reports-life-cycle-severity-and-priority)
- [9. Traceability, Coverage and Exit Criteria](#9-traceability-coverage-and-exit-criteria)
- [10. Interview Questions with Answers](#10-interview-questions-with-answers)

---

## 1. Core Vocabulary

| Term | Meaning | Example |
|---|---|---|
| **Error (mistake)** | A person gets something wrong | A developer reads "up to 9 passengers" as "under 9" |
| **Defect (bug, fault)** | The flaw that mistake leaves in the product | `if (passengers < 9)` |
| **Failure** | The wrong behaviour you observe when the flaw runs | Booking 9 seats is refused |
| **Verification** | Are we building the product right? Checks work against its specification | Reviews, static analysis, tests against requirements |
| **Validation** | Are we building the right product? Checks it meets the user's need | Acceptance testing, usability sessions, beta |
| **Quality assurance (QA)** | Improving the process so defects are not made | Definition of done, review rules |
| **Quality control (QC)** | Examining the product to find defects | Running tests |

A defect can exist for years without a failure, if nothing reaches that code with that data.

## 2. Testing Principles

The seven principles from the ISTQB foundation syllabus:

1. **Testing shows the presence of defects, not their absence.** A green suite means the checks you wrote passed.
2. **Exhaustive testing is impossible.** Choose by risk and technique.
3. **Early testing saves time and money.** A wrong requirement is cheapest to fix before code exists.
4. **Defects cluster together.** A module with many past bugs deserves more testing.
5. **Tests wear out.** The same tests stop finding new defects, so revise them.
6. **Testing is context dependent.** A payment service and a marketing page need different depth.
7. **Absence-of-defects fallacy.** Software with no known bugs can still be useless to its users.

## 3. Software Testing Life Cycle (STLC)

| Phase | What you do | Output |
|---|---|---|
| Requirement analysis | Question the story, find gaps, decide what is testable | Questions, acceptance criteria |
| Planning | Scope, risks, effort, environments, entry and exit criteria | Test plan |
| Design | Derive cases and data with the techniques in [section 5](#5-test-design-techniques) | Test cases, data |
| Environment setup | Deploy, seed data, check access | A smoke-tested environment |
| Execution | Run, log defects, retest fixes, run regression | Results, defect reports |
| Closure | Report against exit criteria, record lessons | Summary report |

In agile teams these are not separate stages of a project. They happen for each story, often within days. **SDLC** is the life cycle of the whole product; **STLC** is the testing work inside it. Test strategy and test plan are explained in [Framework Design 1](SDET_Framework_Design.md#1-test-strategy).

## 4. Levels and Types of Testing

**Levels** say how much of the system is under test: unit, integration, system, acceptance. **Types** say what you are checking: functional or non-functional. Any type can run at any level. For pyramid, trophy and honeycomb shapes, see [Framework Design 1.1](SDET_Framework_Design.md#11-test-levels-pyramid-trophy-and-honeycomb).

| Run | Question it answers | Scope | When |
|---|---|---|---|
| **Smoke** | Is this build stable enough to test at all? | Broad and shallow: the critical paths | Every new build or deployment |
| **Sanity** | Does this specific change behave sensibly? | Narrow and focused on one area | After a small fix or change |
| **Retest (confirmation)** | Is the reported defect fixed? | The failing case | After a fix |
| **Regression** | Did the change break something that worked? | Existing behaviour, chosen by risk | After any change, and before release |

Teams use "smoke" and "sanity" loosely. In an interview, give the distinction and say that you follow the team's definition.

| Also useful | Meaning |
|---|---|
| **Black-box** | Designed from behaviour and requirements, without reading the code |
| **White-box** | Designed from the code's structure: statements, branches, paths |
| **Grey-box** | Black-box tests informed by knowledge of the design, database or logs |
| **Static** | Examining without running: reviews, linting, static analysis |
| **Dynamic** | Running the software and observing it |

## 5. Test Design Techniques

### 5.1 Equivalence Partitioning

Split the inputs into groups the system should treat the same way, then test one value from each. A booking accepts **1 to 9 passengers**:

| Partition | Valid? | Representative |
|---|---|---|
| Less than 1 | No | 0 |
| 1 to 9 | Yes | 4 |
| More than 9 | No | 15 |
| Not a whole number | No | 2.5 |
| Empty | No | (blank) |

Test invalid partitions **one at a time**. If two inputs are invalid at once, the first rejection hides whether the second is checked.

### 5.2 Boundary Value Analysis

Defects gather at the edges, where `<` is written for `<=`. For the range 1 to 9:

- **Two-value:** 0, 1, 9, 10 (each boundary and its neighbour in the next partition).
- **Three-value:** 0, 1, 2, 8, 9, 10 (each boundary and both neighbours).

Look for hidden boundaries too: maximum field length, midnight, month end, 29 February, time-zone changes, page size, and zero items.

### 5.3 Decision Tables

Use these when the outcome depends on a **combination** of conditions. Rule for a free cancellation: the fare is refundable and it is more than 24 hours before departure, or the airline cancelled the flight.

| Condition | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Airline cancelled | Y | N | N | N |
| Fare refundable | - | Y | Y | N |
| More than 24 h before departure | - | Y | N | - |
| **Free cancellation** | **Yes** | **Yes** | **No** | **No** |

`-` means the condition does not change the result. Start with all combinations (2 to the power of the number of conditions), then merge columns that differ only in an irrelevant condition. Writing the table often exposes a case nobody specified: here, ask what happens at exactly 24 hours.

### 5.4 State Transition Testing

Use this when the response depends on what happened before.

```mermaid
stateDiagram-v2
    [*] --> Held
    Held --> Paid: pay
    Held --> Expired: timeout
    Paid --> Ticketed: issue
    Paid --> Refunded: issue fails
    Ticketed --> Cancelled: cancel
    Cancelled --> Refunded: refund
```

| From \ Event | pay | timeout | issue | issue fails | cancel | refund |
|---|---|---|---|---|---|---|
| **Held** | Paid | Expired | ✗ | ✗ | ✗ | ✗ |
| **Paid** | ✗ | ✗ | Ticketed | Refunded | ✗ | ✗ |
| **Ticketed** | ✗ | ✗ | ✗ | ✗ | Cancelled | ✗ |
| **Cancelled** | ✗ | ✗ | ✗ | ✗ | ✗ | Refunded |

Cover every valid transition, then try the ✗ cells: paying twice, ticketing an expired hold, refunding before cancelling. The empty cells are where serious defects live. The table also raises a question to take back to the product owner: can a paid booking be cancelled before it is ticketed?

### 5.5 Pairwise (All-Pairs) Testing

Many defects are triggered by one value or an interaction of two. Pairwise testing covers **every pair of values** at least once, with far fewer cases than every combination.

Three settings: browser (Chrome, Firefox, Safari), currency (USD, EUR), user (guest, member). All combinations: 3 × 2 × 2 = 12. All pairs need only 6:

| # | Browser | Currency | User |
|---|---|---|---|
| 1 | Chrome | USD | guest |
| 2 | Chrome | EUR | member |
| 3 | Firefox | USD | member |
| 4 | Firefox | EUR | guest |
| 5 | Safari | USD | guest |
| 6 | Safari | EUR | member |

Generate larger sets with a tool such as PICT or `allpairspy`. Add by hand any combination that carries high risk, and exclude impossible ones. Pairwise can miss a defect that needs three values together.

### 5.6 Error Guessing

Use experience of what usually breaks: empty and very long input, leading spaces, apostrophes and emoji, double-clicking Pay, the back button after submitting, two tabs, a lost connection, an expired session.

### 5.7 Which Technique When

| The behaviour depends on | Use |
|---|---|
| A range or category of one input | Partitioning and boundaries |
| A combination of business rules | Decision table |
| History or status | State transition |
| Many independent settings | Pairwise |
| Unknowns and weak requirements | Exploratory testing and error guessing |

White-box coverage measures how much code your tests ran: **statement** coverage (each line), **branch** coverage (each outcome of each decision). Coverage shows what was never run; it does not show that the checks were good. See [mutation testing](SDET_Framework_Design.md#1015-mutation-testing-testing-the-tests).

## 6. Writing Test Cases

A **test scenario** is what to test ("cancel a booking"). A **test case** is how, with data and an expected result.

| Field | Example |
|---|---|
| ID and title | BK-014: free cancellation just over 24 h before departure |
| Requirement | Story BK-7, criterion 2 |
| Preconditions | Ticketed refundable booking departing in 24 h 5 min |
| Steps | 1. Open the booking. 2. Select Cancel. 3. Confirm. |
| Expected result | Status is Cancelled, fee is 0, full refund is created |

Good cases check **one thing**, do not depend on another case's leftovers, state an expected result precise enough that two people agree on pass or fail, and check the data behind the screen, not only the message.

## 7. Exploratory Testing

Learning, designing and running tests at the same time, guided by what you just saw. It is not random clicking.

- **Charter:** "Explore *payment retry* with *slow and dropped connections* to discover *duplicate charges*."
- **Time box:** 60 to 90 minutes.
- **Notes:** what you tried, what you saw, what you did not get to.
- **Debrief:** raise defects and questions, and turn the important checks into automated tests.

## 8. Defects: Reports, Life Cycle, Severity and Priority

### 8.1 A Good Defect Report

- **Title:** what fails, where, under which condition.
- **Environment:** build, browser or device, test account.
- **Steps to reproduce:** numbered and minimal.
- **Expected** and **actual** result, with the source of the expectation.
- **Evidence:** screenshot, request and response, log lines, trace ID. Remove secrets and personal data.
- **Frequency:** always, or 3 of 10 attempts.
- **Severity**, with the user or business impact.

### 8.2 Defect Life Cycle

```mermaid
stateDiagram-v2
    [*] --> New
    New --> Triaged: confirmed
    New --> Rejected: not a bug, duplicate
    Triaged --> InProgress: assigned
    Triaged --> Deferred: later release
    InProgress --> Fixed
    Fixed --> Retest: deployed
    Retest --> Closed: passes
    Retest --> Reopened: still fails
    Reopened --> InProgress
    Deferred --> Triaged
```

Names differ between trackers. What matters: each state has an owner, a fix is closed only after it is verified in a deployed build, and a rejected or deferred defect records why.

### 8.3 Severity and Priority

**Severity** is how badly the defect affects the system or user. **Priority** is how soon the team should fix it. The tester usually proposes severity; priority is a business decision made at triage.

| | High priority | Low priority |
|---|---|---|
| **High severity** | Payment is charged but no booking is created | A crash on a browser almost no customer uses |
| **Low severity** | The company name is misspelled on the home page | A small alignment issue on a rarely used settings page |

## 9. Traceability, Coverage and Exit Criteria

A **requirements traceability matrix (RTM)** links each requirement to its tests and defects:

| Requirement | Test cases | Result | Open defects |
|---|---|---|---|
| Passenger limit | BK-001 to BK-006 | 6 passed | None |
| Free cancellation | BK-012 to BK-016 | 4 passed, 1 failed | D-231 |
| Refund email | None | Not tested | Gap |

It shows untested requirements and what a change affects. In practice this is often a link from each test to its ticket rather than a spreadsheet.

**Exit criteria** say when testing is enough, for example: critical paths passed, no open critical or high defects (or each accepted in writing), and known gaps listed. See [quality gates](SDET_Framework_Design.md#14-entry-and-exit-criteria-and-quality-gates).

## 10. Interview Questions with Answers

### 10.1 What is the difference between smoke and sanity testing?
Smoke is a broad, shallow check that a build is worth testing. Sanity is a narrow check that a particular change behaves sensibly.

### 10.2 What is the difference between severity and priority? Give an example where they differ.
Severity is impact; priority is urgency. A misspelled company name on the home page is low severity and high priority.

### 10.3 How would you test a field that accepts ages 18 to 60?
Partitions: below 18, 18 to 60, above 60, non-numeric, empty. Boundaries: 17, 18, 60, 61 (add 19 and 59 for three-value). Then ask whether decimals are allowed and how age is calculated on a birthday.

### 10.4 When would you use a decision table instead of boundary values?
When the outcome depends on several conditions together. Boundary values examine the edges of one condition.

### 10.5 How do you test when the requirements are incomplete?
Write down assumptions and questions, confirm them with the product owner, explore the feature, compare with the existing behaviour, and record what you could not verify.

### 10.6 A developer says "it works on my machine". What do you do?
Compare build, configuration, data, browser and account. Give minimal steps and evidence, reproduce it together, and keep it open until it passes where it failed.

### 10.7 What do you do when there is not enough time to test everything?
Rank by likelihood and impact, cover the highest risks first, and tell the decision maker what will not be tested so that the risk is accepted knowingly.

### 10.8 Can testing prove that software has no defects?
No. It can show that defects exist and reduce the risk of undiscovered ones.

### Practice prompts (answer aloud)

1. Build a decision table for a promo code: valid code, minimum spend met, first order.
2. Draw the states of a user account and list five invalid transitions.
3. Write a defect report for a double charge after pressing Pay twice.
