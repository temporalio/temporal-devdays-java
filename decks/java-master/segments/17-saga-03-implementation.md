---
layout: eyebrow-hero
eyebrow: IMPLEMENTATION
---

# The order fulfillment Workflow

Register a compensation before or after each step, and run all compensations in
**reverse order** on failure.

<!--
Source: Temporal docs, Saga pattern page (Implementation).

Twenty seconds. The docs page shows a compact version of this Workflow. Ours is
the same shape with one thing the docs' own best practices ask for: a failed
compensation must not stop the ones after it. The Java SDK ships a Saga helper,
`io.temporal.workflow.Saga`, and our code uses it:
`addCompensation` pushes one undo, `compensate()` runs them newest first. It
catches only `ActivityFailure`; the next slide says why.

The other way to write it: no helper, just a `Deque<Runnable>` in the Workflow,
`push` each undo, and a loop with its own try/catch that logs each failed
compensation. Same behaviour, more code, and you get to log every failure
yourself. The Saga helper swallows a failed compensation silently when
`continueWithError` is on; the failure still shows in the Event History as an
`ActivityTaskFailed` Event.
-->

---
layout: default
---

# Implementation: the unwind

<div class="uw">
<div class="uw-code">

```java {all|1-4|7|8|10|11|13|15-18|18|18|19}
@Override
public OrderResult fulfill(Order order) {
  Saga saga =
      new Saga(new Saga.Options.Builder().setContinueWithError(true).build());

  try {
    saga.addCompensation(undos::releaseInventoryIfReserved, order);
    activities.reserveInventory(order);

    saga.addCompensation(undos::refundPaymentIfCharged, order);
    activities.chargePayment(order);

    String trackingNumber = activities.dispatchCourier(order);
    return new OrderResult(order.orderId(), trackingNumber);
  } catch (ActivityFailure e) {
    log.warn("fulfillment failed for {}, unwinding: {}",
        order.orderId(), Shared.rootCause(e));
    saga.compensate();
    throw e;
  }
}
```

</div>
<SagaUnwind />
</div>

<style>
h1 { font-size: 1.8rem !important; margin-bottom: 0.5rem !important; }
.uw { display: grid; grid-template-columns: minmax(0, 1fr) 36%; gap: 1rem; height: 26.5rem; }
.uw-code { min-width: 0; overflow: hidden; }
.uw-code {
  --slidev-code-font-size: 0.7rem;
  --slidev-code-line-height: 1.02rem;
}
.uw-code :deep(pre.shiki) { margin: 0; padding: 0.55rem 0.7rem; }
.uw-code :deep(pre code), .uw-code :deep(pre .line) { font-size: 0.7rem !important; line-height: 1.02rem !important; }
</style>

<!--
Source: workshops/saga-order-fulfillment/solution/src/main/java/io/temporal/devdays/saga/OrderFulfillmentWorkflowImpl.java,
with its `newSaga()` and `unwind()` helpers inlined, and
components/SagaUnwind.vue.
Code: snippets/src/main/java/io/temporal/devdays/essentials/saga/OrderFulfillmentWorkflowImpl.java

Three minutes, ten clicks, one order whose courier fails. The left is the
Workflow; the right is what it owes and what the Temporal UI records, step by
step.

Out of frame, as fields of the class: two
`Workflow.newActivityStub(OrderActivities.class, ...)` stubs over the same five
Activities. `activities`, for the forward steps, has a 10 second Start-To-Close
Timeout and two attempts: a step that keeps failing gives up fast so the order
can unwind. `undos`, for the compensations, has no attempt limit and backs off
from 500 ms to at most 10 s, for up to 5 minutes: an undo that gives up strands
the stock or the money. The SDK does not know which Activity is an undo; the
stub you call it on decides how it retries.

- **Build 1 - the Saga.** A plain object, a list of undos, kept in Workflow
  state. If the Worker crashes, replay rebuilds it, so the Workflow still knows
  what it owes. `setContinueWithError(true)` means one failed undo does not
  strand the rest; the default stops the unwind at the first failure.
- **Builds 2-3 - register before the step.** `addCompensation` stores the
  method reference and its argument. Nothing runs yet. Then the reservation
  runs as an Activity, with its undo already on record.
- **Builds 4-5 - the same pair for the charge.** Registering first means a
  charge that lands and then reports failure is still refunded. That is why
  the undos are the `IfCharged` / `IfReserved` kind: they no-op when the step
  never happened.
- **Build 6 - the courier fails.** `dispatchCourier` is last, so it needs no
  undo. With no courier it throws a non-retryable `CourierUnavailable`.
- **Build 7 - catch `ActivityFailure` only.** That is the business failure a
  Saga compensates. A bug in Workflow code, such as a NullPointerException, is
  not caught: it fails the Workflow Task, not the Workflow, so Temporal retries
  the Task and you can fix and redeploy without refunding anyone. The log line
  uses `Workflow.getLogger`, which stays quiet on replay.
- **Builds 8-9 - newest first.** `compensate()` runs the refund, then the
  release. Each undo is an Activity on the `undos` stub, with its own retries.
  A failed undo is not logged by the Saga; it shows in the Event History as
  `ActivityTaskFailed`. In production, that is where you alert a human.
- **Build 10 - rethrow.** `throw e` ends the Execution Failed, so the caller
  learns the order did not go through. Compensating is not succeeding.

If asked about cancellation: a cancelled Workflow also lands in this `catch`,
but undos scheduled there are cancelled with it. Run the unwind inside
`Workflow.newDetachedCancellationScope` so they still run.

- **Stack.** Each `addCompensation` puts an undo on top. Nothing on the stack
  runs until the courier fails. Then `compensate()` starts from the top: the
  refund, registered last, runs first. The Saga does not actually remove
  anything from its list; the picture shows what is still owed.
- **Event History.** This is what the Temporal UI shows for the same run, in
  order: the forward Activities and the failed `dispatchCourier` come first,
  the two compensation Activities come second, and `WorkflowExecutionFailed`
  closes it. Workflow Task Events are left out, as the UI's compact view does.

Open a real failed run in the Temporal UI after this slide and point at the
same order of Events. The Workflow Type in the UI is
`OrderFulfillmentWorkflow`, the interface's name.
-->
