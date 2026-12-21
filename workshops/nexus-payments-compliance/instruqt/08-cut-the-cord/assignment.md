---
slug: cut-the-cord
id: gek1jeyifqqg
type: challenge
title: 8. Cut the Cord
teaser: 'Delete the last coupling: Compliance''s Activity on the Payments Worker.'
notes:
- type: text
  contents: |-
    # The last coupling

    Payments no longer calls Compliance's Activity, but its Worker still registers
    it. Delete the registration, and the teams share only the contract.
tabs:
- id: dnqushs8zsap
  title: Code
  type: service
  hostname: workshop
  path: /?folder=/root/workshop/nexus-payments-compliance
  port: 8080
- id: 1sj2eyxxaxcr
  title: Lab
  type: service
  hostname: workshop
  path: /
  port: 8090
difficulty: advanced
timelimit: 840
enhanced_loading: null
---

# Predict

![The scene before you answer](../assets/08-predict.svg)

**You delete Compliance's Activity from the Payments Worker and send three payments. Do they still complete?** Click the answer you expect.

<details>
<summary><b>A.</b> Yes, through Nexus.</summary>

&#9989; **Correct.** Payments already calls Compliance through the Endpoint, and nothing used the registration.

![What really happens](../assets/08-reveal.svg)

</details>

<details>
<summary><b>B.</b> No, because Compliance's code is gone.</summary>

&#10060; **Not quite.** Compliance's code runs on Compliance's Worker, in its own Namespace.

![What really happens](../assets/08-reveal.svg)

</details>

<details>
<summary><b>C.</b> Only TXN-D.</summary>

&#10060; **Not quite.** TXN-D never needs Compliance, but A and C get their answer through Nexus too.

![What really happens](../assets/08-reveal.svg)

</details>

# Delete the registration (TODO 6)

**Observe.** In the [button label="Code" background="#444CE7"](tab-0) tab, press `Ctrl+P` (`Cmd+P` on a Mac) and type `PaymentsWorkerApp`:

![Quick Open with PaymentsWorkerApp.java picked](../assets/shots/open-PaymentsWorkerApp.png)

<!-- snippet: exercise/src/main/java/io/temporal/devdays/nexus/payments/PaymentsWorkerApp.java TODO 6 before=7 dedent=1 -->
Lines 30-40 are everything the Payments Worker runs:

```java
/** Everything the Payments Worker runs. */
public static void registerOn(Worker worker) {
    worker.registerWorkflowImplementationTypes(
            workflowOptions(),
            PaymentProcessingWorkflowImpl.class);
    worker.registerActivitiesImplementations(
            new PaymentActivitiesImpl());
    // TODO 6 start: keep Compliance's code out of Payments
    worker.registerActivitiesImplementations(
            new ComplianceActivitiesImpl());
    // TODO 6 end
```

**Learn.** Nothing calls that Activity any more. While Payments registers it,
Compliance cannot ship a change to it without a Payments release.

**Do.**

- [ ] Delete the `registerActivitiesImplementations` call between the TODO 6 markers.

<details>
<summary>Show solution</summary>

<!-- snippet: solution/src/main/java/io/temporal/devdays/nexus/payments/PaymentsWorkerApp.java TODO 6 before=7 dedent=1 -->
Lines 30-38 of `solution/.../PaymentsWorkerApp.java`:

```java
/** Everything the Payments Worker runs. */
public static void registerOn(Worker worker) {
    worker.registerWorkflowImplementationTypes(
            workflowOptions(),
            PaymentProcessingWorkflowImpl.class);
    worker.registerActivitiesImplementations(
            new PaymentActivitiesImpl());
    // TODO 6 start: keep Compliance's code out of Payments
    // TODO 6 end
```

</details>

# Checkpoint

When **Payments** is green again, click **Send payments**. Switch the Namespace
at the top left to `compliance-namespace`. Compliance's work now runs only there:

![compliance-namespace: ComplianceWorkflow runs for TXN-A and TXN-C](../assets/shots/compliance-runs.png)

Click **Check**.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
