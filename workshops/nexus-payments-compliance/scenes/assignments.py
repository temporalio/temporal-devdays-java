#!/usr/bin/env python3
# ABOUTME: Writes the Track's assignment.md files from one place, so the frontmatter,
# the tabs, the Predict block and the feedback block stay identical in every
# Challenge. Edit the copy here, then run:
#   python3 scenes/assignments.py && python3 ../../scripts/check-snippets.py . --fix
import json
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "instruqt")
WS = "/root/workshop/nexus-payments-compliance"
PKG = "exercise/src/main/java/io/temporal/devdays/nexus"
SOL = "solution/src/main/java/io/temporal/devdays/nexus"

CODE = '[button label="Code" background="#444CE7"](tab-0)'
LAB = '[button label="Lab" background="#444CE7"](tab-1)'

FEEDBACK = """---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
"""

TABS = f"""tabs:
- title: Code
  type: service
  hostname: workshop
  path: /?folder={WS}
  port: 8080
- title: Lab
  type: service
  hostname: workshop
  path: /
  port: 8090"""


def existing_ids(path):
    """Keep the ids Instruqt wrote on the last push, so a push updates rather than recreates."""
    if not os.path.exists(path):
        return {}
    head = open(path).read().split("\n---\n", 1)[0]
    ids = {}
    m = re.search(r"^id: (\S+)$", head, re.M)
    if m:
        ids["challenge"] = m.group(1)
    ids["tabs"] = re.findall(r"^- id: (\S+)\n  title: (\S+)", head, re.M)
    return ids


def front(slug, n, title, teaser, notes, minutes):
    path = os.path.join(ROOT, slug, "assignment.md")
    ids = existing_ids(path)
    tabs = TABS
    for tid, ttitle in ids.get("tabs", []):
        tabs = tabs.replace(f"- title: {ttitle}\n", f"- id: {tid}\n  title: {ttitle}\n", 1)
    idline = f"id: {ids['challenge']}\n" if ids.get("challenge") else ""
    notes_yaml = "\n".join(
        "- type: text\n  contents: |-\n" + "\n".join(("    " + l) if l else "" for l in note.strip("\n").split("\n"))
        for note in notes)
    return (f"---\nslug: {slug[3:]}\n{idline}type: challenge\ntitle: \"{n}. {title}\"\nteaser: {json.dumps(teaser, ensure_ascii=False)}\n"
            f"notes:\n{notes_yaml}\n{tabs}\ndifficulty: advanced\ntimelimit: {minutes * 60 + 600}\n---\n\n")


def predict(n, question, options, answer, why):
    letters = "ABC"
    opts = "\n".join(f"- **{letters[i]}.** {o}" for i, o in enumerate(options))
    return f"""# Predict

![The scene before you answer](../assets/{n:02d}-predict.svg)

{question}

{opts}

Pick one in your head, then open the answer. It plays out what really happens.

<details>
<summary>Show what happens</summary>

![What really happens](../assets/{n:02d}-reveal.svg)

**{letters[answer]}. {options[answer]}** {why}

</details>

"""


def snippet(path, todo, lead, before=0):
    b = f" before={before}" if before else ""
    return f"""<!-- snippet: {path} {todo}{b} -->
Lines 1-1 {lead}

```java
```
"""


def solution(path, todo, file, before=0):
    b = f" before={before}" if before else ""
    return f"""<details>
<summary>Show solution</summary>

<!-- snippet: {path} {todo}{b} -->
Lines 1-1 of `solution/.../{file}`:

```java
```

</details>
"""


OPEN = ("Open `{f}` in the " + CODE + " tab. Press `Ctrl+P` (`Cmd+P` on a Mac) and type the file name.")


def write(slug, text):
    os.makedirs(os.path.join(ROOT, slug), exist_ok=True)
    with open(os.path.join(ROOT, slug, "assignment.md"), "w") as f:
        f.write(text)


