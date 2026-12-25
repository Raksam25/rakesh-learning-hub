# SDET Domain: Automotive, IoT and Embedded

*Last updated: 2026-12-25.*

> Software that runs on devices: safety-critical control units, connected vehicles, sensors and fleets. Hardware-in-the-loop testing, real-time behaviour, over-the-air updates, unreliable connectivity, security and scale. Part of the [SDET Domain Playbook](SDET_Domain_Playbook.md), which has the method for approaching an unfamiliar domain and the cross-domain comparison. Related domains: [Healthcare](SDET_Domain_Healthcare.md) (regulated device software), [Logistics](SDET_Domain_Logistics.md) (telematics and tracking), [SaaS](SDET_Domain_SaaS.md) (fleet and cloud back-ends). General technique is in [SDET_Automation_Reference.md](SDET_Automation_Reference.md), [SDET_NonFunctional_Testing.md](SDET_NonFunctional_Testing.md) and [SDET_Quality_Leadership.md](SDET_Quality_Leadership.md).

## Table of Contents
1. [Vocabulary](#1-vocabulary)
2. [Lifecycles and test levels](#2-lifecycles-and-test-levels)
3. [Top risks](#3-top-risks)
4. [Test scenarios worth having](#4-test-scenarios-worth-having)
5. [Test strategy](#5-test-strategy)
6. [Example: power loss at every step of a firmware update](#6-example-power-loss-at-every-step-of-a-firmware-update)
7. [Example: duplicate and out-of-order telemetry](#7-example-duplicate-and-out-of-order-telemetry)
8. [Case study: an over-the-air update campaign for a vehicle fleet](#8-case-study-an-over-the-air-update-campaign-for-a-vehicle-fleet)
9. [Interview Questions with Answers](#9-interview-questions-with-answers)

---

## 1. Vocabulary

| Term | Meaning |
|---|---|
| **ECU** | Electronic control unit: an embedded computer in a vehicle (engine, brakes, infotainment, body control). A modern car has dozens. |
| **CAN / LIN / Automotive Ethernet** | In-vehicle networks. A CAN bus carries short signal frames between ECUs; LIN is a cheaper, slower bus; Ethernet carries high-bandwidth data. |
| **AUTOSAR** | A standard software architecture for ECUs, with a classic and an adaptive platform. |
| **UDS / OBD-II / DTC** | Diagnostic protocols (UDS is ISO 14229) and the on-board diagnostics port; a DTC is a stored diagnostic trouble code. |
| **ISO 26262 / ASIL** | The functional safety standard for road vehicles; ASIL A to D are the safety integrity levels, D being the strictest. |
| **SOTIF** | Safety of the intended functionality: hazards from a feature working as designed but in situations it was not designed for. |
| **ISO/SAE 21434, UNECE R155 and R156** | Vehicle cybersecurity engineering, and the regulations requiring a cybersecurity management system (R155) and software update management (R156). |
| **ASPICE** | Automotive SPICE: a process assessment model that requires traceability from requirements to tests. |
| **MIL / SIL / PIL / HIL** | Model, software, processor and hardware in the loop: running the control logic against a simulated environment at increasing fidelity. |
| **OTA** | Over-the-air update of firmware or software. |
| **Bootloader / secure boot / A/B slots** | The first code that runs and loads the image / verifying a signed image before running it / two firmware slots so a failed update can fall back to the old one. |
| **MQTT / CoAP / LwM2M / BLE / LoRaWAN / Matter** | Common IoT protocols and networks for messaging and device management. |
| **Device twin / shadow** | A cloud copy of a device's state and desired configuration, synchronized when the device is online. |
| **Fleet** | All the deployed devices, from hundreds to millions. |
| **Watchdog** | A timer that resets the device if the software stops responding. |
| **RTOS / jitter / deadline** | A real-time operating system, and the variation and limits in how quickly a task must respond. |

## 2. Lifecycles and test levels

```
Device:   Manufacture + provision (keys, certificates) -> Onboard / claim -> Configure
          -> Operate (telemetry, commands) -> Update (OTA, staged) -> Monitor / diagnose
          -> Decommission (revoke, wipe, resale)
```

| Level | What runs | Fidelity | Cost and speed |
|---|---|---|---|
| **Unit (host)** | Code on a developer machine with the hardware layer faked | Low | Cheapest, fastest |
| **MIL** | The control model against a simulated plant | Low to medium | Cheap, early |
| **SIL** | The real code compiled for the host against a simulation | Medium | Cheap, scalable in CI |
| **PIL** | The code on the target processor, simulated environment | Medium to high | Moderate |
| **HIL** | The real ECU or device on a bench, with simulated inputs (signals, sensors, buses) and measured outputs | High | Expensive, limited benches |
| **Vehicle / field** | The real vehicle or deployed devices, test track, soak tests, pilot fleet | Highest | Slowest, costliest |

The aim is to catch each defect at the **cheapest level that can show it**, and to keep the expensive levels for what only they can show: timing on real hardware, electrical behaviour, and the interaction of real components.

## 3. Top risks

| Risk | Why it happens |
|---|---|
| **Safety hazards** | A defect in braking, steering, a battery controller or a medical or industrial device can injure people. The most important risk, and the one that sets the rigour of everything else. |
| **Timing and real-time behaviour** | Deadlines, jitter, priority inversion, watchdog resets; defects that appear only under load or in a particular order of events. |
| **Update failure** | Power loss or a dropped connection mid-update, an incompatible version between components, a corrupt image, or a rollback that does not work. A failed update can leave devices unusable ("bricked"). |
| **Hardware and variant explosion** | Many hardware revisions, calibrations, regions and option packages; a bug that appears on one combination only. |
| **Unreliable connectivity** | Intermittent links, long latency, devices offline for days, and **reconnect storms** when a million devices return at once. |
| **Duplicate, late and out-of-order data** | Messaging with at-least-once delivery, buffered uploads, device clocks that drift. |
| **Security** | Unauthenticated commands, weak keys, expired certificates, exposed debug ports, replay and fuzzing attacks on buses and radios. |
| **Resource limits** | Small memory and flash (with wear), battery life, thermal limits. |
| **Simulation gap** | The simulator is not the real world; sensors are noisy, wiring and temperature matter. |
| **Limited observability** | No debugger in the field, scarce logs, and data costs on cellular links. |
| **Long lifetimes** | A vehicle or a sensor may run for 10 to 15 years, so backward compatibility and long-term support matter. |
| **Integration across suppliers** | ECUs and modules from different vendors with interface specifications that differ in practice. |
| **Compliance** | Homologation and standards (ISO 26262, R155 and R156, regional rules), with evidence required. |

## 4. Test scenarios worth having

**Functional and safety (HIL and SIL)**
- **Requirements-based tests** for every software requirement, with boundary values (a sensor at its minimum, maximum and just outside), and **traceability** from requirement to test to result.
- **State and mode logic:** ignition on and off, sleep and wake, degraded and limp-home modes, transitions between modes in every legal and illegal order.
- **Timing:** the response to an input occurs within its limit (for example, within a stated number of milliseconds) under normal and peak bus load.
- **Fault injection:** a sensor short or open circuit, a lost or corrupted CAN frame, bus-off, a message arriving late or twice, supply voltage drops and brown-outs; the system must reach a **safe state** and set the correct diagnostic code.
- **Diagnostics:** codes are set and cleared at the right time, freeze-frame data is correct, and UDS services behave according to the specification.

**Software quality**
- **Host unit tests** with the hardware abstraction faked, **static analysis** (for example MISRA C rules) and structural coverage, with the metrics the safety level requires (the standard calls for stricter coverage at higher integrity levels, up to MC/DC for the highest).
- Builds for **every target variant** in CI, and a regression set chosen by the component that changed.

**Over-the-air updates**
- Success path, and an update interrupted at **every step** (download, verification, writing the inactive slot, switching slot, first boot); the device must always end up running a valid image (see section 6).
- Signature and integrity checks (a tampered or unsigned image is refused), **downgrade protection**, resume of an interrupted download, an update blocked on low battery or while moving, and version compatibility between components.
- **Staged rollout:** a small group first, health checks and automatic halt, and rollback of the fleet.

**IoT and connectivity**
- **Provisioning and onboarding:** credentials injected securely, a device claimed once, a stolen or cloned identity rejected, and decommissioning that revokes access.
- **Offline behaviour:** buffering while disconnected, ordered upload on reconnect, and bounded storage when the buffer fills.
- **Reconnect storms:** exponential back-off with jitter so devices do not return all at once; the back end copes with the surge.
- **Messaging semantics:** with at-least-once delivery (MQTT QoS 1) duplicates and reordering are normal, so the handler is idempotent and uses sequence numbers or timestamps (see section 7).
- **Commands:** timeouts, retries, acknowledgements, a command sent to an offline device, and conflicts between the cloud's desired state and the device's reported state.
- **Clocks:** devices with a wrong or reset time; validity checks for certificates and tokens that depend on time.

**Security**
- Secure boot, signed firmware, locked debug ports, certificate rotation and expiry, replay of captured commands, and **fuzzing** of protocols (CAN, BLE, MQTT payloads).
- Data privacy: location and driver data, retention, consent and deletion.

**EV charging**
- Protocols: charger to back end (OCPP), vehicle to charger (ISO 15118, including Plug and Charge) and between operators (OCPI). Test the versions deployed in the field.
- A charger offline during a session: local authorization, buffered meter values, and one transaction billed once after reconnect.
- Power loss or reboot mid-session, a stuck connector, remote start and stop, smart-charging power limits, and meter values that reconcile with the invoice.

**Cyber Resilience Act** (EU)
- For connected products in scope, manufacturers have had to report actively exploited vulnerabilities and severe incidents since 11 September 2026, including for products already on the market; the main requirements apply from 11 December 2027. Test that you can detect, identify affected versions, patch and report.
- Some sectors are excluded because they have their own rules: type-approved road vehicles (R155) and medical devices, for example. Confirm which applies.

**Scale and non-functional**
- **Fleet simulation:** tens or hundreds of thousands of simulated devices against the back end for connection, telemetry and update load.
- **Soak and environmental tests:** long runs for memory leaks and flash wear, temperature, vibration and electromagnetic compatibility chambers.
- Battery and power consumption profiles, and data usage on cellular links.

## 5. Test strategy

| Layer | Approach |
|---|---|
| **Host and SIL** | The bulk of functional and regression tests, run in CI on every change, because they scale cheaply. |
| **HIL** | Safety-relevant and timing-relevant scenarios on benches. Automate the bench: flash the build, run the scenario catalogue, collect the signals and results. Schedule the limited benches like a shared resource. |
| **Hardware farm in CI** | A rack of real devices or boards with automated flashing, power control and serial capture, so every merge can run a smoke test on real hardware. |
| **Vehicle and field** | Test track and pilot fleets for what cannot be simulated; collect telemetry to compare against simulation. |
| **Back end** | Device simulators, contract tests for protocols and APIs, load tests with fleet-sized profiles. |
| **Security** | Threat analysis feeds test cases; fuzzing and penetration tests; verify the update and key-management chain end to end. |
| **Safety evidence** | Traceability from requirement to test to result, coverage reports, independence of review as the standard requires. |
| **Production** | Staged rollouts, health telemetry, shadow-mode comparison of a new algorithm against the old one on live data, and quick halt and rollback. See [SDET_Observability.md](SDET_Observability.md). |

## 6. Example: power loss at every step of a firmware update

```java
enum UpdateStep { DOWNLOAD, VERIFY_SIGNATURE, WRITE_INACTIVE_SLOT, SWITCH_SLOT, FIRST_BOOT }

@ParameterizedTest
@EnumSource(UpdateStep.class)
void powerLossAtAnyStepNeverLeavesTheDeviceUnbootable(UpdateStep step) {
    Device device = fleet.newDevice("fw-1.0.0");
    ota.start(device, "fw-1.1.0");

    device.cutPowerDuring(step);                // the simulator or the bench power switch removes power mid-step
    device.powerOn();

    assertThat(device.firmwareVersion()).isIn("fw-1.0.0", "fw-1.1.0");     // old or new, never a mix
    assertThat(device.isHealthy()).isTrue();                              // it boots and answers a self-test
    if (device.firmwareVersion().equals("fw-1.1.0")) {
        assertThat(device.activeSlotMarkedGood()).isTrue();               // the new image is confirmed, not just booted
    }
    assertThat(ota.statusOf(device)).isIn(UpdateStatus.COMPLETED, UpdateStatus.ROLLED_BACK, UpdateStatus.RETRY_PENDING);
}
```

The test runs on a simulator in CI and on a bench with a controllable power supply for the final check. Add a case that corrupts one byte of the image and expects refusal, and another that offers an older version and expects downgrade protection to refuse it.

## 7. Example: duplicate and out-of-order telemetry

```python
def msg(device, seq, temp):
    return {"device_id": device, "seq": seq, "temperature_c": temp}

def test_duplicate_and_late_messages_do_not_corrupt_the_series(ingest, store):
    ingest(msg("d1", seq=2, temp=21.5))
    ingest(msg("d1", seq=1, temp=21.0))        # arrives late: it was buffered while the device was offline
    ingest(msg("d1", seq=2, temp=21.5))        # delivered twice (at-least-once messaging)

    readings = store.readings("d1")
    assert [r.seq for r in readings] == [1, 2]          # ordered by sequence, duplicates removed
    assert store.latest("d1").seq == 2                  # the late message did not overwrite the newer one
    assert store.alerts("d1") == []                     # and did not trigger a false "device offline" alert
```

The same pattern as the event handling in the [Logistics guide](SDET_Domain_Logistics.md) and the webhooks in the [Fintech guide](SDET_Domain_Fintech.md): decide the truth from a sequence number or event time, not from arrival order.

## 8. Case study: an over-the-air update campaign for a vehicle fleet

> A **composite reference architecture** built from common industry patterns, not any one manufacturer's system. Names and numbers are illustrative.

### 8.1 Context

A manufacturer updates software on connected vehicles over the air (OTA). The cloud decides which vehicles get a release, a telematics gateway in the car downloads it, and the update is installed on one or more electronic control units (ECUs). Cars lose connectivity, lose power mid-install and sit in garages for weeks. A failed update must never leave a car unusable or unsafe, and the update path itself must be secure.

### 8.2 Architecture

```mermaid
flowchart TD
    Rel["Release and signing service"] --> Camp["Campaign manager"]
    Camp --> Dev["Device management and fleet registry"]
    Dev --> Broker["IoT message broker"]
    Rel --> CDN["Update package storage and CDN"]
    Broker <--> GW["Vehicle telematics gateway"]
    CDN --> GW
    GW --> Upd["Update client"]
    Upd --> ECU1["ECU A"]
    Upd --> ECU2["ECU B"]
    GW -. "status and telemetry" .-> Broker
    Broker --> Mon["Fleet monitoring and rollback"]
    Mon --> Camp
```

### 8.3 End-to-end flow

```mermaid
sequenceDiagram
    participant C as Campaign manager
    participant B as Broker
    participant G as Vehicle gateway
    participant U as Update client
    participant E as ECU
    participant M as Monitoring
    C->>B: Offer release 2.1 to 1 percent of fleet
    B->>G: Update available
    G->>G: Check conditions: battery, parked, signature
    G->>U: Download and verify package
    U->>E: Install to inactive slot
    E-->>U: Installed
    U->>E: Switch slot and reboot
    E-->>U: Health check passed
    G->>B: Status success
    B->>M: Aggregate results
    M->>C: Widen to 10 percent or halt
```

| Step | State change | What can go wrong |
|---|---|---|
| Eligibility | Vehicle in campaign | Wrong hardware variant gets the package; dependencies between ECUs ignored |
| Download | Package received | Connection drops; resume corrupts the file; signature not verified |
| Install | Slot B written | Power loss mid-write; storage full |
| Switch | Boot from slot B | New version fails its health check and the car does not roll back |
| Report | Status sent | Messages arrive duplicated or out of order; the fleet view is wrong |
| Rollout | Stage widened | A bad release continues to widen because the halt signal is slow |

### 8.4 Test map

| Layer | What it proves | How |
|---|---|---|
| Unit | Version, compatibility and campaign rules | Table of hardware x software x dependency |
| Contract | Broker topics, package manifest, signature format | Schema checks; reject tampered packages |
| Software-in-the-loop | Update client logic | Simulated ECUs with fault injection |
| Hardware-in-the-loop | Real ECU behavior | Bench with real hardware; cut power at each install step |
| Fleet simulation | Thousands of virtual cars | Simulated gateways with unreliable networks and clock drift |
| Security | Only signed, newer packages install | Replay old packages, tampered images, downgrade attempts |
| Field | Staged rollout health | Canary percentage, automatic halt on failure rate |

Not tested end to end: every vehicle variant on hardware (choose by risk and let simulation cover the rest) and supplier ECU internals.

### 8.5 A traced end-to-end test

1. Build release 2.1 signed correctly, and 2.1-bad with an invalid signature.
2. On the bench, start the update and cut power after each of the first N steps (download, write, verify, switch). Assert that after every cut the car boots a **working** version (old or new) and the campaign records the failure.
3. Offer 2.1-bad; assert the gateway rejects it and reports a security event.
4. In the fleet simulator, run 10,000 virtual vehicles with 20 percent packet loss and duplicate status messages. Assert the final status counts match the vehicles' real states.
5. Make 3 percent of vehicles fail the health check; assert they roll back and the campaign halts automatically.

### 8.6 Lessons

- A/B slots with a health check and rollback make "power loss at every step" a testable guarantee.
- Fleet-scale behavior needs simulation; a bench alone cannot show duplicates, drift or reconnect storms.
- Safety and security evidence (traceability, signed artifacts) is part of the deliverable, not an extra.

### 8.7 Inside the vehicle update client

> The service that carries the most risk in this design, opened up one level (C4 level 3). Names are illustrative.

#### Internals

```mermaid
flowchart TD
    Msg["Message handler"] --> Cond["Condition checker: battery, parked, compatibility"]
    Cond --> Dl["Resumable downloader"]
    Dl --> Ver["Signature and version verifier"]
    Ver --> Slot["Slot manager: active and inactive"]
    Slot --> Inst["Installer per ECU"]
    Inst --> Health["Health checker"]
    Health --> Roll["Rollback manager"]
    Health --> Rep["Status reporter"]
    Roll --> Slot
    Rep --> Buf[("Persistent status buffer")]
    Buf --> Msg
    Inst --> ECUs["ECU A and ECU B"]
```

#### Lifecycle of an update

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Offered : campaign message received
    Offered --> Downloading : conditions met
    Offered --> Idle : conditions not met
    Downloading --> Verified : package and signature valid
    Downloading --> Failed : corrupt or bad signature
    Verified --> Installing : inactive slot writable
    Installing --> Rebooting : install complete
    Installing --> Failed : error or power loss
    Rebooting --> Confirmed : health check passed
    Rebooting --> RolledBack : health check failed
    Failed --> Idle : old version still active
    RolledBack --> Idle : old version restored
    Confirmed --> Idle
```

After every arrow into `Failed` or `RolledBack`, the car must still run a working version.

#### Contracts and data ownership

| Item | Owner or interface | Test |
|---|---|---|
| Update package and manifest | Release service (signed) | Tampered, old and wrong-variant packages are rejected |
| Active and inactive slots | Update client | Power loss at each step leaves one valid slot |
| Campaign state | Cloud campaign manager | Duplicate and out-of-order status messages |
| ECU installation | ECU supplier interface | Hardware-in-the-loop with fault injection |

#### Failure path

```mermaid
sequenceDiagram
    participant U as Update client
    participant S as Slot manager
    participant E as ECU
    participant R as Status reporter
    U->>S: Select inactive slot B
    S->>E: Write image to slot B
    E-->>S: Power lost at 60 percent
    S->>S: On boot slot A is still marked active
    U->>R: Report failed with reason
    R->>R: Buffer status until the network is back
    R-->>U: Delivered once, deduplicated in the cloud
```

#### Where the tests attach

- **Slot manager:** cut power at every step on a bench; the car always boots a valid slot.
- **Verifier:** unsigned, wrongly signed, replayed old and downgrade packages.
- **Downloader:** connection drops and resumes; the final hash matches.
- **Status buffer:** reconnect after days offline; messages arrive in order or are safely reordered.

## 9. Interview Questions with Answers

### Q1. What are MIL, SIL, PIL and HIL, and how do you decide what to run where?
**Answer:** They are increasing levels of fidelity for running the control software against a simulated environment: the model, the compiled code on a host, the code on the target processor, and the real ECU on a bench with simulated inputs and real outputs. The cheaper levels run in CI and give fast, scalable regression; HIL is slower and limited by the number of benches, so I keep it for what needs real hardware: timing, electrical behaviour, fault injection with real signals, and final safety evidence. A defect should be caught at the cheapest level that can show it.

### Q2. How would you test an over-the-air update mechanism?
**Answer:** The risk is leaving devices unusable, so I test the failure paths more than the success path. Interrupt the update at every step (download, verification, write, slot switch, first boot) with power loss and connection loss, and assert the device always boots a valid image. Test signature and integrity checks with tampered and unsigned images, downgrade protection, resume, low-battery blocking and version compatibility between components. Then the rollout: staged groups, health checks that halt it automatically, and a rollback that works at fleet level.

### Q3. How does a safety standard such as ISO 26262 change how you test?
**Answer:** The integrity level decides the rigour. Higher levels demand more thorough requirements-based testing, stricter structural coverage (up to MC/DC for the highest), fault-injection testing, independence between author and reviewer, and complete traceability from requirement to test to result. Tests and results become evidence for an assessor, so tooling must be controlled and records kept. I plan it from the start: hazard analysis drives the test scenarios, and I automate the evidence collection so compliance is a by-product of the pipeline.

### Q4. How do you test an IoT back end for a fleet of a million devices?
**Answer:** With simulators. A device simulator speaks the real protocol and can run hundreds of thousands of instances, producing realistic telemetry, going offline and reconnecting. I test connection and telemetry load, update load and the **reconnect storm** (back-off with jitter, and a back end that sheds load gracefully), duplicate and out-of-order messages, and command handling for offline devices. Contract tests pin the protocol and API, and I use a small set of real devices to check that the simulator matches reality.

### Q5. Hardware benches are scarce. How do you keep testing from becoming a bottleneck?
**Answer:** Move as much as possible to the cheap levels: host unit tests, SIL and virtual ECUs that run in CI. Automate the benches (flash, run, collect, report) and schedule them as a shared service with a queue, so they run overnight and on merge. Pick which scenarios need hardware by risk and run a smoke subset on every merge and the full catalogue nightly. Add a small hardware farm of cheap boards for general checks, and track bench utilization and queue time as a metric so the case for more benches is based on data.

### Practice prompts (answer aloud)
1. A fleet update bricked 2 percent of devices in one region. Walk through the investigation, the containment and the test that would have caught it.
2. Design the test approach for a cruise-control feature at a high safety level: which levels, which scenarios, which evidence.
