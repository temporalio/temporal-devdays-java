---
layout: section
---

<ZiggyHero scene="quiz">

# Quiz time!

</ZiggyHero>

<!--
Source: new for this Deck.

The second of three short quizzes, after Signals, Queries and Updates. Three
questions, one for each kind of message. Same routine: ten seconds, a show of
hands, then click to reveal.
-->

---
layout: default
class: quiz
---

# 1. A compliance officer approves a wire transfer from their review tool. The tool doesn't need anything back. What should it send?

- a) A Query
- b) A Signal
- c) A new Workflow Execution
- d) Nothing: the Workflow should poll the review tool from an Activity until it says yes

<p v-click class="quiz-answer">Answer: <strong>b</strong></p>

<!--
Source: new for this Deck, from the wire transfer in the Signals walkthrough.

(a) A Query reads state and must not change it. (c) The wire is already
waiting in a running Workflow; a new one would not reach it. (d) works, but it
is the long way round: `Workflow.await` waits for the Signal for free.

If someone says "an Update": that works too, but the tool would wait for the
handler to finish, and it doesn't need an answer. That is a Signal's job.
-->

---
layout: default
class: quiz
---

# 2. Which of these is true about a Query?

- a) Every Query is recorded as an Event in the Workflow's history
- b) A Query handler can call an Activity to fetch fresh data
- c) It returns a value, and it shouldn't change the Workflow's state
- d) It only works while the Workflow is still running

<p v-click class="quiz-answer">Answer: <strong>c</strong></p>

<!--
Source: new for this Deck.

(a) A Query is not an Event, so querying a Workflow a thousand times doesn't
grow its history at all. (b) The SDK refuses it: calling an Activity fails that
Query. (d) A completed Workflow still answers Queries, as long as a Worker is
running to replay it.

"Shouldn't" is the careful word in (c): the SDK lets a Query change a field,
but nothing records it, so a replay never sees it.
-->

---
layout: default
class: quiz
---

# 3. An Update's validator throws an exception. What happens?

- a) The Update is rejected: the caller gets an error, and nothing is written to history
- b) The Workflow fails
- c) Temporal retries the Update until the validator passes
- d) The handler runs anyway, and the exception is logged

<p v-click class="quiz-answer">Answer: <strong>a</strong></p>

<!--
Source: new for this Deck, from the `withdraw` validator in the Updates
walkthrough.

The caller gets a `WorkflowUpdateException`, and the Workflow carries on as if
the Update never arrived. That is what makes the validator the place to refuse
a withdrawal over the balance.

Once an Update is accepted it is different: to fail it from the handler, throw
an `ApplicationFailure`.
-->
