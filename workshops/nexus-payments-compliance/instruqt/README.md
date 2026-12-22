# Track: Nexus, calling another team's Workflow

Slug `nexus-java`, Level Advanced, 45 minutes, 10 Challenges (plus a stretch 11) with one Task and
at most one file each. Payments and Compliance start as one monolith Worker; by
the end, Payments calls Compliance's Workflow in another Namespace through a
Nexus Endpoint, and keeps taking payments while Compliance is down or failing.

| # | Challenge | Task | File | Min |
|---|---|---|---|--:|
| 01 | Break the Monolith | stop the one Worker, watch every payment stall | none | 5 |
| 02 | Write the Contract | TODO 1 | `ComplianceNexusService.java` | 4 |
| 03 | Write the Handler | TODO 2 | `ComplianceNexusServiceImpl.java` | 6 |
| 04 | Register the Handler | TODO 3, start the Compliance Worker | `ComplianceWorkerApp.java` | 4 |
| 05 | Create the Endpoint | `temporal operator nexus endpoint create` | none | 3 |
| 06 | Point Payments at the Endpoint | TODO 4 | `PaymentsWorkerApp.java` | 4 |
| 07 | Call Compliance Through Nexus | TODO 5 | `PaymentProcessingWorkflowImpl.java` | 5 |
| 08 | Cut the Cord | TODO 6 | `PaymentsWorkerApp.java` | 4 |
| 09 | Compliance Goes Down | stop Compliance, TXN-D still completes | none | 4 |
| 10 | Compliance Is Failing | 80% failure rate, retries stay in Compliance | none | 4 |
| 11 | Stretch: Compliance Moves to Python | Swap in the prebuilt Python Compliance Worker; Payments changes nothing (ADR 0007) | none | 3 |

## Tabs

- **Code:** code-server on 8080, opened on the Workshop folder.
- **Lab:** the Control Panel on 8090 ([`sandbox-base/panel/`](../../../sandbox-base/panel/)):
  the Temporal UI with a dock to Start and Stop Workers, read their logs, send
  payments and set Compliance's failure rate. Each Challenge's
  `setup-workshop` stages the panel config from
  [`sandbox/panel/`](../sandbox/panel/): one Monolith Worker in 01–03, Payments
  and Compliance from 04, the failure slider in 10, and Compliance · Python in 11.
- **Terminal** (Challenge 5 only): Instruqt's own terminal, so the Endpoint
  command is a `bash,run` block the learner clicks. Pasting into code-server's
  terminal fails inside Instruqt's frame.

## Generated content

Nothing in the assignments is written by hand:

- `scenes/assignments.py` writes every `assignment.md`.
- `scenes/generate.py` writes the Predict scenes (`assets/NN-predict.svg`,
  `NN-reveal.svg`) and Challenge 1's intro frames.
- `scenes/screenshots.mjs` boots the Sandbox Image, drives the Lab to each
  state and writes the annotated screenshots in `assets/shots/`. Re-run it when
  the panel, the Temporal UI or the code it shows changes.

After editing, from the repo root:

```sh
python3 workshops/nexus-payments-compliance/scenes/generate.py
node workshops/nexus-payments-compliance/scenes/screenshots.mjs
python3 workshops/nexus-payments-compliance/scenes/assignments.py
python3 scripts/check-snippets.py workshops/nexus-payments-compliance --fix
```

## Testing it

- `bash scripts/test-checks.sh workshops/nexus-payments-compliance`
- `bash scripts/test-track-local.sh workshops/nexus-payments-compliance nexus-java-sandbox:local`
- The Deck's live demo runs the same image: `sandbox/demo.sh monolith|split`.

## Challenges are small

One concept, one change, one file, five minutes at most. A Challenge that asks
for two unrelated changes is two Challenges. Paired edits that are the same move
made twice (TODO 2a and 2b) stay together.

## Checks gate progress

Every Check fails until its Challenge is done, and says what is missing and
where ([ADR 0002](../../../docs/adr/0002-checks-gate-progress.md)).

- **Coding Challenge:** `check-workshop` is one line,
  `exec workshop-check /root/workshop/<slug>/exercise <N>`. The helper is baked
  into the base image ([`sandbox-base/bin/`](../../../sandbox-base/bin/)). It
  compiles the Exercise, then runs the tests tagged `challenge1`..`challengeN`
  and shows the first failing assertion message.
- **Observe-only Challenge:** check the outcome with `temporal workflow count`,
  e.g. a Failed Workflow of the expected type exists.
- **Skip** must leave the next Challenge runnable: `solve-workshop` splices the
  TODO in from the Solution with `workshop-solve`, keeping the learner's file
  as `<File>.java.bak`.

## Every assignment has the same shape

Assignments follow the template's assignment skeleton. Each shows the learner
the exact code to change, with its line range, so they never scroll a file to
find a TODO. Mark each snippet with `<!-- snippet: exercise/<path> TODO N -->`
and run `python3 scripts/check-snippets.py workshops/<slug>` from the repo root;
it fails when a snippet or line range no longer matches the code.

Every command a learner might run goes in its own `bash,run` block, even a
"restart it if it stopped" aside. An inline `` `command` `` in prose cannot be
clicked, and gets retyped by hand.

## Running code in the lab

Workers run from the Lab tab's dock, under `run-worker` with the execution id
from `pom.xml` (`payments-worker`, `compliance-worker`), so saving a file
restarts them. **Send payments** replaces the starter.

## Editor

code-server on port 8080, one instance rooted at the Workshop folder, as a
`type: service` tab, with Red Hat's Java extension. Port 8080 must be listed
under `ports:` in `config.yml`, and this Track's container has `memory: 8192` (two Workers).
