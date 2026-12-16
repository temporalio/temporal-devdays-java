---
slug: call-through-nexus
id: mjvxfjhnl5t0
type: challenge
title: 6. Call Compliance Through Nexus
teaser: Make the compliance field a Nexus stub. The line that calls it does not change.
notes:
- type: text
  contents: |-
    # The same call, across the boundary

    Everything is in place: the contract, the handler, the Worker that serves it,
    the Endpoint and the mapping. One field remains. Today `compliance` is an
    Activity stub, so the check runs in the Payments Worker.

    Build it as a Nexus stub instead, and the same call goes to Compliance's
    Namespace, durably.
tabs:
- id: 1bndcyizbjge
  title: Code
  type: service
  hostname: workshop
  path: /?folder=/root/workshop/nexus-payments-compliance
  port: 8080
- id: vlpxazf9llbk
  title: Lab
  type: service
  hostname: workshop
  path: /
  port: 8090
difficulty: advanced
timelimit: 960
enhanced_loading: null
---

# Predict

![The scene before you answer](../assets/06-predict.svg)

You swap the Activity stub for a Nexus stub. How many lines of the call itself change?

- **A.** None.
- **B.** About five.
- **C.** The whole method.

Pick one in your head, then open the answer. It plays out what really happens.

<details>
<summary>Show what happens</summary>

![What really happens](../assets/06-reveal.svg)

**A. None.** `compliance.checkCompliance(request)` reads the same. A Nexus stub has the contract's type, so only how the field is built changes. The call now goes through the Endpoint to ComplianceWorkflow, and the Event History shows it as a Nexus Operation.

</details>

# Build the field as a Nexus stub (TODO 5)

**Observe.** Open `PaymentProcessingWorkflowImpl.java` in the [button label="Code" background="#444CE7"](tab-0) tab. Press `Ctrl+P` (`Cmd+P` on a Mac) and type the file name.

<!-- snippet: exercise/src/main/java/io/temporal/devdays/nexus/payments/PaymentProcessingWorkflowImpl.java TODO 5 -->
Lines 20-23 build the `compliance` field:

```java
    // TODO 5 start: call Compliance through Nexus, not as a local Activity
    private final ComplianceActivities compliance =
            Workflow.newActivityStub(ComplianceActivities.class, ComplianceOptions.ACTIVITY_OPTIONS);
    // TODO 5 end
```

A few lines below, `processPayment` calls `compliance.checkCompliance(...)`.
Leave that line alone.

**Learn.** `Workflow.newNexusServiceStub(ComplianceNexusService.class)` returns
an object of the contract's type. Calling a method on it schedules a Nexus
Operation. It finds its Endpoint through the mapping you added in Challenge 5,
so it needs no other options here.

**Do.**

- [ ] Between the TODO 5 markers, declare `compliance` as a
  `ComplianceNexusService` built with `Workflow.newNexusServiceStub`.

<details>
<summary>Hint</summary>

```java
private final SomeService some = Workflow.newNexusServiceStub(SomeService.class);
```

</details>

<details>
<summary>Show solution</summary>

<!-- snippet: solution/src/main/java/io/temporal/devdays/nexus/payments/PaymentProcessingWorkflowImpl.java TODO 5 -->
Lines 20-22 of `solution/.../PaymentProcessingWorkflowImpl.java`:

```java
    // TODO 5 start: call Compliance through Nexus, not as a local Activity
    private final ComplianceNexusService compliance = Workflow.newNexusServiceStub(ComplianceNexusService.class);
    // TODO 5 end
```

</details>

# See it run

- [ ] The Payments Worker restarts when you save. In the [button label="Lab" background="#444CE7"](tab-1) tab, wait for
  the **Payments** chip to turn green, then click **Send payments**.
- [ ] Open the newest TXN-A run. In its Event History, `NexusOperationScheduled`,
  `NexusOperationStarted` and `NexusOperationCompleted` replace the Compliance
  Activity.
- [ ] Switch the UI's Namespace to `compliance-namespace` (top left). A
  `compliance-TXN-A-...` Workflow ran there, on Compliance's Worker.

# Checkpoint

Click **Check**. It passes when your code calls Compliance through Nexus and a
payment in the dev server completed through a Nexus Operation.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
