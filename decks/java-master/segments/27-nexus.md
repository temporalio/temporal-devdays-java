---
layout: feature-grid
eyebrow: REFRESHER
title: Four words you already know
columns: 4
items:
  - title: WORKFLOW
    body: Your business process as code. Durable, it survives crashes and restarts.
  - title: ACTIVITY
    body: One step that touches the outside world. Retried for you when it fails.
  - title: WORKER
    body: Your process that runs both. No Worker, nothing runs.
  - title: NAMESPACE
    body: A team's own space for Workflows. Its own access, limits and history.
---

<!--
Time: 0:00-3:00. Source: Temporal docs, Concepts (Workflows, Activities, Workers, Namespaces).

Thirty seconds on the first three; the room knows them. Land the fourth: a
Namespace is a team's boundary. Everything today is about crossing one.

Interaction: hands up, "Who has more than one team building on Temporal?" Then
"Who has had to call another team's Workflow?" Keep the hands in mind: those
people are the audience for the next slide.
-->

---
layout: default
---

# The 3 AM failure

<div class="cols-2">
<div>

<p class="col-eyebrow">The story</p>

- Compliance's check runs as an Activity **in Payments' Worker**.
- 3 AM: Compliance ships a bad change. The shared Worker crashes.
- **Every payment stops**, even the ones that never needed Compliance.

</div>
<div>

<p class="col-eyebrow">One Worker, one Namespace</p>

<pre class="tree">payments-namespace
└─ Monolith Worker
   ├─ PaymentProcessingWorkflow
   ├─ PaymentActivities
   └─ <b>ComplianceActivities</b> ← theirs</pre>

</div>
</div>

<style>
.tree { font-family: var(--slidev-code-font-family, monospace); font-size: 0.8em; line-height: 1.7; margin: 0;
  background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.12); border-radius: 10px; padding: 0.9em 1.1em; }
.tree b { color: #b28cff; font-weight: 600; }
</style>

<!--
Time: 3:00-5:00. Source: the lab's starting code (workshops/nexus-payments-compliance,
Challenge 1).

Tell it as a story, not a slide. Their outage is your outage: that is the blast
radius. Each team also ships on the other's schedule, because their code is in
your Worker.
-->

---
layout: default
---

# Predict, then watch

**You stop the shared Worker and send three payments.**
TXN-D fails validation, so it never needs Compliance. What happens to TXN-D?

<div class="poll">

- **A.** It completes: it never touches Compliance
- **B.** It waits with the others
- **C.** It fails

</div>

<p v-click class="quiz-answer">Answer: <strong>B</strong>. One Worker runs every step for both teams. When it stops, everything stops.</p>

<!--
Time: 5:00-9:00. Live demo, the lab's own Control Panel.

Before the session: bash workshops/nexus-payments-compliance/sandbox/demo.sh monolith
then open http://localhost:8090 in a browser tab beside the slides.

1. Take the vote: hands for A, B, C. Most rooms pick A.
2. In the dock: Start the Monolith, Send payments. All three complete.
3. Stop the Monolith (it is killed, like a crash). Send payments again.
   All three stay Running, TXN-D included. Open TXN-D: its history stops at
   WorkflowTaskScheduled. Not even validation ran.
4. Click to reveal B. Start the Monolith: they finish.

Fallback if the live panel fails: decks/java-master/public/nexus/01-monolith.mp4
(record it in rehearsal from the same script).
-->

---
layout: default
---

# How do your teams call each other today?

<div class="compare-table">

| Today | What hurts |
| :--- | :--- |
| HTTP or gRPC between services | You build retries, timeouts, idempotency and a gateway, then lose state on a crash |
| Signals into the other team's Workflow | Both sides hand-wire the reply; you need their Namespace's credentials |
| One shared Namespace | No isolation: one team's load, bugs and access are everyone's |
| A Child Workflow | Same Namespace, so the same shared blast radius |

</div>

<style>
.compare-table table, .compare-table th, .compare-table td { font-size: 17px !important; padding-top: 0.35em !important; padding-bottom: 0.35em !important; }
.compare-table td, .compare-table th { padding-top: 0.45em; padding-bottom: 0.45em; }
</style>

<!--
Time: 9:00-13:00. Interaction: poll. "Hands up: which of these do you do today?"
Read the rows one at a time and count hands. Ask the biggest group what broke
last time. Do not argue with anyone's answer; every row works, and every row
costs something. The next slide names what removes that cost.
-->

---
layout: eyebrow-hero
eyebrow: TEMPORAL NEXUS
---

# Call another team's Workflow, in another Namespace, as easily as calling an Activity

And wait for it, durably.

<!--
Time: 13:00-14:00. Source: Temporal docs, Evaluate > Nexus.

This is the one sentence. Say it slowly, then say it again. Everything else
today is detail. If the room remembers one thing, it is this slide.
-->

