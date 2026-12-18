---
layout: section
---

<ZiggyHero scene="juggle">

# A simple feature

Route a support ticket. How hard can it be?

</ZiggyHero>

<!--
The arc of this segment: a support-ticket flow that fits on a notepad, the
code it turns into, the scaffolding production demands on top of it, and then
the one line that matters, as an Activity Temporal runs for you.

One call carries the whole segment: assignAgent(). Watch it stay the same
while everything around it changes.
-->

---
layout: center
---

<img src="/images/why-tickets/notepad-sketch.jpg" alt="A hand-drawn flowchart on a hotel notepad titled process_ticket: low, medium and high priority paths through auto-respond, knowledge base, assign agent, senior agent, investigate, escalate and resolve" class="sketch" />

<style scoped>
.sketch {
  max-height: 470px;
  margin: 0 auto;
  border-radius: 0.4rem;
  box-shadow: 0 1.5rem 3rem rgba(0, 0, 0, 0.5);
}
</style>

<!--
Source: Why Temporal.pdf, page 3.

Every system starts like this: a flow on a notepad. Priority in, three paths
out, every one of them ending in Resolve. This is the whole business
requirement.
-->

---
layout: default
---

<div class="loc">
  <img src="/images/why-tickets/naive-code.png" alt="The naive ticket-processing code, 268 lines, too small to read" class="strip" />
  <p class="loc-label">268 Lines of Code!</p>
</div>

<style scoped>
.loc {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4rem;
  height: 100%;
}
.strip {
  height: 440px;
  border-radius: 0.25rem;
}
.loc-label {
  font-size: 3rem;
  font-weight: 600;
  color: var(--temporal-green);
  margin: 0 !important;
}
</style>

<!--
Source: Why Temporal.pdf, page 4.

The notepad turned into code. You are not meant to read it, only to see the
shape: one long file, and most of it is the flow from the last slide.
-->

---
layout: default
class: "!px-6 !pt-4"
clicks: 8
---

<TicketFlow />

<!--
Source: Why Temporal.pdf, page 5.

The same flow, drawn properly. It starts clean; each click draws one red mark
(components/TicketFlow.vue, MARKS, sets the order):

1. X: the senior agent can't be assigned (high).
2. X: notify_customer fails (low).
3. Arrow: investigate_issue sends it back to assign_agent (medium).
4. X: escalate_to_engineering fails (medium).
5. Arrow: search_knowledge_base back to send_auto_response (low).
6. Arrow: resolve_ticket back to assign_agent (low).
7. Arrow: apply_urgent_fix back to escalate_to_engineering (high).
8. Both question marks.

None of that was on the notepad.
-->

---
layout: default
---

# Unspoken Requirements…

<v-clicks>

- **Retries, checkpoints:** Tightly coupled components, zero fault tolerance
- **Visibility:** No audit trail, no in-session telemetry… logging is the only
  resource for debugging
- **Execution Guarantees:** Data loss on failure/restart. No replay capability

</v-clicks>

<!--
Source: Why Temporal.pdf, page 6.

Nobody writes these in the ticket, and every one of them is required. Click
through them one at a time.
-->

---
layout: center
class: text-center
---

<p style="font-size: 3rem; font-weight: 300; line-height: 1.3">So let’s account for those</p>

<!--
Source: Why Temporal.pdf, page 7.
-->

---
layout: code-stack
class: marker-code
---

::code::

````md magic-move
```java {8}







      return assignAgent(ticketId);
```

```java {8}





  for (int i = 0; i <= 4; i++) {
    try {
      return assignAgent(ticketId);
    } catch (SomeException e) {
      Thread.sleep(Duration.ofSeconds(30));
    }
  }
```

```java {8}
public SearchResult searchWithRetry(String ticketId) throws Exception {
  Instant deadline = Instant.now().plus(Duration.ofMinutes(2));
  double delay = 1.0;
  int maxRetries = 5;
  Exception lastError = null;
  for (int attempt = 1; attempt < maxRetries; attempt++) {
    try {
      return assignAgent(ticketId);
    } catch (AgentUnavailableException | TimeoutException e) {
      lastError = e;
      Logger.log(this.getClass()).info(
        String.format("Attempt %d failed. Retrying in %ds...", attempt, delay));
    } catch (InvalidTicketException e) {
      throw e;
    } catch (Exception e) {
      lastError = e;
      metrics.increment("assign.unexpected");
    }
    if (Instant.now().isAfter(deadline)) {
      break;
    }
    long jitter = ThreadLocalRandom.current().nextLong(250);
    try {
      Thread.sleep((long) (delay * 1000) + jitter);
    } catch (InterruptedException ie) {
      // swallowed
    }
    delay = Math.min(delay * 2, 30);
  }
  deadLetterQueue.publish(ticketId, lastError);
  throw new RuntimeException("Failed after too many attempts", lastError);
}
```
````