# =========================================================================== 1
INTRO = """
# Their outage is your outage

Payments and Compliance are two teams. Payments moves money; Compliance decides
whether a payment is allowed.

Today one Worker runs both teams' code, in one Namespace. When Compliance breaks,
or the shared Worker goes down, every payment stops, even the ones that never
needed Compliance. Each team ships on the other's schedule.

In this lab you split them with Nexus, one change per Challenge, and then break
Compliance on purpose to watch Payments keep working.

**Author:** [Nikolay Advolodkin](https://www.linkedin.com/in/nikolayadvolodkin/), Staff Developer Advocate
"""
WORDS = """
# One sentence and four words

**Nexus lets your Workflow call another team's Workflow, in another Namespace,
as easily as calling an Activity, and wait for it durably.**

**Service.** The menu: a Java interface listing what Compliance offers.

**Operation.** One item on the menu: `checkCompliance`.

**Endpoint.** The front desk: a name, not an address, that routes calls to
Compliance's Namespace and Task Queue.

**Handler.** The kitchen: Compliance's code that serves each call, here by
starting a Workflow Compliance already owns.
"""

write("01-run-the-monolith", front("01-run-the-monolith", 1, "Run the Monolith, Then Break It",
    "One Worker runs both teams' code. Send payments, stop that Worker, and watch everything stop.",
    [INTRO, WORDS], 6)
+ predict(1, "You stop the one Worker, then send three payments. TXN-D fails validation, so it never "
          "needs Compliance. What happens to TXN-D?",
          ["It completes: it never touches Compliance.", "It waits with the others.", "It fails."], 1,
          "One Worker runs every step for both teams. When it stops, everything stops, even work that "
          "has nothing to do with Compliance. That is the blast radius you remove in this lab.")
+ f"""# Your tabs

- {CODE} VS Code in the browser, open on this Workshop. You edit the code under
  `exercise/`. It saves as you type, and the running Workers restart on every
  save. Its terminal (`Ctrl+` backtick) is where you run one `temporal` command
  in Challenge 5.
- {LAB} the Temporal UI, with the **Control Panel** docked along the bottom. The
  dock has **Send payments** (starts TXN-A, TXN-C and TXN-D), one chip per
  Worker (green is running: click it to stop it; red is stopped: click it to
  start it), and **Worker logs**. You never need a terminal to run a Worker.

# Step 1 of 2: See the coupling (read the code)

**Observe.** {OPEN.format(f="PaymentsWorkerApp.java")}

{snippet(PKG + "/payments/PaymentsWorkerApp.java", "TODO 6", "register everything the Payments Worker runs:", before=4)}
Then open `PaymentProcessingWorkflowImpl.java`:

{snippet(PKG + "/payments/PaymentProcessingWorkflowImpl.java", "TODO 5", "are how Payments calls Compliance:")}
**Learn.** Payments calls Compliance as a local Activity, so Compliance's code
ships inside the Payments Worker, and both run in `payments-namespace`. The
Worker on the dock is labelled **Monolith** for that reason. Nothing to change
here yet: Challenges 6 and 7 change these exact lines.

# Step 2 of 2: Run it, then break it

**Do.**

- [ ] In the {LAB} tab, click the red **Monolith** chip to start the Worker.
  It compiles first: wait until the chip turns green.
- [ ] Click **Send payments**. Three runs appear in the Temporal UI and complete
  within a few seconds. Click the refresh button if the list does not update.
- [ ] Click the green **Monolith** chip to stop the Worker. It is killed, as a
  crash would kill it.
- [ ] Click **Send payments** again. The three new runs stay **Running**.
- [ ] Click the red **Monolith** chip to start it again, and watch them finish.

# Checkpoint

Before you restart the Worker, open one of the runs that waited, TXN-D's if you
like. Its Event History stops at `WorkflowTaskScheduled`. Nothing ran, not even
validation: no Worker was there to run it.

Click **Check**. It passes once payments stalled while the Monolith was down and
every payment finished after it came back.

{FEEDBACK}""")

