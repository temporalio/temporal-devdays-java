---
layout: section
---

<ZiggyHero scene="bridge">

# Nexus

Durable calls between teams.

</ZiggyHero>

<!--
Source: new for this Deck; no PPT slides.

Everything so far lived in one Namespace, owned by one team. This segment is
what happens when the orders team's Workflow needs work the shipping team
owns, in the shipping team's own Namespace.
-->

---
layout: default
---

# Why Nexus

<p class="text-xl font-light">Call another team's Workflows like an API, and keep durable execution.</p>

<div class="pop-grid">
<div v-click class="pop-card">
<div class="pop-icon"><TemporalIcon primitive="Namespace" /></div>
<strong>Team boundaries</strong>
<p>Own your Namespace. Publish a contract.</p>
</div>
<div v-click class="pop-card">
<div class="pop-icon"><TemporalIcon primitive="Retry Policy" /></div>
<strong>Durable across teams</strong>
<p>Retries and Timeouts, no glue code.</p>
</div>
<div v-click class="pop-card">
<div class="pop-icon"><TemporalIcon name="lock" /></div>
<strong>Secure by default</strong>
<p>Endpoint access rules. No open ports.</p>
</div>
<div v-click class="pop-card">
<div class="pop-icon"><TemporalIcon name="temporal-observability" /></div>
<strong>One story</strong>
<p>Caller and handler linked in the UI.</p>
</div>
</div>

<!--
Source: new for this Deck; no PPT slide.

Ask first: how do your teams call each other's Workflows today? Usually a REST
service or a queue in front of the Workflow. Each card is what that glue loses.

- **Team boundaries.** Each team keeps its own Namespace, limits and access,
  and exposes a typed contract, not its Workflow internals.
- **Durable across teams.** Temporal delivers the call, retries it and
  enforces its Timeout. The result lands in the caller's Event History like an
  Activity result.
- **Secure by default.** Calls go Worker to server to Worker. No team opens a
  port to another; on Temporal Cloud the Endpoint lists which Namespaces may
  call it.
- **One story.** The caller's Operation events link to the handler's Workflow
  in the UI, and back, so you can follow one order across both teams.
-->

---
layout: default
clicks: 4
---

# One team calls another

<NexusFlow />

<!--
Source: new for this Deck; no PPT slide.

Keep this at the level of teams, not APIs. The code comes next.

The language tags are deliberate: the two teams need not use the same SDK.
The contract is all they share. The code on the next slides is Java on both
sides, because this is the Java Deck.

- **Click 0 - two teams.** Each owns a Namespace. Neither can start, signal or
  read the other's Workflows.
- **Click 1 - the contract.** Shipping publishes what callers can ask for. How
  it is done stays private and can change.
- **Click 2 - the Endpoint.** Temporal wires the two together. Orders only
  knows the Endpoint's name, not shipping's Namespace or Task Queue.
- **Click 3 - the call.** Orders calls it like a method. Shipping's own Worker
  runs its own Workflow, and the result comes back into the orders Workflow.
- **Click 4 - Temporal's part.** Everything in the middle is the platform's
  job: routing to the right Namespace, retrying failed calls, enforcing
  Timeouts, checking who may call, recording the result durably in the
  caller's Event History, and linking both sides in the UI. That is the glue code
  neither team writes.
-->

---
layout: default
---

# Where teams use it

<div class="pop-grid">
<div v-click class="pop-card">
<div class="pop-icon"><TemporalIcon name="user-group" /></div>
<strong>Team to team</strong>
<p>One domain calls another.</p>
<span class="pop-chip">orders → payments</span>
</div>
<div v-click class="pop-card">
<div class="pop-icon"><TemporalIcon name="temporal-service" /></div>
<strong>Shared platform</strong>
<p>One team serves many.</p>
<span class="pop-chip">fraud · KYC · notify</span>
</div>
<div v-click class="pop-card">
<div class="pop-icon"><TemporalIcon name="shield" /></div>
<strong>Isolation</strong>
<p>Sensitive work in its own Namespace.</p>
<span class="pop-chip">PCI · PII</span>
</div>
<div v-click class="pop-card">
<div class="pop-icon"><TemporalIcon name="regions" /></div>
<strong>Across regions</strong>
<p>Call a Namespace elsewhere.</p>
<span class="pop-chip">us-east → eu-west</span>
</div>
</div>

