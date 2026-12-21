---
layout: section
---

<ZiggyHero scene="quiz">

# Quiz time!

</ZiggyHero>

<!--
Source: new for this Deck.

The last of three short quizzes, one question for each advanced section, in the
order they ran. Same routine: ten seconds, a show of hands, then click to
reveal.
-->

---
layout: default
class: quiz
---

# 1. When should a step be a Child Workflow instead of an Activity?

- a) When it calls an external API
- b) Whenever you want the step to be retried
- c) When the work needs its own Workflow ID and history, like one per customer
- d) When it finishes in under a second

<p v-click class="quiz-answer">Answer: <strong>c</strong></p>

<!--
Source: new for this Deck, from "Child Workflow vs Activity: the decision".

(a) is exactly what an Activity is for. (b) Activities are retried too, by
their Retry Policy. (d) Speed has nothing to do with it.
-->

---
layout: default
class: quiz
---

# 2. A parent Workflow completes while its child is still running, and nobody set a Parent Close Policy. What happens to the child?

- a) It keeps running on its own
- b) Temporal terminates it
- c) Temporal asks it to cancel
- d) It continues as new under the parent's Workflow ID

<p v-click class="quiz-answer">Answer: <strong>b</strong></p>

<!--
Source: new for this Deck, from "Parent-child lifecycle".

`TERMINATE` is the default. (a) is `ABANDON` and (c) is `REQUEST_CANCEL`, and
you have to ask for either one. (d) isn't a thing.
-->

---
layout: default
class: quiz
---

# 3. Your order Workflow is about to charge the card. When should it register the refund?

- a) After the charge returns successfully, so the Workflow only ever refunds money it knows it actually took
- b) Only at the end, once every step has succeeded
- c) Never: Temporal refunds the charge automatically when a later step fails
- d) Before the charge, with a refund that does nothing if no charge went through

<p v-click class="quiz-answer">Answer: <strong>d</strong></p>

<!--
Source: new for this Deck, from "When to register an undo".

(a) is the tempting one. A charge can land at the payment provider and then
report a failure, a timeout for example. If the refund was only going to be
registered after the charge returned, it never is, and the customer pays for
an order that was rolled back. (b) is too late for anything that fails before
the end. (c) Temporal runs the compensations you write; it doesn't know what
undoing a charge means.
-->

---
layout: default
class: quiz
---

# 4. An Activity calls an API that stops responding. Its Start-To-Close Timeout is two hours. What lets Temporal notice in seconds instead?

- a) A Retry Policy with more attempts and a shorter initial interval, so a failed call is retried sooner
- b) Querying the Workflow every few seconds
- c) The Activity sends Heartbeats, and has a Heartbeat Timeout
- d) Calling the API from the Workflow instead

<p v-click class="quiz-answer">Answer: <strong>c</strong></p>

<!--
Source: new for this Deck, from "Why Heartbeats?".

The Activity is stuck in the call, so it misses its next Heartbeat, and the
Heartbeat Timeout fires. (a) Retries only start once the attempt has failed,
and without Heartbeats that takes the full two hours. (b) A Query reads the
Workflow's state; it can't see inside a running Activity. (d) Workflow code
can't call an API at all.
-->

---
layout: default
class: quiz
---

# 5. A Workflow calls Continue-As-New. Which of these is true?

- a) It gets a new Workflow ID, so callers have to look it up
- b) The new run re-runs every Activity the previous run completed
- c) The previous run's history is deleted straight away
- d) It keeps its Workflow ID, starts with an empty history, and gets only the state you pass it

<p v-click class="quiz-answer">Answer: <strong>d</strong></p>

<!--
Source: new for this Deck, from "One Workflow, many runs".

(a) The Workflow ID stays the same; only the Run ID changes, so Signals and
`getResult` reach the current run. (b) Nothing is replayed into the new run,
which is the whole point: it starts from the state you hand it, like
`cyclesCompleted`. (c) The old run stays visible in the Web UI as
Continued-As-New until the Namespace's retention period removes it, like any
closed Workflow.
-->