# =========================================================================== 2
write("02-write-the-contract", front("02-write-the-contract", 2, "Write the Contract",
    "Turn ComplianceNexusService into a Nexus Service: the menu Compliance offers.",
    ["""
# What should Payments depend on?

Today Payments imports Compliance's classes. Any change Compliance makes can
break Payments' build.

With Nexus, the two teams share only a contract: the names of the calls and
their input and result types. Compliance's code stays Compliance's.
"""], 5)
+ predict(2, "Payments needs Compliance's answer. What goes in the contract the two teams share?",
          ["The risk rules.", "The call: its name, its input type and its result type.",
           "The ComplianceWorkflow class."], 1,
          "A Nexus Service is the menu, not the kitchen. It names the Operations and their types, and "
          "nothing else, so Compliance can change how it decides without touching Payments.")
+ f"""# Make the interface a Nexus Service (TODO 1)

**Observe.** {OPEN.format(f="ComplianceNexusService.java")} It is in the
`shared` package: the only code both teams compile against.

{snippet(PKG + "/shared/ComplianceNexusService.java", "TODO 1", "are a plain Java interface with one method:")}
**Learn.** Two annotations from `io.nexusrpc` turn it into a contract. `@Service`
marks the interface as a Nexus Service, named `ComplianceNexusService`.
`@Operation` marks each method another team may call. The records it uses,
`ComplianceRequest` and `ComplianceResult`, sit beside it in `shared`.

**Do.**

- [ ] Between the TODO 1 markers, put `@Service` on the interface and
  `@Operation` on `checkCompliance`. The imports are already there.

<details>
<summary>Hint</summary>

Annotations go on the line above what they mark:

```java
@SomeAnnotation
public interface Menu {{
    @OtherAnnotation
    Dish order(Request request);
}}
```

</details>

{solution(SOL + "/shared/ComplianceNexusService.java", "TODO 1", "ComplianceNexusService.java")}
# Checkpoint

Nothing runs differently yet: the Monolith still checks compliance as an
Activity. Send payments in the {LAB} tab if you like; they still complete.

Click **Check**. It reads the annotations and names the one that is missing.

{FEEDBACK}""")

# =========================================================================== 3
write("03-write-the-handler", front("03-write-the-handler", 3, "Write the Handler",
    "Serve checkCompliance by starting the ComplianceWorkflow that Compliance already owns.",
    ["""
# Who does the work when a call arrives?

The contract says what Compliance offers. The handler is how Compliance serves
it: the kitchen behind the menu.

Compliance already has a durable `ComplianceWorkflow` that runs the check and
retries it when it fails. The handler's only job is to start it.
"""], 7)
+ predict(3, "A Nexus call reaches Compliance's handler. Who does the compliance check?",
          ["The handler itself, inline.", "ComplianceWorkflow, started by the handler.",
           "A new Activity in Payments."], 1,
          "The handler is the front door. It starts ComplianceWorkflow in Compliance's Namespace, and "
          "Temporal makes that run durable. Its result goes back to the caller.")
+ f"""# Start ComplianceWorkflow from the handler (TODO 2)

**Observe.** {OPEN.format(f="ComplianceNexusServiceImpl.java")}

{snippet(PKG + "/compliance/ComplianceNexusServiceImpl.java", "TODO 2", "are the handler for the `checkCompliance` Operation:", before=2)}
**Learn.** `@ServiceImpl` ties this class to the contract, and `@OperationImpl`
ties `checkCompliance()` to the Operation. The method returns an
`OperationHandler`: what to do with each call. Today it throws.

`WorkflowRunOperation.fromWorkflowMethod` builds a handler that starts a
Workflow and hands its result back to the caller. You give it a lambda that,
for each call, returns the Workflow method to run. Inside a handler,
`Nexus.getOperationContext().getWorkflowClient()` is a client for Compliance's
own Namespace.

**Do.**

- [ ] Between the TODO 2 markers, return
  `WorkflowRunOperation.fromWorkflowMethod((context, details, input) -> ...)`.
  The lambda builds a `ComplianceWorkflow` stub with a Workflow Id that starts
  with `compliance-` and returns its `run` method (`stub::run`).

<details>
<summary>Hint</summary>

The shape, for a different Workflow:

```java
return WorkflowRunOperation.fromWorkflowMethod((context, details, input) ->
        Nexus.getOperationContext().getWorkflowClient().newWorkflowStub(
                SomeWorkflow.class,
                WorkflowOptions.newBuilder()
                        .setWorkflowId("some-" + details.getRequestId())
                        .build())
                ::someMethod);
```

`details.getRequestId()` is unique per call, so two calls never collide.

</details>

{solution(SOL + "/compliance/ComplianceNexusServiceImpl.java", "TODO 2", "ComplianceNexusServiceImpl.java")}
# Checkpoint

Click **Check**. Its test calls the handler through a real Nexus Endpoint and
expects TXN-A approved and TXN-C declined, which only a started
`ComplianceWorkflow` can produce.

{FEEDBACK}""")

