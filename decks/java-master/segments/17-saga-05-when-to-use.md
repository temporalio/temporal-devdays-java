---
layout: comparison
leftEyebrow: WHEN TO USE
leftTitle: A good fit when
leftFeatures:
  - "You need consistency across multiple services or databases"
  - "Two-phase commit is too slow or unavailable"
  - "You can define compensating actions for each step"
  - "Eventual consistency is acceptable"
  - "Transactions may span hours or days"
rightEyebrow: WHEN TO USE
rightTitle: Not a good fit for
rightFeatures:
  - "Operations that require strong ACID consistency"
  - "Single-service transactions that can use a local database transaction"
  - "Processes where compensations cannot be defined"
  - "Operations that must appear atomic to external observers"
---

<!--
Source: Temporal docs, Saga pattern page (When to use).

One minute. "When to use" from the docs page. Read the right-hand column more
slowly than the left: it is the one people skip.
-->

---
layout: comparison
leftEyebrow: BENEFITS AND TRADE-OFFS
leftTitle: Benefits
leftFeatures:
  - "Eventual consistency without distributed locks"
  - "Each service can use its own database and transaction model"
  - "Durable execution guarantees compensations run even after Worker failures"
  - "Scales better than two-phase commit"
rightEyebrow: BENEFITS AND TRADE-OFFS
rightTitle: Trade-offs
rightFeatures:
  - "Only eventual consistency: intermediate states are visible to other processes"
  - "Compensation Activities must be idempotent"
  - "Compensation logic must be maintained alongside forward logic"
  - "Some operations may not have meaningful compensations"
---

<!--
Source: Temporal docs, Saga pattern page (Benefits and trade-offs).

One minute. "Benefits and trade-offs" from the docs page.

The benefit to land is the third: the `Saga` object lives in Workflow state,
so it survives a Worker dying mid-unwind. The trade-off to land is the first: the
order was reserved and charged for a few hundred milliseconds and the world saw
it. A Saga promises it does not stay that way.
-->

---
layout: default
---

# Comparison with alternatives

<div class="compare-table">

| Approach                    | Consistency   | Rollback mechanism         | Coupling   | Scalability    |
| :-------------------------- | :------------ | :------------------------- | :--------- | :------------- |
| Saga (orchestration)        | Eventual      | Compensating transactions  | Loose      | High           |
| Two-phase commit            | Strong (ACID) | Distributed lock/rollback  | Tight      | Low            |
| Saga (choreography)         | Eventual      | Event-driven compensations | Very loose | High           |
| Single database transaction | Strong (ACID) | Database rollback          | None       | Single service |

</div>

<style>
.compare-table { font-size: 0.8em; }
.compare-table td, .compare-table th { padding-top: 0.35em; padding-bottom: 0.35em; }
</style>

<!--
Source: Temporal docs, Saga pattern page (Comparison with alternatives).

One minute. The table from the docs page, with one row renamed: the docs call
the last row "Local transaction", renamed here so nobody confuses it with
Local Activities. Our order Workflow is the
first row: one Workflow orchestrates every step and every compensation. The
rest of these notes are background, so you can answer questions about any row.

What each row means, using the order from the earlier slides (reserve the
stock, charge the card, dispatch a courier):

- **Single database transaction.** Everything lives in one database. You open a
  transaction, make several writes, and commit. If anything fails before the
  commit, the database throws all of it away, so other readers never see half
  an order. That is "Strong (ACID)". It only works while every write goes to
  the same database, hence "Single service". Our order touches an inventory
  service, a payment gateway and a courier, so it cannot be one of these.

- **Two-phase commit (2PC).** An attempt to stretch that one transaction across
  several databases. A coordinator runs it in two rounds. Phase 1, prepare: it
  asks every participant "can you commit?", and each one does the work, locks
  what it touched and votes yes or no. Phase 2, commit: if every vote was yes,
  the coordinator tells them all to commit; if any said no, they all roll back.
  You get the same all-or-nothing result as a single database transaction. The costs:
  every participant holds its locks until the slowest one answers; if the
  coordinator dies between the rounds, participants sit locked and waiting;
  and every participant has to speak the protocol (in Java, XA). A payment
  gateway's REST API or a courier company's API does not, which is why 2PC is
  rare between services and almost never works across companies. Hence
  "Tight" coupling and "Low" scalability.

- **Saga.** Give up on all-or-nothing in one moment. Each step commits on its
  own, straight away. If a later step fails, you run a compensating action for
  each step that already happened. For a while the system is visibly in
  between: the card is charged and nothing has shipped. Once the compensations
  run, it is consistent again. That is "Eventual" consistency. A Saga comes in
  two styles, the other two rows.

Orchestration and choreography are two ways to run the same Saga:

- **Orchestration** (our Workflow). One coordinator owns the whole flow. It
  calls inventory, then payments, then the courier, and when the courier
  fails, it calls the refund and the release itself. The services do not know
  about each other; they only answer the coordinator. The order of steps, and
  the list of what to undo, live in one place: here, the Workflow code. Where
  an order stands is one place too: the Workflow's Event History.

- **Choreography.** No coordinator. Each service listens for events and reacts
  to them. Inventory reserves the stock and publishes `InventoryReserved`.
  Payments hears that, charges the card and publishes `PaymentCharged`. The
  courier service hears that, finds no courier and publishes
  `CourierUnavailable`. Payments hears that and refunds; inventory hears it
  and releases. No service calls another, which is the "Very loose" coupling.
  The cost: the flow is not written down anywhere. It exists only as the sum of
  what each service subscribes to. "Which compensations have run for this
  order?" means searching several services' logs, and adding a step means
  changing several services and hoping no event gets lost or arrives twice.

If someone asks why Temporal picks orchestration: the hard parts of
choreography are the things a Workflow gives you for free. The flow is in one
file, its state survives crashes, and its History answers "where is this
order?".
-->
