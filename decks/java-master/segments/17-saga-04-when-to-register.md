---
layout: default
clicks: 6
---

# When to register an undo

<div class="wr">
<div class="wr-col">
<p class="col-eyebrow">Register after the step</p>
<div class="wr-code">

```java
activities.chargePayment(order);
saga.addCompensation(undos::refundPaymentIfCharged, order);
```

<span class="wr-tag bad" v-click="1">✗ throws</span>
<span class="wr-strike" v-click="2"></span>
</div>
<p class="wr-out bad" v-click="1">The bank takes the money, then the call times out.</p>
<p class="wr-out bad" v-click="2">The next line never runs. The charge stays, and nothing refunds it.</p>
</div>

<div class="wr-col" v-click="3">
<p class="col-eyebrow">Register before the step</p>
<div class="wr-code">

```java
saga.addCompensation(undos::refundPaymentIfCharged, order);
activities.chargePayment(order);
```

<span class="wr-tag bad wr-line2" v-click="4">✗ throws</span>
</div>
<p class="wr-out good" v-click="4">Same failure. The refund is already registered, so <code>compensate()</code> runs it.</p>
<p class="wr-out good" v-click="5">The charge never happened? <code>refundPaymentIfCharged</code> finds nothing and does nothing.</p>
</div>
</div>

<p class="wr-rule" v-click="6">Register the undo <strong>before</strong> the step, and make it safe to run when the step never happened.</p>

