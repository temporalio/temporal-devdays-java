---
slug: run-the-monolith
id: iyjiobx8idqf
type: challenge
title: 1. Run the Monolith, Then Break It
teaser: One Worker runs both teams' code. Send payments, stop that Worker, and watch
  everything stop.
notes:
- type: text
  contents: |-
    # Their outage is your outage

    Payments and Compliance are two teams. Payments moves money; Compliance decides
    whether a payment is allowed.

    Today one Worker runs both teams' code, in one Namespace. When Compliance breaks,
    or the shared Worker goes down, every payment stops, even the ones that never
    needed Compliance. Each team ships on the other's schedule.

    In this lab you split them with Nexus, one change per Challenge, and then break
    Compliance on purpose to watch Payments keep working.

    **Author:** [Nikolay Advolodkin](https://www.linkedin.com/in/nikolayadvolodkin/), Staff Developer Advocate
- type: text
  contents: |-
    # One sentence and four words

    **Nexus lets your Workflow call another team's Workflow, in another Namespace,
    as easily as calling an Activity, and wait for it durably.**

    **Service.** The menu: a Java interface listing what Compliance offers.

    **Operation.** One item on the menu: `checkCompliance`.

    **Endpoint.** The front desk: a name, not an address, that routes calls to
    Compliance's Namespace and Task Queue.

    **Handler.** The kitchen: Compliance's code that serves each call, here by
    starting a Workflow Compliance already owns.
tabs:
- id: adzrjbbfgvz4
  title: Code
  type: service
  hostname: workshop
  path: /?folder=/root/workshop/nexus-payments-compliance
  port: 8080
- id: lmv0g4rxajc4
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

![The scene before you answer](../assets/01-predict.svg)

You stop the one Worker, then send three payments. TXN-D fails validation, so it never needs Compliance. What happens to TXN-D?

- **A.** It completes: it never touches Compliance.
- **B.** It waits with the others.
- **C.** It fails.

Pick one in your head, then open the answer. It plays out what really happens.

<details>
<summary>Show what happens</summary>

![What really happens](../assets/01-reveal.svg)

**B. It waits with the others.** One Worker runs every step for both teams. When it stops, everything stops, even work that has nothing to do with Compliance. That is the blast radius you remove in this lab.

</details>

# Your tabs

- [button label="Code" background="#444CE7"](tab-0) VS Code in the browser, open on this Workshop. You edit the code under
  `exercise/`. It saves as you type, and the running Workers restart on every
  save. Its terminal (`Ctrl+` backtick) is where you run one `temporal` command
  in Challenge 5.
- [button label="Lab" background="#444CE7"](tab-1) the Temporal UI, with the **Control Panel** docked along the bottom. The
  dock has **Send payments** (starts TXN-A, TXN-C and TXN-D), one chip per
  Worker (green is running: click it to stop it; red is stopped: click it to
  start it), and **Worker logs**. You never need a terminal to run a Worker.

# Step 1 of 2: See the coupling (read the code)

**Observe.** Open `PaymentsWorkerApp.java` in the [button label="Code" background="#444CE7"](tab-0) tab. Press `Ctrl+P` (`Cmd+P` on a Mac) and type the file name.

<!-- snippet: exercise/src/main/java/io/temporal/devdays/nexus/payments/PaymentsWorkerApp.java TODO 6 before=4 -->
Lines 30-36 register everything the Payments Worker runs:

```java
    /** Everything the Payments Worker runs. */
    public static void registerOn(Worker worker) {
        worker.registerWorkflowImplementationTypes(workflowOptions(), PaymentProcessingWorkflowImpl.class);
        worker.registerActivitiesImplementations(new PaymentActivitiesImpl());
        // TODO 6 start: Compliance's code should not run in the Payments Worker
        worker.registerActivitiesImplementations(new ComplianceActivitiesImpl());
        // TODO 6 end
```

Then open `PaymentProcessingWorkflowImpl.java`:

<!-- snippet: exercise/src/main/java/io/temporal/devdays/nexus/payments/PaymentProcessingWorkflowImpl.java TODO 5 -->
Lines 20-23 are how Payments calls Compliance:

```java
    // TODO 5 start: call Compliance through Nexus, not as a local Activity
    private final ComplianceActivities compliance =
            Workflow.newActivityStub(ComplianceActivities.class, ComplianceOptions.ACTIVITY_OPTIONS);
    // TODO 5 end
```

**Learn.** Payments calls Compliance as a local Activity, so Compliance's code
ships inside the Payments Worker, and both run in `payments-namespace`. The
Worker on the dock is labelled **Monolith** for that reason. Nothing to change
here yet: Challenges 6 and 7 change these exact lines.

# Step 2 of 2: Run it, then break it

**Do.**

- [ ] In the [button label="Lab" background="#444CE7"](tab-1) tab, click the red **Monolith** chip to start the Worker.
  It compiles first: wait until the chip turns green.
- [ ] Click **Send payments**. Three runs appear in the Temporal UI and complete
  within a few seconds. Click the refresh button if the list does not update.
- [ ] Click the green **Monolith** chip to stop the Worker. It is killed, as a
  crash would kill it.
- [ ] Click **Send payments** again. The three new runs stay **Running**.
- [ ] Click the red **Monolith** chip to start it again, and watch them finish.

# Checkpoint

Before you restart the Worker, open one of the runs that waited, TXN-D's if you
like. Its Event History stops at `WorkflowTaskScheduled`. Nothing ran, not even
validation: no Worker was there to run it.

Click **Check**. It passes once payments stalled while the Monolith was down and
every payment finished after it came back.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