# =========================================================================== 4
write("04-register-the-handler", front("04-register-the-handler", 4, "Register the Handler",
    "Give Compliance its own Worker, in its own Namespace, and make it answer Nexus calls.",
    ["""
# Compliance gets its own Worker

From this Challenge on the dock shows two Workers. **Payments** is the same
process the Monolith chip ran. **Compliance** is new: its own Worker, polling
the `compliance-risk` Task Queue in `compliance-namespace`.

A Worker only answers for what is registered on it. Compliance's Worker runs
`ComplianceWorkflow` and its Activity, but nothing tells it to answer Nexus
calls yet.
"""], 5)
+ predict(4, "The Compliance Worker has no Nexus handler registered. A Nexus call arrives on "
          "compliance-risk. Who answers it?",
          ["The Worker answers anyway.", "Nobody: the call waits.", "The Payments Worker."], 1,
          "A Worker polls for Nexus tasks only once a Nexus Service is registered on it. Register the "
          "handler and the Worker starts taking them.")
+ f"""# Register the handler on the Compliance Worker (TODO 3)

**Observe.** {OPEN.format(f="ComplianceWorkerApp.java")}

{snippet(PKG + "/compliance/ComplianceWorkerApp.java", "TODO 3", "are everything the Compliance Worker runs:", before=4)}
**Learn.** Registering a Nexus handler is one line, like registering Activities:
`worker.registerNexusServiceImplementation(...)` with an instance of the class
you wrote in Challenge 3.

**Do.**

- [ ] Between the TODO 3 markers, register a new `ComplianceNexusServiceImpl`
  on `worker`.
- [ ] In the {LAB} tab, click the red **Compliance** chip to start the
  Compliance Worker, and wait for it to turn green.

<details>
<summary>Hint</summary>

```java
worker.registerActivitiesImplementations(new SomeActivitiesImpl());
// a Nexus handler is registered the same way, with its own method
```

</details>

{solution(SOL + "/compliance/ComplianceWorkerApp.java", "TODO 3", "ComplianceWorkerApp.java")}
# Checkpoint

Click **Worker logs** on the dock and pick **Compliance**. The last line says
`Compliance Worker polling compliance-risk in compliance-namespace`. Trust that
line over the Temporal UI's Workers page: the page is built from heartbeats and
can show a Worker that has already stopped.

Payments still calls Compliance as a local Activity, so payments still complete
on the Payments Worker alone.

Click **Check**. It passes when your handler answers a Nexus call and the
Compliance Worker is running.

{FEEDBACK}""")

