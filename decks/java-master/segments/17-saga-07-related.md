---
layout: default
---

# Idempotency key best practices

<v-clicks>

- **The same key on every retry.** Don't call `UUID.randomUUID()` in an Activity.
- **Build it from an ID the data already has:** `charge-{orderId}`
- **No such ID?** Workflow Run ID + Activity ID.
- **In a Workflow?** Pass it in from the Client, or use `Workflow.randomUUID()`.
- **Does the downstream service accept an idempotency key?** Send it directly to them and they won't process the same request twice.
- **They don't accept a key and you can't change that?** Your Activity code can check the key first: look up the operation, or record the key before calling.

</v-clicks>

<!--
Sources: docs.temporal.io/activity-definition#idempotency;
temporal.io/blog/idempotency-and-durable-execution#idempotency-keys;
temporal.io/blog/error-handling-in-distributed-systems#idempotency-the-unsung-hero;
temporal.io/blog/saga-pattern-made-easy#idempotency.

Six bullets in three pairs, one per click, in the order a developer meets them:
pick a key, generate it safely, then decide who enforces it.

- Same key on every retry. This is the whole point. A key minted inside the
  Activity changes per attempt, so the service sees every retry as new.
- An ID the data already has. Databases call this a natural key: an ID that
  exists in the business data (an order number, an invoice number) as opposed
  to one a system generated. If the data already has an `orderId` or
  `transferId`, use it, and make the key say what the operation is
  (`charge-…`, not just the ID) so two different operations on one order
  cannot collide.
- Run ID + Activity ID is the fallback when there is no such ID. The next
  slide shows it.
- Inside a Workflow, `UUID.randomUUID()` or a timestamp breaks replay. Have the
  Client generate the key and pass it in (closest to the user, which also
  covers a double-tapped button), or use `Workflow.randomUUID()`, which draws
  from the Workflow's seeded random and replays to the same value.
  `Workflow.sideEffect` also works: it runs once and records the result in
  Event History.
- The service accepts a key. The best case: the receiving service checks the
  key and, on a repeat, returns the first result instead of acting again.
  Stripe's `Idempotency-Key` header is the usual example. If you own the
  service, you can add this yourself: insert the key into a table with a unique
  constraint *before* doing the work, in the same transaction. A duplicate-key
  error means it already happened: skip and return the first result. Add a
  timestamp and prune old keys, or the table grows forever.
- It doesn't. Common with core banking and other legacy systems, which take no
  key and that you cannot change. Then the Activity does the checking itself,
  before it calls:
  - **Look it up first.** If the system can answer "did this already happen?"
    (find a payment by its order reference, read the account's recent
    postings), the Activity asks before acting, and returns the existing
    result if it finds one.
  - **Record it yourself.** Keep your own table of keys. Write the key as
    "started" before the call and "done", with the result, after it. On a
    retry, "done" means return the stored result without calling again.
  - **The gap.** "Started" without "done" means an attempt called the system
    and died before it could record what happened. The Activity cannot tell
    from its own table whether the call landed. Combine the two: look it up
    in the downstream system, and if that is impossible too, fail the Activity
    non-retryable and alert a human rather than guess. The guess that charges
    twice is the expensive one.
  - Temporal runs one attempt of an Activity at a time, but a timed-out
    attempt can still be running on a slow Worker when the retry starts. That
    is one more reason to set a Start-To-Close Timeout longer than the call
    can take.

This is only the outline. Idempotency against systems you cannot change could
fill a section of its own.
-->

---
layout: default
clicks: 2
---

# An idempotency key that survives retries

<div class="ik">
<div>
<p class="col-eyebrow">From the order ID</p>

```java
@Override
public String chargePayment(Order order) {
  String idempotencyKey = "charge-" + order.orderId();
  return payments.charge(order, idempotencyKey);
}
```

</div>
<div v-click="1">
<p class="col-eyebrow">Fallback: run ID + Activity ID</p>

```java
@Override
public String chargePayment(Order order) {
  ActivityInfo info = Activity.getExecutionContext().getInfo();
  String idempotencyKey = info.getWorkflowRunId() + "-" + info.getActivityId();
  return payments.charge(order, idempotencyKey);
}
```

</div>
</div>

<p class="ik-rule" v-click="2">Both keys are the same on every retry, so the card is charged once. Only the order ID stays the same if the Workflow is reset.</p>

<style>
.ik { display: grid; gap: 1.1rem; margin-top: 0.4rem; }
.ik :deep(pre.shiki) { margin: 0; padding: 0.6rem 0.9rem; }
.ik :deep(pre code), .ik :deep(pre .line) { font-size: 0.74rem !important; line-height: 1.15rem !important; }
.ik-rule { margin-top: 1.4rem !important; font-size: 1.05rem; color: var(--temporal-green); }
</style>

<!--
Sources: docs.temporal.io/activity-definition#idempotency and
docs.temporal.io/best-practices/error-handling#idempotence.
Code: snippets/src/main/java/io/temporal/devdays/essentials/idempotency/NaturalKeyChargeActivities.java
and RunKeyChargeActivities.java, run by IdempotencyTest: the stub gateway
charges and then throws once, the retry sends the same key, and the card is
charged once. It also runs the same order twice: the order-ID key is caught as a
repeat, the run-ID key is not.

The failure this prevents: the Worker calls the gateway, the gateway charges
the card, and the Worker crashes (or the response times out) before Temporal
hears about it. Temporal has no record of success, so it retries. Without a
key, the customer is charged twice. Activities run at least once.

- **Click 0 - the order ID.** The order already has an ID, so the key is
  built from it, named for the operation: `charge-ORD-123`, so a refund for the
  same order (`refund-…`, on "A compensation Activity") can never collide
  with it. The same
  order always gets the same key.
- **Click 1 - the fallback.** When the data has no ID of its own, the run ID plus
  the Activity ID is the same on every retry of this Activity, and different
  for every other Activity and every other Workflow. `getWorkflowRunId()` is the
  run of the Workflow that scheduled the Activity. (The older `getRunId()`
  returns the same value and is deprecated.)
- **Click 2 - why the order ID comes first.** A run ID belongs to one run. Reset
  a Workflow to before the charge and the charge runs again in a new run, with
  a new run ID, so it goes out with a new key and the gateway cannot tell it is
  a repeat. The order ID does not change with the run.

Here the payment service enforces the key: it drops the repeat. Most payment
APIs accept one (Stripe's `Idempotency-Key` header is the usual example). When
the system you call takes no key, the Activity checks before it calls: the
previous slide's notes cover how, and where that runs out.

Do not use `UUID.randomUUID()` inside the Activity: every attempt gets a new key,
which deduplicates nothing.
-->
