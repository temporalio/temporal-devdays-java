---
layout: eyebrow-hero
eyebrow: OVERVIEW
---

# The Saga pattern

Split a change across services into steps, and give every step an **undo**. If a
later step fails, run the undos for the steps that already happened, in reverse.

<!--
Source: Temporal docs, Saga pattern page (Overview).

Thirty seconds. Every slide from here to the pitfalls follows the Saga pattern page in
the Temporal docs, in its order and almost all of its words ("local
transaction" is reworded, to keep it apart from Local Activities). Only the code is different: it is
an order fulfillment Workflow that reserves stock, charges the card and
dispatches a courier.
-->

---
layout: default
---

# Problem

- In distributed systems, you need to maintain data consistency across multiple
  services or databases **without traditional ACID transactions**.
- When a multi-step business process fails partway through, you must **undo the
  effects of completed steps** to maintain system consistency.
- Traditional **two-phase commit does not scale** well and creates tight coupling
  between services.

<!--
Source: Temporal docs, Saga pattern page (Problem).

One minute. Make it concrete with the order: the stock is reserved, the
card is charged, and the courier says there is nobody to pick it up. Two effects
landed in systems the Workflow does not own, and nothing takes them back on its
own. Ask the room what their system does next. The honest answer in most shops
is "a ticket."

Durable execution guarantees the orchestration survives. It does not, and
cannot, un-charge a card. The undo is business logic somebody has to write.
-->

---
layout: default
clicks: 5
---

# The Problem

<SagaFlow panes="without" />

<!--
Source: public/diagrams/saga-flow.html, the "Without compensations" pane.

Two minutes, five clicks: one order whose courier fails, with no
compensations.

Stop on the last step and read the ledger card out loud. `reserve` and
`charge` are marked stranded. The Workflow failed correctly, and two other
systems are still wrong: the stock is held and the card is charged, for a
parcel that will never move. Ask the room what would undo them. A retry will
not: the courier error is non-retryable, and retrying `chargePayment` would
charge the card twice.

The node names and files are real; the order id is an example. The full page,
with the "With compensations" half as well, is public/diagrams/saga-flow.html:
open /diagrams/saga-flow.html in the dev server.
-->
