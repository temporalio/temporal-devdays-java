---
slug: point-payments-at-the-endpoint
id: yvcuogmc3hnp
type: challenge
title: 6. Point Payments at the Endpoint
teaser: Tell Payments that compliance-endpoint serves ComplianceNexusService.
notes:
- type: text
  contents: |-
    # One mapping on the Payments side

    Payments names the Service it calls and the Endpoint that serves it. Nothing
    calls it yet, so payments keep completing.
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
timelimit: 840
enhanced_loading: null
---

# Predict

![The scene before you answer](../assets/06-predict.svg)

**Payments now maps ComplianceNexusService to compliance-endpoint, but the Workflow still calls the Activity. You send three payments. What happens?** Click the answer you expect.

<details>
<summary><b>A.</b> They complete, through the local Activity.</summary>

&#9989; **Correct.** A mapping only says where calls would go. Nothing calls through Nexus until the next Challenge.

![What really happens](../assets/06-reveal.svg)

</details>

<details>
<summary><b>B.</b> They wait for the Endpoint.</summary>

&#10060; **Not quite.** Nothing calls the Endpoint yet, so there is nothing to wait for.

![What really happens](../assets/06-reveal.svg)

</details>

<details>
<summary><b>C.</b> They fail, because the code is half done.</summary>

&#10060; **Not quite.** Every step of this lab leaves payments working.

![What really happens](../assets/06-reveal.svg)

</details>

# Map the Service to the Endpoint (TODO 4)

**Observe.** In the [button label="Code" background="#444CE7"](tab-0) tab, press `Ctrl+P` (`Cmd+P` on a Mac) and type `PaymentsWorkerApp`:

![Quick Open with PaymentsWorkerApp.java picked](../assets/shots/open-PaymentsWorkerApp.png)

<!-- snippet: exercise/src/main/java/io/temporal/devdays/nexus/payments/PaymentsWorkerApp.java TODO 4 before=3 dedent=1 -->
Lines 43-49 build the Payments Workflow's options:

```java
/** Which Nexus Endpoint serves which Nexus Service. */
public static WorkflowImplementationOptions
        workflowOptions() {
    // TODO 4 start: route the Service to its Endpoint
    return WorkflowImplementationOptions.newBuilder()
            .build();
    // TODO 4 end
```

**Learn.** `setNexusServiceOptions` maps a Service name to its options, here the
Endpoint. `Shared.COMPLIANCE_SERVICE` and `Shared.COMPLIANCE_ENDPOINT` hold both names.

**Do.**

Return options that map `Shared.COMPLIANCE_SERVICE` to
`NexusServiceOptions` with the Endpoint `Shared.COMPLIANCE_ENDPOINT`.

<details>
<summary>Hint</summary>

```java
NexusServiceOptions endpoint = NexusServiceOptions
        .newBuilder()
        .setEndpoint("some-endpoint")
        .build();
return WorkflowImplementationOptions.newBuilder()
        .setNexusServiceOptions(Map.of(
                "SomeService", endpoint))
        .build();
```

</details>

<details>
<summary>Show solution</summary>

<!-- snippet: solution/src/main/java/io/temporal/devdays/nexus/payments/PaymentsWorkerApp.java TODO 4 before=3 dedent=1 -->
Lines 41-53 of `solution/.../PaymentsWorkerApp.java`:

```java
/** Which Nexus Endpoint serves which Nexus Service. */
public static WorkflowImplementationOptions
        workflowOptions() {
    // TODO 4 start: route the Service to its Endpoint
    NexusServiceOptions endpoint = NexusServiceOptions
            .newBuilder()
            .setEndpoint(Shared.COMPLIANCE_ENDPOINT)
            .build();
    return WorkflowImplementationOptions.newBuilder()
            .setNexusServiceOptions(Map.of(
                    Shared.COMPLIANCE_SERVICE, endpoint))
            .build();
    // TODO 4 end
```

</details>

# Checkpoint

Nothing changes in the Temporal UI yet. The mapping says where Nexus calls
would go, but the Workflow still calls the Activity. In Challenge 7, Nexus
Operation events replace the Compliance Activity in each payment's history.

The Payments Worker restarts when you save. To confirm nothing broke, click
**Send payments** in the [button label="Lab" background="#444CE7"](tab-1) tab. All three still complete.

![Three payments Completed](../assets/shots/payments-completed.png)

Click **Check**.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
