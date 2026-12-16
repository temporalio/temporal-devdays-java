---
slug: point-payments-at-the-endpoint
id: yvcuogmc3hnp
type: challenge
title: 5. Point Payments at the Endpoint
teaser: Create compliance-endpoint, then tell Payments that it serves ComplianceNexusService.
notes:
- type: text
  contents: |-
    # A name, not an address

    Payments must not hard-code where Compliance runs. A Nexus Endpoint is a name in
    the cluster, `compliance-endpoint`, that routes calls to Compliance's Namespace
    and Task Queue. If Compliance moves, only the Endpoint changes.

    You create the Endpoint once, then map the Service to it on the Payments side.
    Nothing calls it yet, so payments keep completing between the two steps.
tabs:
- id: 9ujn5jpedijj
  title: Code
  type: service
  hostname: workshop
  path: /?folder=/root/workshop/nexus-payments-compliance
  port: 8080
- id: xlggs9eg507m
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

![The scene before you answer](../assets/05-predict.svg)

Payments calls compliance-endpoint. What does Payments need to know about Compliance's Namespace and Task Queue?

- **A.** Both.
- **B.** Only the Namespace.
- **C.** Nothing: the Endpoint routes the call.

Pick one in your head, then open the answer. It plays out what really happens.

<details>
<summary>Show what happens</summary>

![What really happens](../assets/05-reveal.svg)

**C. Nothing: the Endpoint routes the call.** An Endpoint is a name, not an address. Compliance can move to another Namespace and Payments never changes a line.

</details>

# Step 1 of 2: Create the Endpoint

**Observe.** In the [button label="Code" background="#444CE7"](tab-0) tab, open a terminal: **Terminal > New Terminal**, or
`Ctrl+` backtick.

**Learn.** The Endpoint belongs to the cluster, not to either team's code. Its
target is Compliance's Namespace and the Task Queue its Worker polls.

**Do.**

- [ ] Run:

```bash
temporal operator nexus endpoint create \
  --name compliance-endpoint \
  --target-namespace compliance-namespace \
  --target-task-queue compliance-risk
```

You should see `Endpoint compliance-endpoint successfully created.`

# Step 2 of 2: Map the Service to the Endpoint (TODO 4)

**Observe.** Open `PaymentsWorkerApp.java` in the [button label="Code" background="#444CE7"](tab-0) tab. Press `Ctrl+P` (`Cmd+P` on a Mac) and type the file name.

<!-- snippet: exercise/src/main/java/io/temporal/devdays/nexus/payments/PaymentsWorkerApp.java TODO 4 before=2 -->
Lines 39-43 build the options the Payments Workflow is registered with:

```java
    /** Options for the Payments Workflow: which Nexus Endpoint serves which Nexus Service. */
    public static WorkflowImplementationOptions workflowOptions() {
        // TODO 4 start: tell Payments which Nexus Endpoint serves ComplianceNexusService
        return WorkflowImplementationOptions.newBuilder().build();
        // TODO 4 end
```

**Learn.** `setNexusServiceOptions` takes a map from a Service name to its
options. The Service name is the interface's name, `ComplianceNexusService`; the
option that matters is the Endpoint. `Shared.COMPLIANCE_SERVICE` and
`Shared.COMPLIANCE_ENDPOINT` hold both names.

**Do.**

- [ ] Between the TODO 4 markers, return options that map
  `Shared.COMPLIANCE_SERVICE` to `NexusServiceOptions` with the Endpoint
  `Shared.COMPLIANCE_ENDPOINT`.

<details>
<summary>Hint</summary>

```java
return WorkflowImplementationOptions.newBuilder()
        .setNexusServiceOptions(Map.of(
                "SomeService",
                NexusServiceOptions.newBuilder().setEndpoint("some-endpoint").build()))
        .build();
```

</details>

<details>
<summary>Show solution</summary>

<!-- snippet: solution/src/main/java/io/temporal/devdays/nexus/payments/PaymentsWorkerApp.java TODO 4 -->
Lines 40-46 of `solution/.../PaymentsWorkerApp.java`:

```java
        // TODO 4 start: tell Payments which Nexus Endpoint serves ComplianceNexusService
        return WorkflowImplementationOptions.newBuilder()
                .setNexusServiceOptions(Map.of(
                        Shared.COMPLIANCE_SERVICE,
                        NexusServiceOptions.newBuilder().setEndpoint(Shared.COMPLIANCE_ENDPOINT).build()))
                .build();
        // TODO 4 end
```

</details>

# Checkpoint

The Payments Worker restarts when you save. Send payments in the [button label="Lab" background="#444CE7"](tab-1) tab: they
still complete, through the old Activity. Nothing is broken between steps.

Click **Check**. It passes when `compliance-endpoint` routes to Compliance and
Payments maps the Service to it.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