---
layout: feature-grid
eyebrow: WHY TEAMS USE IT
title: Three things change
columns: 3
items:
  - title: OWN YOUR CODE
    body: Teams share a typed contract, not Workers or code. Each ships on its own schedule.
  - title: CONTAIN FAILURES
    body: When Compliance is down or failing, Payments keeps taking work. Each Namespace holds its own blast radius.
  - title: DURABLE ACROSS THE BOUNDARY
    body: The call is retried and waited on by Temporal. No gateway, queue or signal glue to build.
---

<!--
Time: 14:00-16:00. Source: Temporal blog, "Temporal Nexus is now generally
available"; Temporal docs, Evaluate > Nexus.

Do not read the cards. Show the third one live on the next slide.
-->

---
layout: default
---

# Watch it hold

**Same lab, after the split.** Payments and Compliance each have a Worker, in their own Namespace.

<div class="poll">

1. Stop Compliance, send payments. **Which finish?**
2. Start it, set Compliance's failure rate to **80%**. **Where do the retries happen?**
3. Back to **0%**. **Did anything get lost?**

</div>

<!--
Time: 16:00-19:00. Live demo.

Before the session: bash workshops/nexus-payments-compliance/sandbox/demo.sh split
(keeps the same tab at http://localhost:8090; the dock now has two Worker chips
and the failure-rate button).

1. Ask question 1, then Stop Compliance and Send. TXN-D completes at once;
   TXN-A and TXN-C stay Running. Open TXN-A, click the checkCompliance bar: the
   Pending Nexus Operation panel shows the attempt count climbing. No retry
   code in Payments.
2. Start Compliance, set 80%, Send. Switch the UI to compliance-namespace: the
   Activity's attempts climb there, not in Payments.
3. Set 0%: everything completes. Nothing lost.

Fallback: decks/java-master/public/nexus/02-split.mp4.
-->

---
layout: default
clicks: 5
---

# Four words, one picture

<NexusMap />

<!--
Time: 19:00-21:00. Source: Temporal docs, "How Nexus works" (Service, Operation,
Endpoint, Handler).

Click through. Five clicks: Service, Endpoint, Handler, the handler's Workflow,
one call. The analogies carry it: a menu, a front desk, a kitchen.

The Operation is one item on the menu: checkCompliance. The Endpoint is a name,
not an address; Payments never learns Compliance's Namespace or Task Queue.

Leave out sync vs async, tokens, callbacks and the Registry unless asked.
They are in the Q&A bank below.
-->

---
layout: default
---

# Spot the difference

<p class="col-eyebrow">Before: an Activity in your Worker</p>

```java
private final ComplianceActivities compliance =
        Workflow.newActivityStub(ComplianceActivities.class, OPTIONS);

ComplianceResult approve(ComplianceRequest request) {
    return compliance.checkCompliance(request);
}
```

<p class="col-eyebrow">After: Compliance's Workflow, through Nexus</p>

```java
private final ComplianceNexusService compliance =
        Workflow.newNexusServiceStub(ComplianceNexusService.class);

ComplianceResult approve(ComplianceRequest request) {
    return compliance.checkCompliance(request);
}
```

<style>
.slidev-layout { --slidev-code-font-size: 16px; --slidev-code-line-height: 21px; }
.slidev-code, .slidev-code * { font-size: 16px !important; line-height: 21px !important; }
.col-eyebrow { margin-top: 0.3rem !important; }
</style>

<p v-click class="quiz-answer">Two changes: the type and the factory. The call line stays.</p>

<!--
Time: 21:00-23:00. Code: snippets/src/main/java/io/temporal/devdays/essentials/nexus/
BeforeNexus.java and AfterNexus.java.

Interaction: "Spot the difference. Shout it out." Give it fifteen seconds. Then
click. The point: adopting Nexus on the caller's side is a field, not a rewrite.

Where does the Endpoint go? Once, on the Worker:
WorkflowImplementationOptions.setNexusServiceOptions maps the Service name to
"compliance-endpoint". Learners write that in the lab.
-->

---
layout: default
---

# The other side: the menu and the front desk

<p class="col-eyebrow">The menu: a Nexus Service</p>

```java
@Service
public interface ComplianceNexusService {
    @Operation
    ComplianceResult checkCompliance(ComplianceRequest request);
}
```

<p class="col-eyebrow">The front desk: one command</p>

```bash
temporal operator nexus endpoint create \
  --name compliance-endpoint \
  --target-namespace compliance-namespace \
  --target-task-queue compliance-risk
```

<!--
Time: 23:00-23:30. Code: snippets/.../nexus/ComplianceNexusService.java.
Source: Temporal docs, Java Nexus feature guide.

The contract is the only code both teams share. The Endpoint is created once,
in the cluster, by whoever owns it.
-->

---
layout: default
---

# The other side: the kitchen

<p class="col-eyebrow">The kitchen: a handler</p>

```java
@ServiceImpl(service = ComplianceNexusService.class)
public class ComplianceNexusServiceImpl {
    @OperationImpl
    public OperationHandler<ComplianceRequest, ComplianceResult> checkCompliance() {
        return WorkflowRunOperation.fromWorkflowMethod((context, details, input) ->
                Nexus.getOperationContext().getWorkflowClient().newWorkflowStub(
                        ComplianceWorkflow.class,
                        WorkflowOptions.newBuilder()
                                .setWorkflowId("compliance-" + details.getRequestId())
                                .build())
                        ::run);
    }
}
```