<!--
Source: new for this Deck; no PPT slide.

- **Team to team.** The running example: orders calls shipping, or payments.
  Each team deploys at its own pace; the contract is the only coupling.
- **Shared platform.** A central team offers fraud checks, KYC or
  notifications as one Nexus Service that every product team calls, instead of
  each team running its own copy.
- **Isolation.** Keep card data or personal data in a locked-down Namespace
  with few people allowed in. Other teams get Operations, not access.
- **Across regions.** On Temporal Cloud an Endpoint can target a Namespace in
  another region, so a Workflow can call work that has to run where the data
  lives.
-->

---
layout: default
---

# In production: Duolingo

<div class="pop-grid" style="grid-template-columns: repeat(3, 1fr)">
<div v-click class="pop-card">
<div class="pop-icon"><TemporalIcon name="xmark-circle-solid" /></div>
<strong>Before</strong>
<p>Cloud Ops ran and approved every request by hand.</p>
<span class="pop-chip">one team, the bottleneck</span>
</div>
<div v-click class="pop-card" style="border-color: var(--temporal-magenta)">
<div class="pop-icon"><TemporalIcon primitive="Nexus Service" /></div>
<strong>With Nexus</strong>
<p>Teams call Cloud Ops' Workflows themselves. Approvals and access stay with Cloud Ops.</p>
<span class="pop-chip">portal → Nexus → Cloud Ops</span>
</div>
<div v-click class="pop-card">
<div class="pop-icon"><TemporalIcon name="check-circle" /></div>
<strong>Result</strong>
<p>20+ self-service Workflows from 6+ teams in a few months. Hundreds of hours saved.</p>
<span class="pop-chip">minutes, not tickets</span>
</div>
</div>

<div style="margin-top: 1.6rem; text-align: center; font-size: 0.75rem; opacity: 0.55">Source: Temporal case study, October 2025</div>

<!--
Source: Temporal's public case study, "Duolingo + Temporal Nexus"
(temporal.io/resources/case-studies/duolingo-temporal-nexus, October 2025).
Every figure here is quoted from it; don't add others.

- **Before.** Cloud Operations owns Workflows other teams need, many with
  approval steps. One shared Namespace would let anyone trigger or change
  critical steps; separate Namespaces meant building an API layer plus retries
  by hand. So Cloud Ops copied parameters out of help requests and was both
  trigger and approver.
- **With Nexus.** A self-service portal starts a Workflow in a shared
  Namespace, which calls the owning team's Workflow through a Nexus Endpoint.
  Approvals go through Slack, and each Worker gets only the access it needs:
  the Worker that resizes databases can't delete cloud accounts.
- **Result.** Cloud Ops and more than six other teams built over 20
  self-service Workflows in a few months. Tasks that waited on Cloud Ops now
  take minutes, and together they save hundreds of hours.

This is the "Shared platform" card from the previous slide, in production.
-->

---
layout: default
---

# In production: Netflix InfraAPI

<div class="pop-grid" style="grid-template-columns: repeat(3, 1fr)">
<div v-click class="pop-card">
<div class="pop-icon"><TemporalIcon name="temporal-service" /></div>
<strong>The goal</strong>
<p>A control plane for control planes.</p>
<span class="pop-chip">100,000s of resources</span>
</div>
<div v-click class="pop-card" style="border-color: var(--temporal-magenta)">
<div class="pop-icon"><TemporalIcon primitive="Nexus Service" /></div>
<strong>What they like</strong>
<p>One global API contract. Each team owns its own infrastructure.</p>
<span class="pop-chip">one contract, many owners</span>
</div>
<div v-click class="pop-card">
<div class="pop-icon"><TemporalIcon primitive="Workflow" /></div>
<strong>Why Temporal</strong>
<p>Developers prefer plain code to a hand-built state machine.</p>
<span class="pop-chip">code, not controllers</span>
</div>
</div>