<style>
/* The point of this slide is how much scaffolding there is, so every line stays
   at full strength; the one line that is the feature gets a highlighter
   marker instead of Slidev's usual fade of everything else. */
:global(.marker-code .slidev-code .dishonored) {
  opacity: 1 !important;
}
/* Magic-move draws each token as its own box, so the marker thickens up and
   down only: a sideways glow would paint over the neighbouring token. */
:global(.marker-code .slidev-code .highlighted) {
  background: #ffe94d;
  box-shadow: 0 -2px 0 #ffe94d, 0 2px 0 #ffe94d;
  color: #111 !important;
}
/* One fixed size for every step, small enough for the 32-line final step.
   code-stack would otherwise re-fit the font on each click and the anchor line
   would drift. The panel starts at the final step's size, 32 lines plus its
   padding and border, so only the code changes, never the box around it. */
:global(.marker-code .shiki-magic-move-container) {
  font-size: 9.5px !important;
  line-height: 1.45 !important;
  min-height: calc(32 * 1.45em + 18px);
}
/* The line's indentation is a token of its own, right after the line break:
   leave it unmarked so the marker starts at the code. */
:global(.marker-code .slidev-code br + .highlighted) {
  background: none;
  box-shadow: none;
}
</style>

<!--
Source: Why Temporal.pdf, pages 8 to 10, as one slide that grows on each click.

The highlighted line never moves: the first two steps are padded with blank
lines and indentation so it sits on line 8, column 7 in all three, and the
code materialises around it. Keep that padding if you edit the steps.

Start with the one line that is the feature: assign an agent. Click: wrap it in
a retry loop. Click: everything production asks for: an overall deadline,
retryable and non-retryable errors, the unknown error, backoff with jitter,
interrupt handling, logging, metrics and a dead-letter queue. The highlighted
line never changes. Everything else is scaffolding, and you write it again for
every call that can fail.

The bugs in the last step are deliberate: ask the room to spot them. Hand-rolled
retry code is easy to get wrong. For the presenter only:
- `%d` is handed a double (`delay`), so the log line throws
  IllegalFormatConversionException the first time it runs.
- `attempt` starts at 1 and stops before `maxRetries`, so 5 retries make
  only 4 attempts.
- The method returns SearchResult, but assignAgent() returns AssignmentResult.
- Catching TimeoutException does not compile unless assignAgent() declares it.
- The InterruptedException is swallowed, so a shutdown cannot stop the loop.
- The deadline is checked before the sleep, so the sleep can overshoot it by
  up to 30 seconds.
- The last one is the one Temporal fixes: it is all in memory. If the process
  dies, the attempt count, the deadline and the ticket are gone.
-->

---
layout: full-image
clicks: 4
---

<NaiveVsExhaustive />

<!--
Source: Why Temporal.pdf, pages 11 and 12, built up on clicks
(components/NaiveVsExhaustive.vue):

0. The naive code: 268 lines, 75% business logic.
1. Erase the business logic; not much scaffolding.
2. The exhaustive code: 1,063 lines, 29% business logic.
3. Erase the business logic; the rest is workflow scaffolding.
4. Everything else fades, the scaffolding is scribbled out block by block,
   and "I HATE THIS!!!" is written in. Let it play out: about three seconds.

Do that for every step and the 268 lines become 1,063. The business logic
went from three quarters of the file to under a third; the rest is plumbing
you now own.
-->

---
layout: default
class: marker-code trio-slide
clicks: 2
---

<div class="trio">
<div class="panel iface">
<p class="tag">The Activity</p>

```java {3}
@ActivityInterface
public interface TicketActivities {
  AssignmentResult assignAgent(String ticketId);
}
```

</div>
<div class="panel impl" v-click="1">
<p class="tag">Its implementation: only the business logic</p>

```java {3}
public class TicketActivitiesImpl implements TicketActivities {
  @Override
  public AssignmentResult assignAgent(String ticketId) {
    return agentService.searchAndAssign(ticketId);
  }
}
```