<style>
.wr { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; margin-top: 1rem; }
.wr-col { min-width: 0; }
.wr-code { position: relative; }
.wr-code :deep(pre.shiki) { margin: 0; padding: 0.7rem 0.9rem; }
.wr-code :deep(pre code), .wr-code :deep(pre .line) { font-size: 0.72rem !important; line-height: 1.2rem !important; }
.wr-tag {
  position: absolute; right: 0.6rem; top: 0.7rem;
  font-family: "Inter", sans-serif; font-size: 0.62rem; font-weight: 600;
  line-height: 1.2rem; padding: 0 0.45rem; border-radius: 0.3rem;
}
.wr-tag.wr-line2 { top: 1.9rem; }
.wr-tag.bad { color: #fff; background: var(--temporal-red); }
.wr-strike {
  position: absolute; left: 0.7rem; right: 0.7rem; top: 2.45rem;
  height: 2px; background: var(--temporal-red);
  transform-origin: left; transition: transform 0.5s ease, opacity 0.2s;
}
.wr-strike.slidev-vclick-hidden { transform: scaleX(0); }
.wr-out { margin: 0.9rem 0 0 !important; font-size: 1rem; line-height: 1.35; padding-left: 0.7rem; border-left: 3px solid; }
.wr-out.bad { border-color: var(--temporal-red); }
.wr-out.good { border-color: var(--temporal-green); }
.wr-out code { font-size: 0.8em !important; padding: 0.05em 0.3em !important; }
.wr-rule { margin-top: 2.2rem !important; font-size: 1.15rem; text-align: center; color: var(--temporal-green); }
</style>

<!--
Source: Temporal docs, Saga pattern page (When to register compensations), shown
as code instead of the docs' two lists.
Code: the left block is snippets/src/main/java/io/temporal/devdays/essentials/saga/RegisterAfterWorkflowImpl.java;
the right block is the order Workflow on the previous slide. SagaTest runs both
with a charge that lands and then fails: registered after, the charge is never
refunded; registered first, it is.

Two minutes. The two blocks are the same two lines in a different order.

- **Click 1 - the charge throws.** `chargePayment` reaches the payment gateway,
  the money moves, and then the call times out before the Activity reports
  success. The Workflow sees an `ActivityFailure`.
- **Click 2 - the next line never runs.** The exception jumps straight to the
  `catch`. The refund was never registered, so `compensate()` releases the
  stock and stops. The customer has been charged for an order that failed.
- **Click 3 - the other order.** Register first, then charge.
- **Click 4 - same failure.** This time the refund is already on the Saga, so
  the unwind refunds the charge.
- **Click 5 - the price.** The undo now runs even when its step did nothing at
  all, so it has to check first. That is why it is called
  `refundPaymentIfCharged`, and why the next slide gives it an idempotency key.
- **Click 6 - the rule.**

Ask the room which of the order's steps is truly atomic. Neither: any call
that crosses a network can land and then fail on the way back.

The docs also list when registering after is fine: when the step is truly
all-or-nothing, so it either landed and returned, or did nothing. It is simpler,
because the undo never has to check whether the step happened. It also has one
case where it is required: when the undo needs what the step returned, such as a
payment confirmation the refund must quote.
`saga.addCompensation(activities::refundPayment, order, confirmation)` can only
be written after `processPayment` returns `confirmation`. Then the undo cannot
exist before the step, and the step had better be atomic.
Code: snippets/src/main/java/io/temporal/devdays/essentials/saga/TitleTransfer.java
(no slide shows it; SagaTest runs it).
-->

---
layout: code-walkthrough
heading: A compensation Activity
notes:
  - "An undo is an ordinary <strong>Activity</strong>: it calls the payment API to reverse the charge"
  - "An <strong>idempotency key</strong>, because the undo will be retried. Two calls, one refund"
  - "The forward step"
  - "It gets a <strong>deadline</strong>: the customer is waiting, so after 2 minutes we give up and roll back"
  - "The undo"
  - "No deadline, no attempt cap, <strong>no Retry Policy at all</strong>: the defaults retry forever, with backoff"
---

::code::

```java {all|2-6|4|9-15|14|17-22|20-22}
// PaymentActivitiesImpl.java
@Override
public void refundPayment(Order order) {
  String idempotencyKey = "refund-" + order.orderId();
  payments.refund(order.orderId(), idempotencyKey);
}

// ChargeThenRefundWorkflowImpl.java
private final PaymentActivities charges =
    Workflow.newActivityStub(
        PaymentActivities.class,
        ActivityOptions.newBuilder()
            .setStartToCloseTimeout(Duration.ofSeconds(10))
            .setScheduleToCloseTimeout(Duration.ofMinutes(2))
            .build());

private final PaymentActivities refunds =
    Workflow.newActivityStub(
        PaymentActivities.class,
        ActivityOptions.newBuilder()
            .setStartToCloseTimeout(Duration.ofSeconds(10))
            .build());
```

<!--
Code: snippets/src/main/java/io/temporal/devdays/essentials/sagacompensation/PaymentActivitiesImpl.java
and ChargeThenRefundWorkflowImpl.java, run by SagaCompensationTest: the refund
endpoint is down for three attempts, the fourth succeeds, and the customer is
refunded once. Two stubs over one `@ActivityInterface`, because each gets its
own `ActivityOptions`: `charges` for the forward step, `refunds` for the undo.

The question this answers, because someone always asks it: "if the API is
down, wouldn't the compensation fail too?" Yes, at first, and that is fine.

- **Build 1 - the Activity.** A compensation is not special to Temporal. It is
  an Activity like any other, that happens to undo something.
- **Build 2 - the key.** The undo will be retried, maybe many times, and an
  attempt can succeed at the payment API and still time out on the way back.
  The idempotency key makes the repeat harmless.
- **Builds 3 and 4 - the forward step has a deadline.**
  `setScheduleToCloseTimeout` bounds every attempt and retry together. The
  customer is waiting, so after two minutes the charge gives up, and the Saga
  rolls back.
- **Builds 5 and 6 - the undo has none.** No `setScheduleToCloseTimeout`, and
  no `setRetryOptions` at all: the default Retry Policy has unlimited attempts,
  so Temporal keeps retrying with backoff (1 second, doubling, capped at 100
  seconds between attempts) whether the API is back in ten minutes or two days.
  To hit a struggling API less often, raise `setMaximumInterval`; that spaces
  the attempts out without ever giving up. The Workflow waits durably; nothing
  is lost. A bill collector who never gets tired: the API can hide, but not
  forever.

Why the asymmetry: giving up on a forward step costs you a sale. Giving up on
an undo leaves a ghost charge on a customer's card, which is worse than being
slow.

If the API is gone for good (the vendor went out of business), retrying will
never succeed, and that is where a human comes in. Alert on attempts that have
been failing for hours; the Web UI shows the attempt count and the last error
on the pending Activity. Fix the cause, or complete it by hand, and the
Workflow carries on.
-->
