---
layout: section
---

<ZiggyHero scene="quiz">

# Quiz time!

</ZiggyHero>

<!--
Source: PPT slides 86-96, four of the original ten.

The first of three short quizzes, after Workers. These four cover the
Workflow/Activity split, the Start-To-Close Timeout and what a Worker is.

Read each question, give the room ten seconds, take a show of hands or a shout,
then click to reveal. Every wrong answer that gets said aloud is a teaching
moment; ask why before you reveal.
-->

---
layout: default
class: quiz
---

# 1. Which of the following is true about Workflow code?

- a) It can make HTTP calls directly to external services
- b) It must be deterministic and produce the same result on replay
- c) It runs on a separate server managed by Temporal Cloud
- d) It can start its own threads with `new Thread(...)` to run steps in parallel

<p v-click class="quiz-answer">Answer: <strong>b</strong></p>

<!--
Source: PPT slide 87.

Why the others are wrong: (a) HTTP belongs in an Activity. (c) Workflow code
runs in your Workers, never on the Server. (d) parallelism in a Workflow comes
from `Async.function` and `Promise`, which run on the SDK's own deterministic
threads. A thread you start yourself is invisible to replay.
-->

---
layout: default
class: quiz
---

# 2. Which of these belongs in an Activity, not a Workflow?

- a) `activities.submitOrder(order)`, on a stub from `Workflow.newActivityStub`
- b) `Promise.allOf(task1, task2, task3).get()`
- c) `paymentService.charge(orderId, amount)`
- d) `Workflow.await(() -> approved)`

<p v-click class="quiz-answer">Answer: <strong>c</strong></p>

<!--
Source: PPT slide 92.

(a), (b) and (d) are all Workflow-safe: (a) schedules an Activity through
Temporal rather than calling it, and (b) waits on `io.temporal.workflow.Promise`,
not a `CompletableFuture`. (c) talks to the outside world. It might charge the
card twice on replay, or not at all.
-->

---
layout: default
class: quiz
---

# 3. `setStartToCloseTimeout` in an Activity's `ActivityOptions` controls:

- a) How long the entire Workflow may run before timing out
- b) How long a single attempt of the Activity may run before Temporal considers it failed
- c) How long Temporal waits before scheduling the first retry
- d) How long the Worker polls before giving up on a Task Queue

<p v-click class="quiz-answer">Answer: <strong>b</strong></p>

<!--
Source: PPT slide 93.

It resets on every retry. The deadline across all attempts is
`setScheduleToCloseTimeout`. (c) is `RetryOptions`' `setInitialInterval`.
-->

---
layout: default
class: quiz
---

# 4. A Temporal Worker is:

- a) A cloud process managed by Temporal that runs your code
- b) A process **you** run that hosts your Workflow and Activity code and polls a Task Queue
- c) A thread inside the Temporal Server that executes scheduled Workflows
- d) A load balancer that distributes work across Temporal Namespaces

<p v-click class="quiz-answer">Answer: <strong>b</strong></p>

<!--
Source: PPT slide 96.

If anyone picked (a) or (c), go back to the big picture slide for thirty
seconds. It is the most important misconception to clear.
-->