# =========================================================================== 5
write("05-point-payments-at-the-endpoint", front("05-point-payments-at-the-endpoint", 5,
    "Point Payments at the Endpoint",
    "Create compliance-endpoint, then tell Payments that it serves ComplianceNexusService.",
    ["""
# A name, not an address

Payments must not hard-code where Compliance runs. A Nexus Endpoint is a name in
the cluster, `compliance-endpoint`, that routes calls to Compliance's Namespace
and Task Queue. If Compliance moves, only the Endpoint changes.

You create the Endpoint once, then map the Service to it on the Payments side.
Nothing calls it yet, so payments keep completing between the two steps.
"""], 6)
+ predict(5, "Payments calls compliance-endpoint. What does Payments need to know about Compliance's "
          "Namespace and Task Queue?",
          ["Both.", "Only the Namespace.", "Nothing: the Endpoint routes the call."], 2,
          "An Endpoint is a name, not an address. Compliance can move to another Namespace and Payments "
          "never changes a line.")
+ f"""# Step 1 of 2: Create the Endpoint

**Observe.** In the {CODE} tab, open a terminal: **Terminal > New Terminal**, or
`Ctrl+` backtick.

**Learn.** The Endpoint belongs to the cluster, not to either team's code. Its
target is Compliance's Namespace and the Task Queue its Worker polls.

**Do.**

- [ ] Run:

```bash
temporal operator nexus endpoint create \\
  --name compliance-endpoint \\
  --target-namespace compliance-namespace \\
  --target-task-queue compliance-risk
```

You should see `Endpoint compliance-endpoint successfully created.`

# Step 2 of 2: Map the Service to the Endpoint (TODO 4)

**Observe.** {OPEN.format(f="PaymentsWorkerApp.java")}

{snippet(PKG + "/payments/PaymentsWorkerApp.java", "TODO 4", "build the options the Payments Workflow is registered with:", before=2)}
**Learn.** `setNexusServiceOptions` takes a map from a Service name to its
options. The Service name is the interface's name, `ComplianceNexusService`; the
option that matters is the Endpoint. `Shared.COMPLIANCE_SERVICE` and
`Shared.COMPLIANCE_ENDPOINT` hold both names.

**Do.**

- [ ] Between the TODO 4 markers, return options that map
  `Shared.COMPLIANCE_SERVICE` to `NexusServiceOptions` with the Endpoint
  `Shared.COMPLIANCE_ENDPOINT`.

<details>
<summary>Hint</summary>

```java
return WorkflowImplementationOptions.newBuilder()
        .setNexusServiceOptions(Map.of(
                "SomeService",
                NexusServiceOptions.newBuilder().setEndpoint("some-endpoint").build()))
        .build();
```

</details>

{solution(SOL + "/payments/PaymentsWorkerApp.java", "TODO 4", "PaymentsWorkerApp.java")}
# Checkpoint

The Payments Worker restarts when you save. Send payments in the {LAB} tab: they
still complete, through the old Activity. Nothing is broken between steps.

Click **Check**. It passes when `compliance-endpoint` routes to Compliance and
Payments maps the Service to it.

{FEEDBACK}""")

# =========================================================================== 6
write("06-call-through-nexus", front("06-call-through-nexus", 6, "Call Compliance Through Nexus",
    "Make the compliance field a Nexus stub. The line that calls it does not change.",
    ["""
# The same call, across the boundary

Everything is in place: the contract, the handler, the Worker that serves it,
the Endpoint and the mapping. One field remains. Today `compliance` is an
Activity stub, so the check runs in the Payments Worker.

Build it as a Nexus stub instead, and the same call goes to Compliance's
Namespace, durably.
"""], 6)
+ predict(6, "You swap the Activity stub for a Nexus stub. How many lines of the call itself change?",
          ["None.", "About five.", "The whole method."], 0,
          "`compliance.checkCompliance(request)` reads the same. A Nexus stub has the contract's type, so "
          "only how the field is built changes. The call now goes through the Endpoint to "
          "ComplianceWorkflow, and the Event History shows it as a Nexus Operation.")
+ f"""# Build the field as a Nexus stub (TODO 5)

**Observe.** {OPEN.format(f="PaymentProcessingWorkflowImpl.java")}

{snippet(PKG + "/payments/PaymentProcessingWorkflowImpl.java", "TODO 5", "build the `compliance` field:")}
A few lines below, `processPayment` calls `compliance.checkCompliance(...)`.
Leave that line alone.

**Learn.** `Workflow.newNexusServiceStub(ComplianceNexusService.class)` returns
an object of the contract's type. Calling a method on it schedules a Nexus
Operation. It finds its Endpoint through the mapping you added in Challenge 5,
so it needs no other options here.

**Do.**

- [ ] Between the TODO 5 markers, declare `compliance` as a
  `ComplianceNexusService` built with `Workflow.newNexusServiceStub`.

<details>
<summary>Hint</summary>

```java
private final SomeService some = Workflow.newNexusServiceStub(SomeService.class);
```

</details>

{solution(SOL + "/payments/PaymentProcessingWorkflowImpl.java", "TODO 5", "PaymentProcessingWorkflowImpl.java")}
# See it run

- [ ] The Payments Worker restarts when you save. In the {LAB} tab, wait for
  the **Payments** chip to turn green, then click **Send payments**.
- [ ] Open the newest TXN-A run. In its Event History, `NexusOperationScheduled`,
  `NexusOperationStarted` and `NexusOperationCompleted` replace the Compliance
  Activity.
- [ ] Switch the UI's Namespace to `compliance-namespace` (top left). A
  `compliance-TXN-A-...` Workflow ran there, on Compliance's Worker.

# Checkpoint

Click **Check**. It passes when your code calls Compliance through Nexus and a
payment in the dev server completed through a Nexus Operation.

{FEEDBACK}""")

