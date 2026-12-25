# SDET Domain: Healthcare

*Last updated: 2026-12-25.*

> Patient safety, HL7/FHIR, patient matching, privacy and audit, and regulated validation. Part of the [SDET Domain Playbook](SDET_Domain_Playbook.md), which has the method for approaching an unfamiliar domain and the cross-domain comparison. Related domains: [Insurance](SDET_Domain_Insurance.md). General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [Vocabulary](#1-vocabulary)
2. [Typical flows](#2-typical-flows)
3. [Top risks](#3-top-risks)
4. [Test scenarios worth having](#4-test-scenarios-worth-having)
5. [Test data and environments](#5-test-data-and-environments)
6. [Example: lab units and critical values](#6-example-lab-units-and-critical-values)
7. [Example: access control, break-the-glass and audit](#7-example-access-control-break-the-glass-and-audit)
8. [Case study: a lab order from the EHR to a critical result](#8-case-study-a-lab-order-from-the-ehr-to-a-critical-result)
9. [Interview Questions with Answers](#9-interview-questions-with-answers)

---

## 1. Vocabulary

| Term | Meaning |
|---|---|
| **EHR / EMR** | Electronic health (medical) record system holding a patient's clinical history. |
| **PHI** | Protected health information: any health data that identifies a person. The core of HIPAA (US). Health data is "special category" data under GDPR (EU). |
| **HIPAA** | US law with a Privacy Rule, a Security Rule and breach-notification duties. Vendors handling PHI sign a business associate agreement (BAA). |
| **HL7 v2** | Older, widely deployed pipe-delimited messages: ADT (admit/discharge/transfer), ORM (orders), ORU (results). |
| **FHIR** | Modern REST/JSON standard with resources such as Patient, Encounter, Observation and MedicationRequest. SMART on FHIR adds OAuth-based app launch. |
| **DICOM** | The standard for medical imaging data and its transfer. |
| **Terminologies** | Coded vocabularies: ICD-10 (diagnoses), SNOMED CT (clinical terms), LOINC (lab tests), RxNorm (drugs), CPT (procedures). |
| **MPI** | Master patient index: links records that belong to the same person across systems. |
| **Interface engine** | Middleware that routes and transforms messages between systems (for example Mirth/NextGen Connect). |
| **SaMD** | Software as a medical device: software whose purpose is itself medical, and regulated as a device. |
| **GxP / CSV** | Good practice rules (clinical, manufacturing, lab) and computer system validation: documented proof that a system does what it should (IQ, OQ, PQ). |
| **21 CFR Part 11** | FDA rules for electronic records and signatures: audit trails, access control, signature integrity. |
| **IEC 62304 / ISO 14971** | Medical-device software lifecycle standard / risk management for medical devices. |
| **Break-the-glass** | Emergency access to a record the user would not normally see, allowed but heavily audited. |

## 2. Typical flows

```
Registration/ADT: Patient registered -> MPI match/merge -> Encounter opened -> ADT messages to downstream systems
Orders and results: Clinician order -> Lab/Radiology -> Result (ORU / FHIR Observation) -> EHR -> Clinician alert if critical
Medication: Prescribe -> Clinical decision support (allergy, interaction, dose checks) -> Pharmacy -> Administration record
Billing: Encounter + codes (ICD-10/CPT) -> Claim -> Payer adjudication -> Remittance
```

## 3. Top risks

| Risk | Why it happens |
|---|---|
| **Patient safety** | Wrong patient, wrong dose, wrong unit, a missed critical result or a missed allergy. These outrank every other risk. |
| **Patient matching** | Duplicate or merged records: two people combined, or one person split in two, from spelling, dates of birth, names and addresses. |
| **Privacy breach** | Over-broad access, unmasked test data, PHI in logs or screenshots, or data sent to the wrong system. |
| **Interoperability variance** | Two systems both say "HL7 v2" or "FHIR" but use different fields, optional elements and local codes. |
| **Terminology mapping** | A local code mapped to the wrong standard code; a unit or reference range mismatch. |
| **Clinical rules** | Interaction and dose-checking rules that fire too often (alert fatigue) or not at all. |
| **Availability** | Downtime of clinical systems has patient impact; failover and "downtime procedures" must work. |
| **Auditability** | Regulated records need who, what, when and why, and records must not be silently altered. |
| **Device and lab integration** | Instruments and monitors send data in vendor formats, with timing and unit quirks. |
| **Migration** | Moving decades of records between EHRs without losing meaning (history, attachments, problem lists). |

## 4. Test scenarios worth having

**Patient identity**
- Exact, near and ambiguous matches: spelling variants, swapped first and last names, missing date of birth, twins, a shared address. Ambiguous cases go to review, not auto-merge.
- Merge and unmerge: downstream systems receive the right ADT messages and nothing is lost or attached to the wrong person.

**Clinical data**
- Results with units and reference ranges, including unit conversion (for example mg/dL to mmol/L), and **critical value** alerts that reach the right clinician within the agreed time.
- Order-to-result round trip: the result attaches to the correct patient, order and encounter, even when messages arrive late or out of order.
- Medication checks: allergy, interaction, duplicate therapy and dose limits by age and weight, with the severity levels the clinical team defined.

**Interoperability**
- HL7 v2 and FHIR messages validated against the profile, the required fields and the code sets, **including malformed and unexpected messages** that real senders produce.
- Round trip through the interface engine with transformation rules, and behaviour on rejected or duplicate messages (acknowledgements and retries).
- FHIR APIs: resource validation against profiles, search parameters, paging, versioning, and OAuth scopes (SMART on FHIR).

**Privacy and access**
- Role-based access: a nurse, a billing clerk and a researcher each see only what policy allows ("minimum necessary").
- Consent: data marked as restricted is hidden or blocked wherever it is shown or shared.
- Break-the-glass is allowed, reason-prompted and audited, and a review report lists it.
- Every access and change is in the audit trail with user, time and action; the trail cannot be edited.

**Regulated validation**
- A requirements-to-tests **traceability matrix**, with test evidence (inputs, outputs, who ran it, when, and approval) kept in a form an auditor can read.
- Change control: a risk-based decision on how much to re-test after each change.
- For software used in medical device **production or quality management** (not the device software itself), the FDA's Computer Software Assurance guidance (final September 2025, revised February 2026) allows the testing effort to follow process risk. Device software still follows IEC 62304 and its own guidance.

**Imaging (DICOM)**
- The study, series and image attach to the right patient and order (modality worklist to archive); a wrong-patient study can be corrected everywhere.
- Orientation and left/right markers, measurements and pixel data survive transfer and compression; very large and partial transfers.
- De-identification covers metadata **and** text burned into the image.

**Telehealth and e-prescribing**
- Patient identity check, consent, and the clinician's licence for the patient's location.
- Poor networks: reconnect, audio-only fallback, and no loss of notes; who can join or record a session.
- A prescription is sent once to the right pharmacy; cancel and change reach it.

**Non-functional**
- Availability and failover rehearsals, performance at clinic start-of-day peaks, and offline or downtime procedures.
- Security: encryption in transit and at rest, session timeouts and penetration tests.

## 5. Test data and environments

- Use **synthetic patients** (generators such as Synthea produce realistic records) or properly **de-identified** data. De-identification must meet the rule you operate under (in the US, HIPAA Safe Harbor or Expert Determination). Do not copy production data to test.
- Keep named scenario patients: twins, a patient with many allergies, a pediatric dose case, a deceased patient, a restricted-consent patient.
- Use an interface engine or a mock to simulate the lab, pharmacy, radiology and device systems, and send **bad** messages on purpose.
- Keep test records visibly marked so they cannot be confused with real patients.

## 6. Example: lab units and critical values

```java
@ParameterizedTest(name = "{0}")
@CsvSource(delimiter = '|', textBlock = """
    # case                    | test        | value | unit   | expectedFlag
    potassium normal          | POTASSIUM   | 4.2   | mmol/L | NORMAL
    potassium critical high   | POTASSIUM   | 6.8   | mmol/L | CRITICAL_HIGH
    glucose normal in mg/dL   | GLUCOSE     | 90    | mg/dL  | NORMAL
    glucose same in mmol/L    | GLUCOSE     | 5.0   | mmol/L | NORMAL
    glucose critical low      | GLUCOSE     | 38    | mg/dL  | CRITICAL_LOW
    """)
void resultFlagDoesNotDependOnTheUnitUsed(String name, String test, BigDecimal value, String unit, String expectedFlag) {
    Observation obs = Observation.of(test, value, unit);
    assertThat(flagger.flag(obs).name()).isEqualTo(expectedFlag);
}

@Test
void unitConversionRoundTrips() {
    BigDecimal mgdl = Units.convert(new BigDecimal("5.5"), "mmol/L", "mg/dL", "GLUCOSE");   // factor about 18.016
    assertThat(mgdl).isCloseTo(new BigDecimal("99.1"), within(new BigDecimal("0.1")));
}
```

The reference ranges and critical limits above are illustrative. The clinical team owns the real values, and the test data should come from them.

## 7. Example: access control, break-the-glass and audit

```java
@Test
void restrictedRecordRequiresBreakTheGlassAndIsAudited() {
    Patient p = patients.createRestricted();

    assertThat(api.as("nurse-unrelated-unit").getPatient(p.id())).hasStatus(403);

    Response r = api.as("nurse-unrelated-unit").breakTheGlass(p.id(), "Emergency admission, unconscious patient");
    assertThat(r).hasStatus(200);

    AuditEntry entry = audit.latestFor(p.id());
    assertThat(entry.user()).isEqualTo("nurse-unrelated-unit");
    assertThat(entry.action()).isEqualTo("BREAK_THE_GLASS_READ");
    assertThat(entry.reason()).contains("Emergency admission");
    assertThat(audit.tryModify(entry.id())).isEqualTo(Result.DENIED);      // the trail is append-only
    assertThat(reports.breakTheGlassReview()).anyMatch(e -> e.patientId().equals(p.id()));
}
```

## 8. Case study: a lab order from the EHR to a critical result

> A **composite reference architecture** built from common industry patterns, not any one organisation's system. Names and numbers are illustrative.

### 8.1 Context

A hospital orders lab tests in its electronic health record (EHR). The order travels through an interface engine to the laboratory information system (LIS), the lab analyzes the sample, and the result returns to the EHR. A critical result (for example very high potassium) must reach a clinician fast. Every access to the record is audited, and a wrong patient or wrong unit can harm someone.

### 8.2 Architecture

```mermaid
flowchart TD
    Clin["Clinician in the EHR"] --> EHR["EHR application"]
    EHR --> MPI["Patient index (MPI)"]
    EHR --> IE["Interface engine"]
    IE -- "HL7 v2 ORM order" --> LIS["Laboratory system"]
    LIS --> Analyzer["Lab analyzers"]
    Analyzer --> LIS
    LIS -- "HL7 v2 ORU result" --> IE
    IE --> EHR
    EHR --> Alert["Critical result alerting"]
    Alert --> Pager["Pager or secure message"]
    EHR --> Audit[("Audit log")]
    IE --> FHIR["FHIR API for portal and apps"]
```

### 8.3 End-to-end flow

```mermaid
sequenceDiagram
    participant D as Clinician
    participant E as EHR
    participant I as Interface engine
    participant L as Lab system
    participant A as Alerting
    D->>E: Order potassium for patient P
    E->>I: ORM order message
    I->>L: Order transformed and routed
    L-->>I: ACK
    L->>L: Analyze sample
    L->>I: ORU result 6.8 mmol per L
    I->>E: Result with units and reference range
    E->>A: Value above critical limit
    A->>D: Alert with acknowledgment required
    E->>E: Write audit entries
```

| Step | State change | What can go wrong |
|---|---|---|
| Order | Order `Placed` | Wrong patient (duplicate record, merge error); missing allergy or encounter data |
| Transform | HL7 mapped | Field mapped to the wrong segment; character encoding mangles names |
| Result | Result `Final` | Units differ (mg/dL vs mmol/L); decimal point lost; a corrected result does not replace the old one |
| Alert | Alert raised | Critical limit wrong for the age group; alert lost when the pager is down |
| Access | Audit entry | Break-the-glass access is not logged; staff see records they should not |

### 8.4 Test map

| Layer | What it proves | How |
|---|---|---|
| Unit | Unit conversion, reference ranges, critical limits | Table-driven by test code, age and sex |
| Contract | HL7 and FHIR message structure | Validate against profiles; golden messages |
| Component | Interface engine mappings and retries | Send valid, malformed and duplicate messages |
| Integration | EHR, engine and lab simulator | Lab simulator returning normal, critical, corrected and late results |
| E2E | Order to result to alert for a few journeys | Synthetic patients only; never real PHI |
| Safety and compliance | Audit, access control, validation evidence | Traceability from requirement to test (regulated validation) |
| Production | Messages are flowing | Interface queue depth and result latency alerts |

Not tested end to end: every mapping and reference range (covered by table tests) and vendor EHR or analyzer internals, which their suppliers validate. Record the risk decision, since auditors will ask.

### 8.5 A traced end-to-end test

1. Create a synthetic patient with two similar names in the patient index (a near-duplicate).
2. Order potassium for the intended patient. Assert the order reaches the lab with the right patient identifiers.
3. Have the lab simulator return 6.8 mmol/L, then a **corrected** result 4.8 a minute later.
4. Assert the EHR shows the corrected value as current and keeps the first as superseded.
5. Assert the 6.8 result raised a critical alert that required acknowledgment, and the alert went to the right clinician.
6. Assert audit entries exist for each view, including one break-the-glass access with its reason.

### 8.6 Lessons

- Risk is physical: rank tests by patient harm first, then by likelihood.
- Units and patient identity are the highest-value test areas.
- Sandboxes of vendor EHRs rarely behave like production; keep your own simulator and use synthetic data only.

### 8.7 Inside the interface engine

> The service that carries the most risk in this design, opened up one level (C4 level 3). Names are illustrative.

#### Internals

```mermaid
flowchart TD
    In["Inbound listener: MLLP or HTTPS"] --> Parse["HL7 parser and validator"]
    Parse --> Match["Patient identity check"]
    Match --> Map["Field mapping and unit rules"]
    Map --> Route["Router"]
    Route --> Out["Outbound sender"]
    Out --> Dest["Lab, EHR or other system"]
    Parse --> DLQ["Dead-letter queue"]
    Out --> Retry["Retry with backoff"]
    Retry --> DLQ
    Route --> Aud[("Audit log")]
    Q[("Persistent message queue")] --- Route
```

#### Lifecycle of a message

```mermaid
stateDiagram-v2
    [*] --> Received
    Received --> Rejected : parse or validation error
    Received --> Queued : stored durably
    Queued --> Mapped : fields transformed
    Mapped --> Sent : delivered to destination
    Sent --> Acknowledged : ACK received
    Sent --> Retrying : ACK missing
    Retrying --> Sent : resend
    Retrying --> DeadLettered : retries exhausted
    Acknowledged --> [*]
    Rejected --> [*]
```

A message is stored before it is acknowledged to the sender, so a crash cannot lose it.

#### Contracts and data ownership

| Item | Owner or interface | Test |
|---|---|---|
| Orders and results | Source systems (EHR, lab) | Golden messages per type and version |
| Mapping rules | Interface engine configuration | Table of source field to target field, including units |
| Patient identifiers | Patient index | Wrong-patient and merged-patient scenarios |
| Audit trail | Interface engine | Each message and each failure leaves an entry |

#### Failure path

```mermaid
sequenceDiagram
    participant L as Lab system
    participant I as Interface engine
    participant E as EHR
    L->>I: Result ORU 6.8 mmol per L
    I->>E: Mapped result
    E-->>I: ACK lost
    I->>E: Resend same message id
    E->>E: Duplicate message id ignored
    L->>I: Corrected result 4.8
    I->>E: Corrected result replaces the first
```

#### Where the tests attach

- **Parser:** malformed segments, unexpected encodings, very long fields and unusual characters in names.
- **Mapper:** every unit and reference-range mapping; a unit change must never pass silently.
- **Retry and dead letter:** destination down for hours; no message is lost or applied twice.
- **Ordering:** a corrected result arriving before the original must still end as the current value.

## 9. Interview Questions with Answers

### Q1. How would you test a patient-matching (MPI) feature?

**Answer:** Wrong matches are patient-safety defects in both directions: merging two people, or splitting one. I build a labelled set of pairs with known ground truth: spelling variants, swapped names, missing dates of birth, twins, shared addresses, transliteration and typos. I measure false merges and false splits, and require ambiguous cases to go to human review and not auto-merge. I test merge and unmerge too: downstream systems get the right messages and no data stays attached to the wrong person. Test data is synthetic.

### Q2. How do you test HL7 or FHIR integrations?

**Answer:** At the message level and the behaviour level. I validate messages against the profile and the required code sets, and I send what real senders actually produce: optional fields missing, local codes, duplicate or out-of-order messages, and malformed segments. Through the interface engine I check transformations, acknowledgements, retries and dead-letter handling. For FHIR APIs I validate resources against profiles, test search, paging and versioning, and check OAuth scopes. The key point is that "supports HL7" or "supports FHIR" does not mean two systems interoperate, so each connection needs its own tests.

### Q3. What changes when you test software in a regulated clinical environment (GxP, Part 11, medical device)?

**Answer:** Testing produces evidence. I tie each requirement to tests through a traceability matrix, keep results an auditor can read (inputs, outputs, who ran it, when, approval), and follow change control with a risk-based decision about how much to re-test. Features like audit trails, access control and electronic signatures are requirements, and I test them as such. For device software, the lifecycle (IEC 62304) and risk management (ISO 14971) drive how deep testing goes: higher patient risk means more rigour. I would still automate, but the automation has to be validated and its output kept as records.

### Q4. How do you test privacy and access control in a healthcare system?

**Answer:** I test the policy, not just the login. Role-based cases show that a nurse, a billing clerk and a researcher see only what they should (minimum necessary). Consent and restricted records are hidden everywhere they could appear: search, exports, APIs and reports. Break-the-glass is allowed but needs a reason, and it is audited and reviewed. The audit trail is append-only and complete. I also check logs, error messages, screenshots and test data for PHI, and use synthetic or properly de-identified data.

### Q5. How would you test clinical decision support, such as drug interaction alerts?

**Answer:** The clinical team owns the rules, so I ask for them in a form I can turn into a decision table, with severity levels. I test positive and negative cases, age and weight dose limits, allergy and duplicate therapy, and the boundaries of each threshold. I also test **alert fatigue**: how many alerts fire for a normal prescription set, since an over-firing rule gets ignored. Rule changes need regression, because a small edit can silence an important alert. I would involve a clinician in reviewing the test cases and the results.

### Practice prompts (answer aloud)

1. Two patients' records were merged by mistake. How do you find the impact, and what should the tests have covered?
2. Design the test approach for changing the unit in which a lab reports glucose.
