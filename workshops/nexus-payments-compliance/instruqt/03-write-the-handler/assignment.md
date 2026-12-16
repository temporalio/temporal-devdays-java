---
slug: write-the-handler
id: fggpuwrm7lul
type: challenge
title: 3. Write the Handler
teaser: Serve checkCompliance by starting the ComplianceWorkflow that Compliance already
  owns.
notes:
- type: text
  contents: |-
    # Who does the work when a call arrives?

    The contract says what Compliance offers. The handler is how Compliance serves
    it: the kitchen behind the menu.

    Compliance already has a durable `ComplianceWorkflow` that runs the check and
    retries it when it fails. The handler's only job is to start it.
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
timelimit: 1020
enhanced_loading: null
---

# Predict

![The scene before you answer](../assets/03-predict.svg)

A Nexus call reaches Compliance's handler. Who does the compliance check?

- **A.** The handler itself, inline.
- **B.** ComplianceWorkflow, started by the handler.
- **C.** A new Activity in Payments.

Pick one in your head, then open the answer. It plays out what really happens.

<details>
<summary>Show what happens</summary>

![What really happens](../assets/03-reveal.svg)

**B. ComplianceWorkflow, started by the handler.** The handler is the front door. It starts ComplianceWorkflow in Compliance's Namespace, and Temporal makes that run durable. Its result goes back to the caller.

</details>

# Start ComplianceWorkflow from the handler (TODO 2)

**Observe.** Open `ComplianceNexusServiceImpl.java` in the [button label="Code" background="#444CE7"](tab-0) tab. Press `Ctrl+P` (`Cmd+P` on a Mac) and type the file name.

<!-- snippet: exercise/src/main/java/io/temporal/devdays/nexus/compliance/ComplianceNexusServiceImpl.java TODO 2 before=2 -->
Lines 20-24 are the handler for the `checkCompliance` Operation:

```java
    @OperationImpl
    public OperationHandler<ComplianceRequest, ComplianceResult> checkCompliance() {
        // TODO 2 start: start ComplianceWorkflow and hand its result back to the caller
        throw new UnsupportedOperationException("TODO 2");
        // TODO 2 end
```

**Learn.** `@ServiceImpl` ties this class to the contract, and `@OperationImpl`
ties `checkCompliance()` to the Operation. The method returns an
`OperationHandler`: what to do with each call. Today it throws.

`WorkflowRunOperation.fromWorkflowMethod` builds a handler that starts a
Workflow and hands its result back to the caller. You give it a lambda that,
for each call, returns the Workflow method to run. Inside a handler,
`Nexus.getOperationContext().getWorkflowClient()` is a client for Compliance's
own Namespace.

**Do.**

- [ ] Between the TODO 2 markers, return
  `WorkflowRunOperation.fromWorkflowMethod((context, details, input) -> ...)`.
  The lambda builds a `ComplianceWorkflow` stub with a Workflow Id that starts
  with `compliance-` and returns its `run` method (`stub::run`).

<details>
<summary>Hint</summary>

The shape, for a different Workflow:

```java
return WorkflowRunOperation.fromWorkflowMethod((context, details, input) ->
        Nexus.getOperationContext().getWorkflowClient().newWorkflowStub(
                SomeWorkflow.class,
                WorkflowOptions.newBuilder()
                        .setWorkflowId("some-" + details.getRequestId())
                        .build())
                ::someMethod);
```

`details.getRequestId()` is unique per call, so two calls never collide.

</details>

<details>
<summary>Show solution</summary>

<!-- snippet: solution/src/main/java/io/temporal/devdays/nexus/compliance/ComplianceNexusServiceImpl.java TODO 2 -->
Lines 22-30 of `solution/.../ComplianceNexusServiceImpl.java`:

```java
        // TODO 2 start: start ComplianceWorkflow and hand its result back to the caller
        return WorkflowRunOperation.fromWorkflowMethod((context, details, input) ->
                Nexus.getOperationContext().getWorkflowClient().newWorkflowStub(
                        ComplianceWorkflow.class,
                        WorkflowOptions.newBuilder()
                                .setWorkflowId("compliance-" + input.transactionId() + "-" + details.getRequestId())
                                .build())
                        ::run);
        // TODO 2 end
```

</details>

# Checkpoint

Click **Check**. Its test calls the handler through a real Nexus Endpoint and
expects TXN-A approved and TXN-C declined, which only a started
`ComplianceWorkflow` can produce.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