# =========================================================================== 7
write("07-cut-the-cord", front("07-cut-the-cord", 7, "Cut the Cord, Then Break It Again",
    "Delete the last coupling, then take Compliance down and make it fail. Payments keeps going.",
    ["""
# Break it again

Payments no longer calls Compliance's Activity, but the Payments Worker still
registers it, so Compliance's code still ships in Payments. Delete that line
and the teams share nothing but the contract.

Then repeat Challenge 1's outage, this time on Compliance alone, and make
Compliance fail on demand with the dock's **Compliance failure rate**.
"""], 9)
+ predict(7, "Compliance is down and you send three payments. What happens to TXN-D now?",
          ["It completes.", "It waits with the others.", "It fails."], 0,
          "TXN-D fails validation and never reaches Compliance, and the Payments Worker is up. TXN-A and "
          "TXN-C wait at the boundary as pending Nexus Operations, and finish when Compliance returns.")
+ f"""# Step 1 of 3: Cut the cord (TODO 6)

**Observe.** {OPEN.format(f="PaymentsWorkerApp.java")}

{snippet(PKG + "/payments/PaymentsWorkerApp.java", "TODO 6", "register Compliance's Activity on the Payments Worker:", before=3)}
**Learn.** Nothing in Payments calls that Activity any more. While it stays
registered, every Compliance release still means a Payments release.

**Do.**

- [ ] Between the TODO 6 markers, delete the line that registers
  `ComplianceActivitiesImpl`.

{solution(SOL + "/payments/PaymentsWorkerApp.java", "TODO 6", "PaymentsWorkerApp.java", before=3)}
# Step 2 of 3: Compliance is down

**Observe.** The dock in the {LAB} tab: two Worker chips, **Payments** and
**Compliance**.

**Learn.** A Nexus Operation waits durably. Payments has no retry code and no
timeout handling for this: Temporal holds the call.

**Do.**

- [ ] Click the green **Compliance** chip to stop it.
- [ ] Click **Send payments**. TXN-D completes; TXN-A and TXN-C stay **Running**.
- [ ] Open TXN-A and click the `checkCompliance` bar in the Timeline. The
  **Pending Nexus Operation** panel tells the story:

| Field | What it tells you |
|---|---|
| Endpoint, Service, Operation | routing resolved: your mapping is right |
| Attempt | climbing: Temporal retries the call for you |
| Last Failure | the call routed, but no Worker was there to take it |

- [ ] Click the red **Compliance** chip to start it. TXN-A and TXN-C finish.

# Step 3 of 3: Compliance is failing

**Observe.** The dock's **Compliance failure rate** button.

**Learn.** A failing check retries inside Compliance's own Namespace, on
`ComplianceWorkflow`'s Activity. Payments sees one Nexus Operation that is still
running, nothing more.

**Do.**

- [ ] Click **Compliance failure rate** and set it to **100%**.
- [ ] Click **Send payments**. TXN-D completes; TXN-A and TXN-C wait.
- [ ] Switch the UI's Namespace to `compliance-namespace` and open the newest
  `compliance-TXN-A-...` run: its Activity's attempt count climbs.
- [ ] Set the failure rate to **80%**, then **0%**, and watch every payment
  finish.

# Checkpoint

Every payment ends **Completed**. None was lost while Compliance was down or
failing, and Payments kept taking new work the whole time.

Click **Check**. It passes when the Payments Worker no longer runs Compliance's
code, you stopped Compliance in this Challenge, and every payment finished.

{FEEDBACK}""")
print("wrote 7 assignments")
