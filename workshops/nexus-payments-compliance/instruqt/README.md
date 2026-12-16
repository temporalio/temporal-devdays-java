# Track: Nexus, calling another team's Workflow

Slug `nexus-java`, Level Advanced, 45 minutes, 7 Challenges with one TODO
each. Payments and Compliance start as one monolith Worker; by the end,
Payments calls Compliance's Workflow in another Namespace through a Nexus
Endpoint, and keeps taking payments while Compliance is down or failing.

| # | Challenge | Change |
|---|---|---|
| 01 | Run the monolith, then break it | none: Stop the Monolith Worker and watch every payment stall |
| 02 | Write the contract | TODO 1, `ComplianceNexusService.java` |
| 03 | Write the handler | TODO 2, `ComplianceNexusServiceImpl.java` |
| 04 | Register the handler | TODO 3, `ComplianceWorkerApp.java` |
| 05 | Point Payments at the Endpoint | `temporal operator nexus endpoint create` + TODO 4, `PaymentsWorkerApp.java` |
| 06 | Call Compliance through Nexus | TODO 5, `PaymentProcessingWorkflowImpl.java` |
| 07 | Cut the cord, then break it again | TODO 6, `PaymentsWorkerApp.java` |

## Two tabs

- **Code:** code-server on 8080, opened on the Workshop folder. Its terminal is
  used once, to create the Endpoint.
- **Lab:** the Control Panel on 8090 ([`sandbox-base/panel/`](../../../sandbox-base/panel/)):
  the Temporal UI with a dock to Start and Stop Workers, read their logs, send
  payments and set Compliance's failure rate. Each Challenge's
  `setup-workshop` stages the panel config from
  [`sandbox/panel/`](../sandbox/panel/): one Monolith Worker in 01–03, Payments
  and Compliance from 04, the failure slider from 06.

## Generated content

The assignments and the Predict scenes in `assets/` are generated. Edit
[`scenes/assignments.py`](../scenes/assignments.py) or
[`scenes/generate.py`](../scenes/generate.py), run them, then
`python3 scripts/check-snippets.py workshops/nexus-payments-compliance --fix`
from the repo root.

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
