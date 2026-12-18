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
```java {6}





      return assignAgent(ticketId);
```

```java {6}



  for (int i = 0; i <= 4; i++) {
    try {
      return assignAgent(ticketId);
    } catch (SomeException e) {
      Thread.sleep(Duration.ofSeconds(30));
    }
  }
```

```java {6}
public SearchResult searchWithRetry(String ticketId) throws Exception {
  double delay = 1.0;
  int maxRetries = 3;
  for (int attempt = 1; attempt < maxRetries; attempt++) {
    try {
      return assignAgent(ticketId);
    } catch (SomeException e) {
      if (attempt < maxRetries - 1) {
        Logger.log(this.getClass()).info(
          String.format("Attempt %d failed. Retrying in %ds...", attempt, delay)
        );
      }
      Thread.sleep(Duration.ofSeconds((long) delay));
      delay = Math.min(delay * 2, 30);
    }
  }
  throw new RuntimeException("Failed after too many attempts");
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
  box-shadow: 0 -3px 0 #ffe94d, 0 3px 0 #ffe94d;
  color: #111 !important;
}
/* The panel starts at the final step's size, 18 lines (1.5em each) plus its
   padding and border, so only the code changes, never the box around it. */
:global(.marker-code .shiki-magic-move-container) {
  min-height: calc(18 * 1.5em + 18px);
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
lines and indentation so it sits on line 6, column 7 in all three, and the
code materialises around it. Keep that padding if you edit the steps.

Start with the one line that is the feature: assign an agent. Click: wrap it in
a retry loop. Click: add backoff, a cap, logging and a give-up. The highlighted
line never changes. Everything else is scaffolding, and you write it again for
every call that can fail.

The bugs in the last step are deliberate: ask the room to spot them. Hand-rolled
retry code is easy to get wrong. For the presenter only:
- `%d` is handed a double (`delay`), so the log line throws
  IllegalFormatConversionException the first time it runs.
- `attempt` starts at 1 and stops before `maxRetries`, so "3 retries" makes
  only 2 attempts.
- The method returns SearchResult, but assignAgent() returns AssignmentResult.
- The log is skipped on the last failure, so the give-up is never logged.
-->

---
layout: full-image
image: /images/why-tickets/naive-vs-exhaustive.jpg
alt: "Naive: 268 lines, 75% business logic, not much scaffolding. Exhaustive: 1,063 lines, 29% business logic, the rest workflow scaffolding"
---

<!--
Source: Why Temporal.pdf, page 11.

Do that for every step and the 268 lines become 1,063. The business logic
went from three quarters of the file to under a third; the rest is plumbing
you now own.
-->

---
layout: full-image
image: /images/why-tickets/scaffolding.jpg
alt: "The exhaustive version, with every block of scaffolding scribbled out: I HATE THIS!!!"
---

<!--
Source: Why Temporal.pdf, page 12.
-->

---
layout: code-stack
---

::code::

````md magic-move
```java {1}
AssignmentResult assignAgent(String ticketId);
```

```java {4}
//Interface
@ActivityInterface
public interface TicketActivities {
  AssignmentResult assignAgent(String ticketId);
}
```
````

<!--
Source: Why Temporal.pdf, pages 13 and 14, as one slide with a click.

Now the Temporal version. Same line, the one that is the feature. Click: put it
on an interface and mark it an Activity. That annotation is where the retries,
timeouts and recording come from.
-->

---
layout: code-stack
---

::code::

```java {3}
public class TicketActivitiesImpl implements TicketActivities {
  @Override
  public AssignmentResult assignAgent(String ticketId) {
    // actual logic here — call external system,
    // query database, invoke API, etc.
    return agentService.searchAndAssign(ticketId);
  }
}
```

<!--
Source: Why Temporal.pdf, page 15.

The implementation is only the business logic: call the system that assigns an
agent. No loop, no sleep, no logging of attempts.
-->

---
layout: code-stack
---

::code::

```java {3}
TicketActivities activities =
    Workflow.newActivityStub(TicketActivities.class, options);
AssignmentResult result = activities.assignAgent(ticketId);
```

<!--
Source: Why Temporal.pdf, page 16.

And the Workflow calls it as if it were a local method. The retry policy lives
in `options`, as configuration. The call that was buried in scaffolding is one
line again.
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
