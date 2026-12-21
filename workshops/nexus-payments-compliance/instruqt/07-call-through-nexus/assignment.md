---
slug: call-through-nexus
id: mjvxfjhnl5t0
type: challenge
title: 7. Call Compliance Through Nexus
teaser: Make the compliance field a Nexus stub. The line that calls it does not change.
notes:
- type: text
  contents: |-
    # The same call, across the boundary

    The Service, handler, Endpoint and mapping are ready. One field is left.
    Build it as a Nexus stub, and the same call goes to Compliance's Namespace as a
    durable Nexus Operation.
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
timelimit: 900
enhanced_loading: null
---

# Predict

![The scene before you answer](../assets/07-predict.svg)

**You swap the Activity stub for a Nexus stub. How many lines of the call itself change?** Click the answer you expect.

<details>
<summary><b>A.</b> None.</summary>

&#9989; **Correct.** The call reads the same. Only how the field is built changes, and the call now goes through the Endpoint.

![What really happens](../assets/07-reveal.svg)

</details>

<details>
<summary><b>B.</b> About five.</summary>

&#10060; **Not quite.** The stub has the contract's type, so the call line stays exactly as it is.

![What really happens](../assets/07-reveal.svg)

</details>

<details>
<summary><b>C.</b> The whole method.</summary>

&#10060; **Not quite.** Only the field changes. processPayment does not.

![What really happens](../assets/07-reveal.svg)

</details>

# Build the field as a Nexus stub (TODO 5)

**Observe.** In the [button label="Code" background="#444CE7"](tab-0) tab, press `Ctrl+P` (`Cmd+P` on a Mac) and type `PaymentProcessingWorkflowImpl`:

![Quick Open with PaymentProcessingWorkflowImpl.java picked](../assets/shots/open-PaymentProcessingWorkflowImpl.png)

<!-- snippet: exercise/src/main/java/io/temporal/devdays/nexus/payments/PaymentProcessingWorkflowImpl.java TODO 5 dedent=1 -->
Lines 20-24 build the `compliance` field:

```java
// TODO 5 start: call Compliance through Nexus
private final ComplianceActivities compliance =
        Workflow.newActivityStub(ComplianceActivities.class,
                ComplianceOptions.ACTIVITY_OPTIONS);
// TODO 5 end
```

**Learn.** `Workflow.newNexusServiceStub` returns an object of the contract's
type. It finds its Endpoint through the mapping from Challenge 6.

**Do.**

- [ ] Declare `compliance` as a `ComplianceNexusService` built with
  `Workflow.newNexusServiceStub`. Leave the call further down alone.

<details>
<summary>Hint</summary>

```java
private final SomeService some =
        Workflow.newNexusServiceStub(SomeService.class);
```

</details>

<details>
<summary>Show solution</summary>

<!-- snippet: solution/src/main/java/io/temporal/devdays/nexus/payments/PaymentProcessingWorkflowImpl.java TODO 5 dedent=1 -->
Lines 20-24 of `solution/.../PaymentProcessingWorkflowImpl.java`:

```java
// TODO 5 start: call Compliance through Nexus
private final ComplianceNexusService compliance =
        Workflow.newNexusServiceStub(
                ComplianceNexusService.class);
// TODO 5 end
```

</details>

# Checkpoint

When **Payments** is green again, click **Send payments**. Open the newest
**payment-TXN-A**. Its history has Nexus Operation events where the Compliance
Activity used to be.

![TXN-A's history with Nexus Operation Scheduled and Completed](../assets/shots/txn-a-nexus.png)

Click **Check**.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
