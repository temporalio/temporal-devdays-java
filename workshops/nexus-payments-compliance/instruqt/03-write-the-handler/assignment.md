---
slug: write-the-handler
id: fggpuwrm7lul
type: challenge
title: 3. Write the Handler
teaser: Serve checkCompliance by starting the ComplianceWorkflow Compliance already
  owns.
notes:
- type: text
  contents: |-
    # Who does the work when a call arrives?

    The handler is the code that answers each call. Compliance already has a
    durable `ComplianceWorkflow`, so the handler only starts it.
tabs:
- id: loyr5aitdawb
  title: Code
  type: service
  hostname: workshop
  path: /?folder=/root/workshop/nexus-payments-compliance
  port: 8080
- id: wgyp3hksb0z0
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

![The scene before you answer](../assets/03-predict.svg)

**A Nexus call reaches Compliance's handler. Who does the compliance check?** Click the answer you expect.

<details>
<summary><b>A.</b> The handler itself, inline.</summary>

&#10060; **Not quite.** A handler should return fast. The durable work belongs in a Workflow.

![What really happens](../assets/03-reveal.svg)

</details>

<details>
<summary><b>B.</b> ComplianceWorkflow, started by the handler.</summary>

&#9989; **Correct.** The handler starts ComplianceWorkflow in Compliance's Namespace, and its result goes back to the caller.

![What really happens](../assets/03-reveal.svg)

</details>

<details>
<summary><b>C.</b> A new Activity in Payments.</summary>

&#10060; **Not quite.** That would put Compliance's code back inside Payments.

![What really happens](../assets/03-reveal.svg)

</details>

# Start ComplianceWorkflow from the handler (TODO 2)

**Observe.** In the [button label="Code" background="#444CE7"](tab-0) tab, press `Ctrl+P` (`Cmd+P` on a Mac) and type `ComplianceNexusServiceImpl`:

![Quick Open with ComplianceNexusServiceImpl.java picked](../assets/shots/open-ComplianceNexusServiceImpl.png)

<!-- snippet: exercise/src/main/java/io/temporal/devdays/nexus/compliance/ComplianceNexusServiceImpl.java TODO 2 before=3 dedent=1 -->
Lines 21-26 are the handler for `checkCompliance`:

```java
@OperationImpl
public OperationHandler<ComplianceRequest, ComplianceResult>
        checkCompliance() {
    // TODO 2 start: start ComplianceWorkflow
    throw new UnsupportedOperationException("TODO 2");
    // TODO 2 end
```

**Learn.** `WorkflowRunOperation.fromWorkflowMethod` starts a Workflow for each
call and returns its result. `newWorkflow(details, input)`, at the bottom of
the file, builds the `ComplianceWorkflow` stub in Compliance's Namespace.

**Do.**

Replace the `throw` with a `fromWorkflowMethod` whose lambda returns
`newWorkflow(details, input)::run`.

<details>
<summary>Hint</summary>

```java
return WorkflowRunOperation.fromWorkflowMethod(
        (context, details, input) ->
                someStub(details, input)::someMethod);
```

</details>

<details>
<summary>Show solution</summary>

<!-- snippet: solution/src/main/java/io/temporal/devdays/nexus/compliance/ComplianceNexusServiceImpl.java TODO 2 before=3 dedent=1 -->
Lines 21-28 of `solution/.../ComplianceNexusServiceImpl.java`:

```java
@OperationImpl
public OperationHandler<ComplianceRequest, ComplianceResult>
        checkCompliance() {
    // TODO 2 start: start ComplianceWorkflow
    return WorkflowRunOperation.fromWorkflowMethod(
            (context, details, input) ->
                    newWorkflow(details, input)::run);
    // TODO 2 end
```

</details>

# Checkpoint

Nothing changes in the Temporal UI yet, because no Worker runs this handler.
In Challenge 4 you register it, and the Compliance Worker appears on the
Workers page.

Click **Check**. Its test calls your handler through a real Nexus Endpoint, and
expects TXN-A approved and TXN-C declined.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
