---
layout: default
---

# Solution

<v-clicks>

- Each step is its own **Activity**, paired with a **compensation**: another
  Activity that undoes it.
- If any step fails, you execute compensations **in reverse order** to
  undo the effects of all completed steps.
- You register compensations as each step runs, then automatically trigger them when
  errors occur to ensure cleanup happens reliably.

</v-clicks>

<!--
Source: Temporal docs, Saga pattern page (Solution). The docs call each step a
"local transaction" and each undo a "compensation transaction". Here they are
an Activity and a compensation, so nobody hears "local" and thinks of Local
Activities, which are a different Temporal feature.

One minute. The worked example is an order whose courier fails after the stock is reserved and the card is charged.
-->

---
layout: default
clicks: 1
---

# With compensations

<SagaFlow panes="with" :tour="[9, 0]" />

<!--
Source: public/diagrams/saga-flow.html, the "With compensations" pane.

One click. The same order and the same failing courier as "The Problem".

- **Click 0 - the same ending.** The Workflow ends Failed, the same card that
  "The Problem" ended on. Point at the downstream-systems card: a refund and
  a release sit next to the reserve and the charge, where "The Problem"
  showed them stranded. The Workflow state card shows why: both undos were
  registered before their steps.
- **Click 1 - how it got there.** The whole pane lights up: the courier
  throws, the unwind runs the refund, then the release, then `throw e`.

Do not walk the unwind step by step here. The Java slide coming up does that,
next to the code.
-->