<div style="margin-top: 1.6rem; text-align: center; font-size: 0.75rem; opacity: 0.55">Source: "Temporal Nexus is now generally available", Temporal blog, March 2025</div>

<!--
Sources: Temporal's Nexus GA post, "Used in production by companies like
Netflix and Miro"
(temporal.io/blog/temporal-nexus-now-available#used-in-production-by-companies-like-netflix-and-miro,
March 2025), and the "Use Case: InfraAPI" slide from the Netflix talk it links.
Stick to what they say; don't add figures.

The post: Netflix wants each team to own its own Namespace, and teams to call
into each other's Workflows through a clean service contract. That's Nexus.

- **The goal.** InfraAPI is Netflix's internal cloud platform, "a control plane
  for control planes": every control plane offered with one consistent
  interaction model. Think Kubernetes API Server without workload scheduling,
  with lots of CRDs and hundreds of thousands (eventually millions) of
  resources.
- **What they like.** A single global API contract for any and all
  infrastructure, with federated ownership: each team still owns its piece.
  Nexus is how teams meet: the contract is shared, the implementation isn't.
- **Why Temporal.** Kubernetes performed poorly for this use case, and their
  developers didn't like its developer experience. Their line: developers
  prefer the procedural programming of Temporal over building their own state
  machine in a Controller.

This is the "Team to team" card from two slides back, at platform scale.
-->

---
layout: code-walkthrough
heading: "The contract: a Nexus Service"
notes:
  - <code>@Service</code>, the contract the shipping team publishes
  - A sync Operation
  - An async one. Same shape
---

::code::

```java {all|1-2|3-4|6-7}
@Service
public interface ShippingService {
  @Operation
  String quote(String orderId);

  @Operation
  String ship(String orderId);
}
```

<!--
Source: new for this Deck; no PPT slide.

`@Service` and `@Operation` come from `io.nexusrpc`, which the Temporal Java
SDK depends on. The interface usually lives in a small shared module both
teams depend on. Nothing in the contract says sync or async: that is the
handler's choice, and it can change without touching callers.

Code: snippets/src/main/java/io/temporal/devdays/essentials/nexus/ShippingService.java
-->

---
layout: code-walkthrough
heading: "The handler: implementing the Service"
notes:
  - Ties the class to the contract
  - "Sync: <code>OperationHandler.sync</code>"
  - "Async: <code>WorkflowRunOperation</code> starts a Workflow"
  - Which Workflow, and its ID
  - Its result is the Operation's result
---

::code::

```java {all|1|3-6|8-10|12-16|17}
@ServiceImpl(service = ShippingService.class)
public class ShippingServiceImpl {
  @OperationImpl
  public OperationHandler<String, String> quote() {
    return OperationHandler.sync((ctx, details, orderId) -> "USD 12.50 for " + orderId);
  }

  @OperationImpl
  public OperationHandler<String, String> ship() {
    return WorkflowRunOperation.fromWorkflowMethod(
        (ctx, details, orderId) ->
            Nexus.getOperationContext()
                    .getWorkflowClient()
                    .newWorkflowStub(
                        ShipmentWorkflow.class,
                        WorkflowOptions.newBuilder().setWorkflowId("shipment-" + orderId).build())
                ::ship);
  }
}
```

<!--
Source: new for this Deck; no PPT slide.

- **Build 1.** The class does not implement the interface: each
  `@OperationImpl` method is named after an Operation and returns its
  `OperationHandler`.
- **Build 2 - sync.** Runs inside the request: keep it under 10 seconds.
- **Build 3 - async.** `WorkflowRunOperation` (in `io.temporal.nexus`) starts
  the Workflow and answers the caller at once.
- **Build 4.** `Nexus.getOperationContext()` gives a `WorkflowClient` for the
  handler's own Namespace. No Task Queue set: the Workflow runs on the handler
  Worker's.