<style>
.slidev-layout { --slidev-code-font-size: 15px; --slidev-code-line-height: 23px; }
.slidev-code, .slidev-code * { font-size: 15px !important; line-height: 23px !important; }
</style>

<!--
Time: 23:30-24:00. Code: snippets/.../nexus/ComplianceNexusServiceImpl.java.
Source: Temporal docs, Java Nexus feature guide.

Thirty seconds: just point. The handler starts a Workflow Compliance already
owns, so the work is durable on their side. The Compliance Worker registers it
with
worker.registerNexusServiceImplementation(...). Learners write all four in the lab.
-->

---
layout: default
---

# Which one?

<div class="compare-table">

| | Activity | Child Workflow | Nexus Operation |
| :--- | :--- | :--- | :--- |
| Runs | in your Worker | in your Namespace | in **another team's** Namespace |
| Code | yours | yours | theirs, behind a contract |
| Use it for | one step that talks to the world | splitting your own big Workflow | calling another team's capability |
| A failure there | is your failure | is your failure | stays theirs; you wait durably |

</div>

<style>
.compare-table table, .compare-table th, .compare-table td { font-size: 17px !important; padding-top: 0.35em !important; padding-bottom: 0.35em !important; }
.compare-table td, .compare-table th { padding-top: 0.45em; padding-bottom: 0.45em; }
</style>

<!--
Time: 24:00-25:30. Source: Temporal docs, Evaluate > Nexus ("When to use");
learner feedback asked for exactly this comparison.

Rule of thumb: if it is your code, an Activity or a Child Workflow. If it is
another team's, or should be isolated from yours, Nexus.
-->

---
layout: default
---

# Myth or fact?

<div class="myths">

1. Nexus bypasses Namespace isolation. <span v-click class="quiz-answer">**Myth.** Each team keeps its Namespace. Calls go only through an Endpoint you create; Cloud controls who may call it.</span>
2. Nexus is still pre-release in Java. <span v-click class="quiz-answer">**Myth.** GA since Java SDK 1.28, in Cloud and self-hosted. This lab uses only stable APIs.</span>
3. Adopting it means re-architecting. <span v-click class="quiz-answer">**Myth.** In the lab it is six small changes, and the call line never moves.</span>
4. Each Endpoint can use its own encryption key. <span v-click class="quiz-answer">**Fact, experimental.** In Java SDK 1.42.0 a codec learns each payload's Endpoint, so it can pick a key per Endpoint.</span>

</div>

<style>
.myths li, .myths li * { font-size: 20px !important; line-height: 1.4 !important; }
.myths li { margin-bottom: 0.45em; }
.myths .quiz-answer { display: block; margin-top: 0.25em; }
</style>

<!--
Time: 25:30-27:30. Interaction: read each statement, hands up for "myth", then
"fact", then click. These are the misconceptions customers raised most.

Sources: Temporal blog, "Temporal Nexus is now generally available"; Java SDK
1.28.2 release notes ("Nexus is now generally available"); Java SDK 1.42.0,
io.temporal.payload.context.NexusSerializationContext (marked @Experimental).
-->

---
layout: default
---

# The lab: seven Challenges, one change each

<div class="lab-map">
  <div><b>1</b>Run the monolith, then break it<small>no code</small></div>
  <div><b>2</b>Write the contract<small>@Service · @Operation</small></div>
  <div><b>3</b>Write the handler<small>fromWorkflowMethod</small></div>
  <div><b>4</b>Register the handler<small>Compliance's own Worker</small></div>
  <div><b>5</b>Point Payments at the Endpoint<small>one command · one map</small></div>
  <div><b>6</b>Call through Nexus<small>the call line stays</small></div>
  <div><b>7</b>Cut the cord, break it again<small>down · failing · fine</small></div>
</div>

Two tabs: **Code** (your editor) and **Lab** (the Temporal UI with the Control Panel you just watched).

<style>
.lab-map { display: grid; grid-template-columns: repeat(7, 1fr); gap: 0.5rem; margin: 1.2rem 0 1.4rem; }
.lab-map div { border: 1px solid rgba(255,255,255,0.14); border-radius: 12px; padding: 0.7rem 0.6rem; font-size: 0.78em; line-height: 1.3; background: rgba(255,255,255,0.04); }
.lab-map b { display: block; font-size: 1.6em; color: #9a9eff; margin-bottom: 0.25rem; }
.lab-map small { display: block; margin-top: 0.4rem; opacity: 0.65; font-size: 0.85em; }
</style>

<!--
Time: 27:30-30:00. Source: workshops/nexus-payments-compliance/instruqt.

Every Challenge starts with a Predict scene: guess, then open the answer and
watch it play. Every Check runs their code and names the file and TODO if
something is missing. Challenge 7 repeats the demo they just saw, in their own
lab.

Handoff, out loud: "Close the slides, open the lab link, start Challenge 1."
-->
