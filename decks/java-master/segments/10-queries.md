---
layout: section
---

<ZiggyHero scene="query">

# Java Queries

Reading state out of a running Workflow.

</ZiggyHero>

<!--
Source: PPT slides 80-85.

The mirror of Signals, and a short segment. Signals deliver data in, Queries
read data out.
-->

---
layout: code-walkthrough
heading: Java Queries
notes:
  - State the Query will expose. A plain field
  - The Workflow method updates it as it goes
  - "Same pattern as Signals: <code>@QueryMethod</code> on the interface. The return type is what the caller gets back"
  - Unlike Signals, Queries <strong>return a value</strong>. A read-only view into Workflow state
  - The return value can be anything serializable, not just a String. Queries can take arguments too
  - "Read-only: the SDK refuses Activities, timers and sleeps here, but it won't stop you changing a field"
---

::code::

```java {all|11|15|6-7|19-21|7|19-21}
@WorkflowInterface
public interface LoanWorkflow {
  @WorkflowMethod
  LoanResult process(Loan loan);

  @QueryMethod
  String getLoanStatus();
}

public class LoanWorkflowImpl implements LoanWorkflow {
  private String status = "underwriting";

  @Override
  public LoanResult process(Loan loan) {
    status = "approved";
    return new LoanResult(loan.loanId(), status);
  }

  @Override
  public String getLoanStatus() {
    return status;
  }
}
```

<!--
Source: PPT slides 81-85.
Code: snippets/src/main/java/io/temporal/devdays/essentials/queries/LoanWorkflow.java
and LoanWorkflowImpl.java, run by QueriesTest.

The scenario: a loan application moves through underwriting to a decision, and
the customer checks progress in the bank's app. Each refresh of that page is a
Query.

- **Build 1 - the state.** Any field on the implementation.
- **Build 2 - the update.** Nothing re-registers the handler. It reads the
  field, so it returns whatever the field holds at the moment it is asked: a
  live view, not a snapshot.
- **Build 3 - `@QueryMethod`.** Same shape as a Signal, with one difference
  worth pointing at: the return type. The SDK refuses a `void` Query method.
  Queries return data; Signals deliver it.
- **Build 4 - the handler.** Just a method that returns the field. A Query
  that throws fails that Query for the caller (`WorkflowQueryException`), not
  the Workflow.
- **Build 5 - the types.** A record works as well as a String. And a Query may
  take arguments: `@QueryMethod double getMonthlyPayment(int termMonths)`
  declares a Query that takes a term in months and returns the payment.
- **Build 6 - read-only.** The next slide takes this apart: what the SDK
  refuses in a Query, and what it lets through.

Why it matters: a Client can send a Query at any point during execution without
waiting for completion. The customer's app, a branch officer's screen, a
support tool. Queries also answer after the Workflow has completed. And a Query
costs nothing in history. It is not an Event, so querying a Workflow a thousand
times does not grow its history by a byte.

Demo line: `temporal workflow query --workflow-id <id> --name getLoanStatus`.
-->

---
layout: default
clicks: 6
---

# What a Query can't do

<div class="limits">
<div class="side cant">
<p class="col-eyebrow">The SDK refuses it</p>
<h3>Can't</h3>
<ul>
<li v-click="1">Call an Activity</li>
<li v-click="2">Start a Child Workflow</li>
<li v-click="3">Sleep, await or start a timer</li>
</ul>
<p class="foot" v-click="4">Each one fails that Query. The Workflow keeps running.</p>
</div>
<div class="side shouldnt">
<p class="col-eyebrow">The SDK lets it through</p>
<h3>Shouldn't</h3>
<ul>
<li v-click="5">Change a field. It isn't recorded, so a replay never sees it</li>
<li v-click="6">Call an API or a database directly</li>
</ul>
</div>
</div>

<style>
.limits { display: grid; grid-template-columns: 1fr 1fr; gap: 1.2rem; margin-top: 0.4rem; }
.limits .side {
  padding: 1rem 1.2rem 1.1rem; border-radius: 0.7rem;
  border: 1px solid var(--temporal-border); background: var(--temporal-bg-elev);
}
.limits h3 { margin: 0.1rem 0 0.7rem !important; font-size: 1.5rem !important; font-weight: 600; }
.limits .cant h3 { color: #ff6b6b; }
.limits .shouldnt h3 { color: #f08a24; }
.limits ul { margin: 0 !important; padding-left: 1.1rem !important; }
.limits li { font-size: 1rem !important; line-height: 1.4 !important; margin: 0 0 0.5rem !important; }
.limits .foot {
  margin: 0.9rem 0 0 !important; padding-top: 0.7rem; border-top: 1px solid var(--temporal-border);
  font-size: 0.88rem !important; color: var(--temporal-text-muted);
}
/* Both cards keep one height, so the right one does not look unfinished. */
.limits .side { display: flex; flex-direction: column; }
</style>

<!--
Code: snippets/src/main/java/io/temporal/devdays/essentials/queries/QueryLimits.java,
run by QueriesTest: each "can't" fails its Query, and a field change goes
through without adding an Event.

Clicks: the three things the SDK refuses, one at a time, then what happens
when you try. Then the two it lets through.

This is an intro: say the rule and move on. The non-determinism story below
is for when someone asks.

Can't. Inside a Query handler, the Java SDK throws
`ReadOnlyException` for anything that would add a command to the Workflow:
scheduling an Activity, `Workflow.sleep`, `Workflow.await`, a timer, and also
`Workflow.sideEffect` and `Workflow.randomUUID`. Starting a Child Workflow is
refused too, with a less helpful `java.lang.Error` ("Called from non workflow
or workflow callback thread"). In every case the caller gets a
`WorkflowQueryException` and the Workflow carries on untouched.
`Workflow.currentTimeMillis()` and `Workflow.getLogger()` are allowed.

Shouldn't. A Query runs on the Worker's in-memory copy of the Workflow, and
a Query is not an Event, so nothing it does is recorded. Change a field and
the change is real in that copy: later Queries see it, and so does the
Workflow, for as long as that copy stays in the Worker's cache. When the
Workflow is next rebuilt by replay (a cache eviction, a Worker restart, a
different Worker), the change is gone.

If the field only feeds data, the live run and any replay disagree with no
error at all. If it feeds a decision (`if (attempts > 3) escalate()`), the
replay takes a different branch, issues different commands than the
history recorded, and fails with a non-determinism error, possibly days later
and nowhere near the Query that caused it.

Calling an API or a database directly is the same rule as everywhere else in
Workflow code: the SDK can't detect it, and it makes the Query's answer depend
on something replay can't reproduce. If a Query needs outside data, keep that
data in a Workflow field that an Activity filled in.
-->