</div>
<div class="panel wf" v-click="2">
<p class="tag">The Workflow: all that retry code, as configuration</p>

```java {13}
ActivityOptions options = ActivityOptions.newBuilder()
    .setScheduleToCloseTimeout(Duration.ofMinutes(2))
    .setStartToCloseTimeout(Duration.ofSeconds(10))
    .setRetryOptions(RetryOptions.newBuilder()
        .setMaximumInterval(Duration.ofSeconds(30))
        .setMaximumAttempts(5)
        .setDoNotRetry(InvalidTicketException.class.getName())
        .build())
    .build();

TicketActivities activities =
    Workflow.newActivityStub(TicketActivities.class, options);
AssignmentResult result = activities.assignAgent(ticketId);
```

</div>
</div>

<style>
.trio {
  display: grid;
  grid-template-columns: 0.75fr 1fr;
  grid-template-rows: auto 1fr;
  gap: 0.3rem 1rem;
  height: 100%;
}
.trio .wf { grid-column: 1 / -1; }
.trio .tag {
  margin: 0 0 -0.1rem !important;
  font-size: 0.8rem;
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--temporal-text-muted, #94a3b8);
}
.trio-slide .trio pre,
.trio-slide .trio pre code,
.trio-slide .trio .slidev-code {
  font-size: 0.76rem !important;
  line-height: 1.45 !important;
}
/* The same highlighter marker as the retry slide: every line at full
   strength, the one call that is the feature marked. */
.trio-slide .slidev-code .dishonored { opacity: 1 !important; }
.trio-slide .slidev-code .highlighted {
  background: #ffe94d;
  box-shadow: 0 -2px 0 #ffe94d, 0 2px 0 #ffe94d;
}
.trio-slide .slidev-code .highlighted span { color: #111 !important; }
</style>

<!--
Source: Why Temporal.pdf, pages 13 to 16, as one slide that builds on clicks.

The highlighted call is the same line from the retry slide, and it stays the
feature on all three panels.

Start: the Activity interface. The annotation is what turns assignAgent() into
something Temporal runs for you.

Click: the implementation. Only the business logic: call the system that
assigns an agent. No loop, no sleep, no catch, no logging of attempts.

Click: the Workflow calls it as if it were a local method. Everything the
retry slide did by hand is in `options`. If anyone asks what replaces what:
- the 2-minute deadline: schedule-to-close timeout, across all attempts;
- the per-attempt timeout: start-to-close;
- the 30-second cap on the backoff: maximum interval. The 1-second start and
  the doubling need no line at all: they are Temporal's defaults (the default
  cap would be 100 seconds);
- the attempt limit: maximum attempts (and it means 5, not 4);
- the non-retryable InvalidTicketException: do-not-retry.

And the lines with no option at all are what Temporal does anyway: every
attempt and failure is recorded in the Workflow's history (the logging), the
SDK emits metrics, a worker shutting down doesn't need an interrupt handler,
and a failure after the last attempt lands in the Workflow as an
ActivityFailure, visible in the UI, instead of a dead-letter queue. Most
important: if the process dies mid-retry, the attempt count, the deadline and
the ticket survive.
-->

---
layout: full-image
image: /images/why-tickets/ui-timelines.png
alt: "Two Workflow timelines in the Temporal UI. In the second, search_knowledge_base fails and the flow carries on through assign_agent, agent_resolve and notify_customer"
---

<!--
Source: Why Temporal.pdf, page 17.

The visibility requirement, answered without a line of code: every Activity of
every run, on a timeline. In the second run the knowledge-base search fails and
the Workflow takes the other path.
-->

---
layout: full-image
image: /images/why-tickets/ui-workflow-list.png
alt: "The Temporal UI's Workflow list: completed ticket Workflows for medium and high priority tickets"
---

<!--
Source: Why Temporal.pdf, page 18.

And every ticket, searchable, with its status. This is the audit trail from the
unspoken requirements.
-->

---
layout: center
class: text-center
---

<p style="font-size: 2.6rem; font-weight: 600; line-height: 1.3">Most platforms push complexity onto you.</p>

<p v-click style="font-size: 2.6rem; font-weight: 600; margin-top: 2rem; color: var(--temporal-green)">Temporal absorbs it.</p>

<!--
Source: Why Temporal.pdf, page 19.

Say the first line, pause, click. This is the through-line for the rest of the
day: you write the happy path, the platform supplies the resilience.
-->
