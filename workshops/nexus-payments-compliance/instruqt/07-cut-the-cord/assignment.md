---
slug: cut-the-cord
id: gek1jeyifqqg
type: challenge
title: 7. Cut the Cord, Then Break It Again
teaser: Delete the last coupling, then take Compliance down and make it fail. Payments
  keeps going.
notes:
- type: text
  contents: |-
    # Break it again

    Payments no longer calls Compliance's Activity, but the Payments Worker still
    registers it, so Compliance's code still ships in Payments. Delete that line
    and the teams share nothing but the contract.

    Then repeat Challenge 1's outage, this time on Compliance alone, and make
    Compliance fail on demand with the dock's **Compliance failure rate**.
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
timelimit: 1140
enhanced_loading: null
---

# Predict

![The scene before you answer](../assets/07-predict.svg)

Compliance is down and you send three payments. What happens to TXN-D now?

- **A.** It completes.
- **B.** It waits with the others.
- **C.** It fails.

Pick one in your head, then open the answer. It plays out what really happens.

<details>
<summary>Show what happens</summary>

![What really happens](../assets/07-reveal.svg)

**A. It completes.** TXN-D fails validation and never reaches Compliance, and the Payments Worker is up. TXN-A and TXN-C wait at the boundary as pending Nexus Operations, and finish when Compliance returns.

</details>

# Step 1 of 3: Cut the cord (TODO 6)

**Observe.** Open `PaymentsWorkerApp.java` in the [button label="Code" background="#444CE7"](tab-0) tab. Press `Ctrl+P` (`Cmd+P` on a Mac) and type the file name.

<!-- snippet: exercise/src/main/java/io/temporal/devdays/nexus/payments/PaymentsWorkerApp.java TODO 6 before=3 -->
Lines 31-36 register Compliance's Activity on the Payments Worker:

```java
    public static void registerOn(Worker worker) {
        worker.registerWorkflowImplementationTypes(workflowOptions(), PaymentProcessingWorkflowImpl.class);
        worker.registerActivitiesImplementations(new PaymentActivitiesImpl());
        // TODO 6 start: Compliance's code should not run in the Payments Worker
        worker.registerActivitiesImplementations(new ComplianceActivitiesImpl());
        // TODO 6 end
```

**Learn.** Nothing in Payments calls that Activity any more. While it stays
registered, every Compliance release still means a Payments release.

**Do.**

- [ ] Between the TODO 6 markers, delete the line that registers
  `ComplianceActivitiesImpl`.

<details>
<summary>Show solution</summary>

<!-- snippet: solution/src/main/java/io/temporal/devdays/nexus/payments/PaymentsWorkerApp.java TODO 6 before=3 -->
Lines 31-35 of `solution/.../PaymentsWorkerApp.java`:

```java
    public static void registerOn(Worker worker) {
        worker.registerWorkflowImplementationTypes(workflowOptions(), PaymentProcessingWorkflowImpl.class);
        worker.registerActivitiesImplementations(new PaymentActivitiesImpl());
        // TODO 6 start: Compliance's code should not run in the Payments Worker
        // TODO 6 end
```

</details>

# Step 2 of 3: Compliance is down

**Observe.** The dock in the [button label="Lab" background="#444CE7"](tab-1) tab: two Worker chips, **Payments** and
**Compliance**.

**Learn.** A Nexus Operation waits durably. Payments has no retry code and no
timeout handling for this: Temporal holds the call.

**Do.**

- [ ] Click the green **Compliance** chip to stop it.
- [ ] Click **Send payments**. TXN-D completes; TXN-A and TXN-C stay **Running**.
- [ ] Open TXN-A and click the `checkCompliance` bar in the Timeline. The
  **Pending Nexus Operation** panel tells the story:

| Field | What it tells you |
|---|---|
| Endpoint, Service, Operation | routing resolved: your mapping is right |
| Attempt | climbing: Temporal retries the call for you |
| Last Failure | the call routed, but no Worker was there to take it |

- [ ] Click the red **Compliance** chip to start it. TXN-A and TXN-C finish.

# Step 3 of 3: Compliance is failing

**Observe.** The dock's **Compliance failure rate** button.

**Learn.** A failing check retries inside Compliance's own Namespace, on
`ComplianceWorkflow`'s Activity. Payments sees one Nexus Operation that is still
running, nothing more.

**Do.**

- [ ] Click **Compliance failure rate** and set it to **100%**.
- [ ] Click **Send payments**. TXN-D completes; TXN-A and TXN-C wait.
- [ ] Switch the UI's Namespace to `compliance-namespace` and open the newest
  `compliance-TXN-A-...` run: its Activity's attempt count climbs.
- [ ] Set the failure rate to **80%**, then **0%**, and watch every payment
  finish.

# Checkpoint

Every payment ends **Completed**. None was lost while Compliance was down or
failing, and Payments kept taking new work the whole time.

Click **Check**. It passes when the Payments Worker no longer runs Compliance's
code, you stopped Compliance in this Challenge, and every payment finished.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
