---
slug: register-the-handler
id: 2z8gu1kwye8j
type: challenge
title: 4. Register the Handler
teaser: Give Compliance its own Worker, in its own Namespace, and make it answer Nexus
  calls.
notes:
- type: text
  contents: |-
    # Compliance gets its own Worker

    From this Challenge on the dock shows two Workers. **Payments** is the same
    process the Monolith chip ran. **Compliance** is new: its own Worker, polling
    the `compliance-risk` Task Queue in `compliance-namespace`.

    A Worker only answers for what is registered on it. Compliance's Worker runs
    `ComplianceWorkflow` and its Activity, but nothing tells it to answer Nexus
    calls yet.
tabs:
- id: 4hxamz9yizl6
  title: Code
  type: service
  hostname: workshop
  path: /?folder=/root/workshop/nexus-payments-compliance
  port: 8080
- id: fs6iewj892ap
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

![The scene before you answer](../assets/04-predict.svg)

The Compliance Worker has no Nexus handler registered. A Nexus call arrives on compliance-risk. Who answers it?

- **A.** The Worker answers anyway.
- **B.** Nobody: the call waits.
- **C.** The Payments Worker.

Pick one in your head, then open the answer. It plays out what really happens.

<details>
<summary>Show what happens</summary>

![What really happens](../assets/04-reveal.svg)

**B. Nobody: the call waits.** A Worker polls for Nexus tasks only once a Nexus Service is registered on it. Register the handler and the Worker starts taking them.

</details>

# Register the handler on the Compliance Worker (TODO 3)

**Observe.** Open `ComplianceWorkerApp.java` in the [button label="Code" background="#444CE7"](tab-0) tab. Press `Ctrl+P` (`Cmd+P` on a Mac) and type the file name.

<!-- snippet: exercise/src/main/java/io/temporal/devdays/nexus/compliance/ComplianceWorkerApp.java TODO 3 before=4 -->
Lines 26-31 are everything the Compliance Worker runs:

```java
    /** Everything the Compliance Worker runs. */
    public static void registerOn(Worker worker) {
        worker.registerWorkflowImplementationTypes(ComplianceWorkflowImpl.class);
        worker.registerActivitiesImplementations(new ComplianceActivitiesImpl());
        // TODO 3 start: answer Nexus calls on this Worker
        // TODO 3 end
```

**Learn.** Registering a Nexus handler is one line, like registering Activities:
`worker.registerNexusServiceImplementation(...)` with an instance of the class
you wrote in Challenge 3.

**Do.**

- [ ] Between the TODO 3 markers, register a new `ComplianceNexusServiceImpl`
  on `worker`.
- [ ] In the [button label="Lab" background="#444CE7"](tab-1) tab, click the red **Compliance** chip to start the
  Compliance Worker, and wait for it to turn green.

<details>
<summary>Hint</summary>

```java
worker.registerActivitiesImplementations(new SomeActivitiesImpl());
// a Nexus handler is registered the same way, with its own method
```

</details>

<details>
<summary>Show solution</summary>

<!-- snippet: solution/src/main/java/io/temporal/devdays/nexus/compliance/ComplianceWorkerApp.java TODO 3 -->
Lines 30-32 of `solution/.../ComplianceWorkerApp.java`:

```java
        // TODO 3 start: answer Nexus calls on this Worker
        worker.registerNexusServiceImplementation(new ComplianceNexusServiceImpl());
        // TODO 3 end
```

</details>

# Checkpoint

Click **Worker logs** on the dock and pick **Compliance**. The last line says
`Compliance Worker polling compliance-risk in compliance-namespace`. Trust that
line over the Temporal UI's Workers page: the page is built from heartbeats and
can show a Worker that has already stopped.

Payments still calls Compliance as a local Activity, so payments still complete
on the Payments Worker alone.

Click **Check**. It passes when your handler answers a Nexus call and the
Compliance Worker is running.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
