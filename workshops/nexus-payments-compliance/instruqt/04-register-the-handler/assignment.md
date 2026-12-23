---
slug: register-the-handler
id: 2z8gu1kwye8j
type: challenge
title: 4. Register the Handler
teaser: Give Compliance its own Worker, in its own Namespace, answering Nexus calls.
notes:
- type: text
  contents: |-
    # Compliance gets its own Worker

    From now on the dock shows two Workers: **Payments** and **Compliance**, which
    polls `compliance-risk` in `compliance-namespace`.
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
timelimit: 840
enhanced_loading: null
---

# Predict

![The scene before you answer](../assets/04-predict.svg)

**The Compliance Worker has no Nexus handler registered. A Nexus call arrives on compliance-risk. Who answers it?** Click the answer you expect.

<details>
<summary><b>A.</b> The Worker answers anyway.</summary>

&#10060; **Not quite.** A Worker only polls for Nexus tasks once a Nexus Service is registered on it.

![What really happens](../assets/04-reveal.svg)

</details>

<details>
<summary><b>B.</b> Nobody. The call waits.</summary>

&#9989; **Correct.** The call waits until a Worker with the handler polls the queue.

![What really happens](../assets/04-reveal.svg)

</details>

<details>
<summary><b>C.</b> The Payments Worker.</summary>

&#10060; **Not quite.** Payments polls its own Task Queue in its own Namespace. It never sees the call.

![What really happens](../assets/04-reveal.svg)

</details>

# Register the handler on the Compliance Worker (TODO 3)

**Observe.** In the [button label="Code" background="#444CE7"](tab-0) tab, press `Ctrl+P` (`Cmd+P` on a Mac) and type `ComplianceWorkerApp`:

![Quick Open with ComplianceWorkerApp.java picked](../assets/shots/open-ComplianceWorkerApp.png)

<!-- snippet: exercise/src/main/java/io/temporal/devdays/nexus/compliance/ComplianceWorkerApp.java TODO 3 before=6 dedent=1 -->
Lines 26-33 are everything the Compliance Worker runs:

```java
/** Everything the Compliance Worker runs. */
public static void registerOn(Worker worker) {
    worker.registerWorkflowImplementationTypes(
            ComplianceWorkflowImpl.class);
    worker.registerActivitiesImplementations(
            new ComplianceActivitiesImpl());
    // TODO 3 start: answer Nexus calls on this Worker
    // TODO 3 end
```

**Learn.** A Nexus handler is registered like Activities, with its own method:
`registerNexusServiceImplementation`.

**Do.**

Register a new `ComplianceNexusServiceImpl` on `worker`.

<details>
<summary>Hint</summary>

```java
worker.registerNexusServiceImplementation(
        new SomeServiceImpl());
```

</details>

<details>
<summary>Show solution</summary>

<!-- snippet: solution/src/main/java/io/temporal/devdays/nexus/compliance/ComplianceWorkerApp.java TODO 3 before=6 dedent=1 -->
Lines 26-35 of `solution/.../ComplianceWorkerApp.java`:

```java
/** Everything the Compliance Worker runs. */
public static void registerOn(Worker worker) {
    worker.registerWorkflowImplementationTypes(
            ComplianceWorkflowImpl.class);
    worker.registerActivitiesImplementations(
            new ComplianceActivitiesImpl());
    // TODO 3 start: answer Nexus calls on this Worker
    worker.registerNexusServiceImplementation(
            new ComplianceNexusServiceImpl());
    // TODO 3 end
```

</details>

![The dock: the Compliance chip is stopped](../assets/shots/compliance-start.png)

In the [button label="Lab" background="#444CE7"](tab-1) tab, click **Compliance** to start it, and wait until it turns green.

# Checkpoint

This is the first change you can see in the Temporal UI. In the [button label="Lab" background="#444CE7"](tab-1) tab,
switch the Namespace at the top left to `compliance-namespace`, and **1** click
the <img src="../assets/icons/worker.svg" alt="" width="20" height="20" style="display:inline;vertical-align:-4px;margin:0 2px"> **Workers** icon in the left sidebar. **2** The Compliance Worker is
RUNNING on `compliance-risk`, and its Worker SDK is Java:

![Workers page in compliance-namespace: one Java Worker RUNNING on compliance-risk](../assets/shots/compliance-workers.png)

Click **Check**.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