- **Build 5.** `NexusTest` proves `shipment-o-2` runs as its own
  `ShipmentWorkflow` on the `shipping` Task Queue.

Code: snippets/src/main/java/io/temporal/devdays/essentials/nexus/ShippingServiceImpl.java
-->

---
layout: default
---

# Wiring it up

```bash
temporal operator nexus endpoint create \
  --name shipping-endpoint \
  --target-namespace shipping \
  --target-task-queue shipping
```

```java
Worker worker = factory.newWorker("shipping");
worker.registerWorkflowImplementationTypes(ShipmentWorkflowImpl.class);
worker.registerNexusServiceImplementation(new ShippingServiceImpl());
```

<!--
Source: new for this Deck; no PPT slide.

The Endpoint is created once, by whoever runs the platform. On Temporal Cloud:
the UI, `tcld` or Terraform, where you also set the allowed caller Namespaces.
Move the handler and you update the Endpoint; no caller changes.

The handler is one more registration on a Worker the shipping team already
runs. In tests, `TestWorkflowEnvironment.createNexusEndpoint(name, taskQueue)`
stands in for the CLI.

Code: snippets/src/main/java/io/temporal/devdays/essentials/nexus/ShippingWorker.java
-->

---
layout: code-walkthrough
heading: "The caller: a Nexus stub in a Workflow"
notes:
  - A typed stub for the shared <code>ShippingService</code>
  - Only the Endpoint name
  - How long to wait for each Operation
  - Sync. Blocks until answered
  - Async. Blocks until the shipping Workflow completes
---

::code::

```java {all|2-4|6|9|15|16}
public class OrderWorkflowImpl implements OrderWorkflow {
  private final ShippingService shipping =
      Workflow.newNexusServiceStub(
          ShippingService.class,
          NexusServiceOptions.newBuilder()
              .setEndpoint("shipping-endpoint")
              .setOperationOptions(
                  NexusOperationOptions.newBuilder()
                      .setScheduleToCloseTimeout(Duration.ofMinutes(10))
                      .build())
              .build());

  @Override
  public String placeOrder(String orderId) {
    String price = shipping.quote(orderId);
    String tracking = shipping.ship(orderId);
    return price + ", " + tracking;
  }
}
```

<!--
Source: new for this Deck; no PPT slide.

Used like an Activity stub. Results are recorded in this Workflow's Event History,
so a replay reads them back rather than calling again. For an async
Operation, the Schedule-To-Close Timeout covers the whole handler Workflow.

To run Operations in parallel: `Workflow.startNexusOperation(shipping::ship,
orderId)` returns a `NexusOperationHandle`; `getResult()` is a `Promise`.

A failed Operation surfaces as `NexusOperationFailure`, with the handler's
failure as its cause. Catch it like an `ActivityFailure`.

`NexusTest` runs this against the shipping Worker through the Endpoint and
gets `USD 12.50 for o-1, TRACK-o-1`.

Code: snippets/src/main/java/io/temporal/devdays/essentials/nexus/OrderWorkflowImpl.java
-->

---
layout: default
---

# Which one?

<div class="pop-grid" style="grid-template-columns: repeat(3, 1fr)">
<div v-click class="pop-card">
<div class="pop-icon"><TemporalIcon primitive="Activity" /></div>
<strong>Activity</strong>
<p>Talk to the outside world</p>
</div>
<div v-click class="pop-card">
<div class="pop-icon"><TemporalIcon primitive="Child Workflow" /></div>
<strong>Child Workflow</strong>
<p>Your team's sub-process</p>
</div>
<div v-click class="pop-card" style="border-color: var(--temporal-magenta)">
<div class="pop-icon"><TemporalIcon primitive="Nexus Service" /></div>
<strong>Nexus</strong>
<p>Another team's work</p>
</div>
</div>

<!--
Source: new for this Deck; no PPT slide.

The deciding question is ownership, not size. Rule of thumb: if you would need
another team's permission to change it, call it through Nexus.
-->
