---
theme: ./theme
title: "Temporal Essentials: Java"
info: |
  ## Temporal Essentials, Java
  The Foundations Deck and the pool of conceptual slides every Java
  DevDays Workshop draws from: the case for Temporal, local development, the
  four entities, design patterns, Workflows, Activities, Workers, Clients,
  Signals, Queries and Updates; then Sagas, Child Workflows, Continue-As-New
  and Heartbeats.

  Pull the segments a Workshop needs with `src:` and leave the rest behind.
author: Nikolay Advolodkin
keywords: temporal,java,workflows,activities,workers,signals,queries,updates,patterns,saga,observability
colorSchema: dark
fonts:
  sans: "Inter"
  mono: "Noto Sans Mono"
  weights: "200,300,400,500,600"
  italic: false
mdc: true
themeConfig:
  footer: "Temporal Essentials | Java"
  toc:
    - id: why
      label: Why Temporal
    - id: local-dev
      label: Local development
    - id: concepts
      label: Temporal concepts
    - id: workflows
      label: Workflows
    - id: activities
      label: Activities
    - id: design
      label: Design patterns
    - id: workers
      label: Workers
    - id: client
      label: Clients
    - id: signals
      label: Signals
    - id: queries
      label: Queries
    - id: updates
      label: Updates
    - id: quiz
      label: Quiz
    - id: saga
      label: "Compensations: the Saga pattern"
    - id: child
      label: Child Workflows
    - id: can
      label: Continue-As-New
    - id: heartbeats
      label: Heartbeats
layout: cover
variant: planet-teal
---

# Temporal Essentials

## Java

<!--
Temporal Essentials, the Foundations Deck for a Java Dev Day. Every snippet
here is idiomatic Java 21 against the Temporal Java SDK 1.40.0, and the code on
each slide is proven by the runnable snippets in `snippets/`.

The opening follows decks/_template: cover, presenter, agenda
(`segments/00-open.md`). Every topic segment after it is self-contained and
starts with its own section divider. To assemble a Workshop, copy the `src:`
lines you want into that Workshop's `slides.md` and drop the rest. This
delivery runs no labs, so it has no lab slides; a delivery that does keeps them
here in `slides.md` rather than in segments, because they belong to a delivery,
not to a topic. Add session breaks if the Dev Day runs over several days.

The through-line, if you do run several segments together: you write the happy
path, and the platform supplies the resilience. Every pattern here is a
consequence of that one trade.
-->

---
src: ./segments/00-open.md
---

---
src: ./segments/01-why-temporal-tickets.md
---

---
src: ./segments/02-local-development.md
---

---
src: ./segments/03-temporal-concepts.md
---

---
src: ./segments/05-workflows.md
---

---
src: ./segments/06-activities.md
---

---
src: ./segments/04-design-patterns.md
---

---
src: ./segments/06b-event-history.md
---

---
src: ./segments/07-workers.md
---

---
src: ./segments/07b-client.md
---

---
src: ./segments/09-signals.md
---

---
src: ./segments/10-queries.md
---

---
src: ./segments/11-updates.md
---

---
src: ./segments/12-quiz.md#1
# Only the "Quiz time!" divider. Drop `#1` to bring back the ten questions.
---

---
layout: section
---

<ZiggyHero scene="magic" src="/images/ziggy-wizard.png">

# Advanced Temporal Topics

Sagas, Child Workflows, Continue‑As‑New and Heartbeats.

</ZiggyHero>

<!--
The turn from the fundamentals to the patterns. Everything after this slide
assumes the room is comfortable with Workflows, Activities, Signals, Queries
and Updates.

The tardigrade is Temporal's mascot, chosen because tardigrades survive almost
anything, which is the Durable Execution pitch in one animal. The wizard hat and
wand were added on top of the official art (from the "Temporal in Space" blog
post); there is no official wizard version, so check
with brand before using it outside a workshop.
-->

---
layout: section
---

<ZiggyHero scene="undo">

# Compensations

The Saga pattern

</ZiggyHero>

<!--
Segments 17-saga-01 to 17-saga-07 follow the Temporal docs' Saga pattern page
section by section. The code matches this repo's
Saga Workshop (workshops/saga-order-fulfillment), so a delivery that runs its
lab uses the names the slides just taught.
-->

---
src: ./segments/17-saga-01-overview.md
---

---
src: ./segments/17-saga-02-solution.md
---

---
src: ./segments/17-saga-03-implementation.md
---

---
src: ./segments/17-saga-04-when-to-register.md
---

---
src: ./segments/17-saga-05-when-to-use.md
---

---
src: ./segments/17-saga-06-practices.md
---

---
src: ./segments/17-saga-07-related.md
---

---
src: ./segments/14-child-workflows.md
---

---
src: ./segments/15-continue-as-new.md
---

---
src: ./segments/16-heartbeating.md
---

---
layout: qa
---

<!--
Source: PPT slide 207.
-->

---
layout: end
---

# Thank you!

<!--
Source: PPT slide 208.
-->
