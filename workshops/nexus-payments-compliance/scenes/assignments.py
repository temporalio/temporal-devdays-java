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
TERMINAL = '[button label="Terminal" background="#444CE7"](tab-2)'


def icon(name, label):
    """A Temporal UI sidebar icon, inline before its name, so the learner links the word to the symbol.
    The drawings are the Temporal UI's own (TemporalIcon.vue), white on the button blue."""
    return (f'<img src="../assets/icons/{name}.svg" alt="" width="20" height="20" '
            f'style="display:inline;vertical-align:-4px;margin:0 2px"> **{label}**')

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

# Challenge 5 only: Instruqt's own terminal, where a bash,run block runs on click
# (pasting into the editor's terminal is blocked inside Instruqt's frame).
TERMINAL_TAB = """
- title: Terminal
  type: terminal
  hostname: workshop"""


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


def front(slug, n, title, teaser, notes, minutes, extra_tabs=""):
    path = os.path.join(ROOT, slug, "assignment.md")
    ids = existing_ids(path)
    tabs = TABS + extra_tabs
    for tid, ttitle in ids.get("tabs", []):
        tabs = tabs.replace(f"- title: {ttitle}\n", f"- id: {tid}\n  title: {ttitle}\n", 1)
    idline = f"id: {ids['challenge']}\n" if ids.get("challenge") else ""
    notes_yaml = "\n".join(
        "- type: text\n  contents: |-\n" + "\n".join(("    " + l) if l else "" for l in note.strip("\n").split("\n"))
        for note in notes)
    return (f"---\nslug: {slug[3:]}\n{idline}type: challenge\ntitle: \"{n}. {title}\"\nteaser: {json.dumps(teaser, ensure_ascii=False)}\n"
            f"notes:\n{notes_yaml}\n{tabs}\ndifficulty: advanced\ntimelimit: {minutes * 60 + 600}\n---\n\n")


def predict(n, question, options, answer):
    """A Predict: one clickable answer per option. Each says whether it was right,
    why, and plays the scene of what really happens."""
    letters = "ABC"
    out = [f"""# Predict

![The scene before you answer](../assets/{n:02d}-predict.svg)

**{question}** Click the answer you expect.
"""]
    for i, (text, reason) in enumerate(options):
        verdict = "&#9989; **Correct.**" if i == answer else "&#10060; **Not quite.**"
        out.append(f"""<details>
<summary><b>{letters[i]}.</b> {text}</summary>

{verdict} {reason}

![What really happens](../assets/{n:02d}-reveal.svg)

</details>
""")
    return "\n".join(out) + "\n"


def shot(name, alt):
    return f"![{alt}](../assets/shots/{name}.png)"


def snippet(path, todo, lead, before=0):
    b = (f" before={before}" if before else "") + " dedent=1"
    return f"""<!-- snippet: {path} {todo}{b} -->
Lines 1-1 {lead}

```java
```
"""


def solution(path, todo, file, before=0):
    b = (f" before={before}" if before else "") + " dedent=1"
    return f"""<details>
<summary>Show solution</summary>

<!-- snippet: {path} {todo}{b} -->
Lines 1-1 of `solution/.../{file}`:

```java
```

</details>
"""


def observe_file(f):
    name = f.replace(".java", "")
    return (f"**Observe.** In the {CODE} tab, press `Ctrl+P` (`Cmd+P` on a Mac) and type `{name}`:\n\n"
            + shot(f"open-{name}", f"Quick Open with {f} picked") + "\n")


def write(slug, text):
    os.makedirs(os.path.join(ROOT, slug), exist_ok=True)
    with open(os.path.join(ROOT, slug, "assignment.md"), "w") as f:
        f.write(text)


INTRO = """
# When Compliance fails, Payments stops

![Payments and Compliance code run in one Monolith Worker in one Namespace](../assets/00-intro-1.svg)

<details>
<summary><b>Next step &#9656;</b></summary>

![A bug in Compliance takes the shared Worker down and every payment stops](../assets/00-intro-2.svg)

<details>
<summary><b>Next step &#9656;</b></summary>

![Split with Nexus: Compliance is down, TXN-D still finishes, TXN-A and TXN-C wait](../assets/00-intro-3.svg)

</details>
</details>

**Author:** [Nikolay Advolodkin](https://www.linkedin.com/in/nikolayadvolodkin/), Staff Developer Advocate
"""
WORDS = """
# Four Nexus terms

**Nexus lets your Workflow call another team's Workflow, in another Namespace,
as easily as calling an Activity, and wait for it durably.**

**Service.** A Java interface that lists the calls Compliance offers.

**Operation.** One call in the Service. Here it is `checkCompliance`.

**Endpoint.** A name registered in the cluster. It routes calls to
Compliance's Namespace and Task Queue.

**Handler.** Compliance's code that answers each call. Here it starts a
Workflow Compliance already owns.
"""


# =========================================================================== 1
write("01-run-the-monolith", front("01-run-the-monolith", 1, "Break the Monolith",
    "One Worker runs both teams' code. Stop it, and every payment stops.",
    [INTRO, WORDS], 5)
+ predict(1, "The one Worker stops, and you send three payments. TXN-D fails validation and never needs Compliance. What happens to TXN-D?",
          [("It completes, because it never touches Compliance.",
            "Validation is a step of the same Workflow, and only the stopped Worker can run it."),
           ("It waits with the others.",
            "One Worker runs every step for both teams. When it stops, all work stops, even work that never needs Compliance."),
           ("It fails.",
            "Nothing fails. Temporal keeps every payment until a Worker comes back, and until then none of them moves.")], 1)
+ f"""# Your tabs

{LAB} the Temporal UI, with the Control Panel docked along the bottom:

{shot("lab-tour", "The Lab tab: the Temporal UI with the Control Panel dock")}

1. **Send payments** starts TXN-A, TXN-C and TXN-D.
2. **Worker logs** shows what each Worker printed.

{CODE} VS Code, open on this Workshop. You edit files in `exercise/`. The finished code is in `solution/`, for comparing:

{shot("code-tour", "The Code tab: VS Code with exercise and solution folders")}

# Break the monolith

**Learn.** Payments calls Compliance as a local Activity, so one **Monolith**
Worker runs both teams' code.

**Do.**

{shot("monolith-start", "The dock: the Monolith chip is stopped")}

1. Click **Monolith** to start it. It compiles first, so wait until it turns green.
2. Click **Send payments**. All three complete:

{shot("payments-completed", "Three payments Completed")}

{shot("monolith-stop", "The dock: the Monolith chip is running")}

1. Click **Monolith** to stop it, as a crash would.
2. Click **Send payments** again. All three stay **Running**:

{shot("payments-running", "Three new payments Running")}

# Checkpoint

Open the newest **payment-TXN-D**. Its history stops at Workflow Task Scheduled, because no Worker was running to pick up any step, not even validation.

{shot("txn-d-waiting", "TXN-D's Event History stops at Workflow Task Scheduled")}

Click **Monolith** to start it again, and watch all three finish.

Click **Check**.

{FEEDBACK}""")

# =========================================================================== 2
write("02-write-the-contract", front("02-write-the-contract", 2, "Write the Contract",
    "Turn ComplianceNexusService into a Nexus Service: the menu Compliance offers.",
    ["""
# What should Payments depend on?

With Nexus the two teams share only a contract: the calls, and their input and
result types. The code that implements them stays in Compliance's project.
"""], 4)
+ predict(2, "Payments needs Compliance's answer. What goes in the contract the two teams share?",
          [("The risk rules.", "The rules are Compliance's own code. Compliance changes them without asking Payments."),
           ("The call: its name, its input type and its result type.",
            "A Nexus Service lists the calls and their types. Compliance can change how it decides without touching Payments."),
           ("The ComplianceWorkflow class.", "That is Compliance's implementation. Sharing it would couple the teams again.")], 1)
+ f"""# Make the interface a Nexus Service (TODO 1)

{observe_file("ComplianceNexusService.java")}
{snippet(PKG + "/shared/ComplianceNexusService.java", "TODO 1", "are a plain Java interface in `shared`:")}
**Learn.** `@Service` makes the interface a Nexus Service, and `@Operation`
marks each method another team may call.

**Do.**

Put `@Service` on the interface and `@Operation` on `checkCompliance`.
The imports are already there.

<details>
<summary>Hint</summary>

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

Nothing changes in the Temporal UI yet, because nothing runs this contract.
The first visible result comes in Challenge 4, when the Compliance Worker
appears on the Workers page.

Click **Check**. It names any annotation that is missing.

{FEEDBACK}""")

# =========================================================================== 3
write("03-write-the-handler", front("03-write-the-handler", 3, "Write the Handler",
    "Serve checkCompliance by starting the ComplianceWorkflow Compliance already owns.",
    ["""
# Who does the work when a call arrives?

The handler is the code that answers each call. Compliance already has a
durable `ComplianceWorkflow`, so the handler only starts it.
"""], 6)
+ predict(3, "A Nexus call reaches Compliance's handler. Who does the compliance check?",
          [("The handler itself, inline.", "A handler should return fast. The durable work belongs in a Workflow."),
           ("ComplianceWorkflow, started by the handler.",
            "The handler starts ComplianceWorkflow in Compliance's Namespace, and its result goes back to the caller."),
           ("A new Activity in Payments.", "That would put Compliance's code back inside Payments.")], 1)
+ f"""# Start ComplianceWorkflow from the handler (TODO 2)

{observe_file("ComplianceNexusServiceImpl.java")}
{snippet(PKG + "/compliance/ComplianceNexusServiceImpl.java", "TODO 2", "are the handler for `checkCompliance`:", before=3)}
**Learn.** `WorkflowRunOperation.fromWorkflowMethod` starts a Workflow for each
call and returns its result. `newWorkflow(details, input)`, at the bottom of
the file, builds the `ComplianceWorkflow` stub in Compliance's Namespace.

**Do.**

Replace the `throw` with a `fromWorkflowMethod` whose lambda returns
`newWorkflow(details, input)::run`.

<details>
<summary>Hint</summary>

```java
return WorkflowRunOperation.fromWorkflowMethod(
        (context, details, input) ->
                someStub(details, input)::someMethod);
```

</details>

{solution(SOL + "/compliance/ComplianceNexusServiceImpl.java", "TODO 2", "ComplianceNexusServiceImpl.java", before=3)}
# Checkpoint

Nothing changes in the Temporal UI yet, because no Worker runs this handler.
In Challenge 4 you register it, and the Compliance Worker appears on the
Workers page.

Click **Check**. Its test calls your handler through a real Nexus Endpoint, and
expects TXN-A approved and TXN-C declined.

{FEEDBACK}""")

# =========================================================================== 4
write("04-register-the-handler", front("04-register-the-handler", 4, "Register the Handler",
    "Give Compliance its own Worker, in its own Namespace, answering Nexus calls.",
    ["""
# Compliance gets its own Worker

From now on the dock shows two Workers: **Payments** and **Compliance**, which
polls `compliance-risk` in `compliance-namespace`.
"""], 4)
+ predict(4, "The Compliance Worker has no Nexus handler registered. A Nexus call arrives on compliance-risk. Who answers it?",
          [("The Worker answers anyway.", "A Worker only polls for Nexus tasks once a Nexus Service is registered on it."),
           ("Nobody. The call waits.", "The call waits until a Worker with the handler polls the queue."),
           ("The Payments Worker.", "Payments polls its own Task Queue in its own Namespace. It never sees the call.")], 1)
+ f"""# Register the handler on the Compliance Worker (TODO 3)

{observe_file("ComplianceWorkerApp.java")}
{snippet(PKG + "/compliance/ComplianceWorkerApp.java", "TODO 3", "are everything the Compliance Worker runs:", before=6)}
**Learn.** A Nexus handler is registered like Activities, with its own method:
`registerNexusServiceImplementation`.

**Do.**

Register a new `ComplianceNexusServiceImpl` on `worker`.

<details>
<summary>Hint</summary>

```java
worker.registerNexusServiceImplementation(
        new SomeServiceImpl());
```

</details>

{solution(SOL + "/compliance/ComplianceWorkerApp.java", "TODO 3", "ComplianceWorkerApp.java", before=6)}
{shot("compliance-start", "The dock: the Compliance chip is stopped")}

In the {LAB} tab, click **Compliance** to start it, and wait until it turns green.

# Checkpoint

This is the first change you can see in the Temporal UI. In the {LAB} tab,
switch the Namespace at the top left to `compliance-namespace`, and **1** click
the {icon('worker', 'Workers')} icon in the left sidebar. **2** The Compliance Worker is
RUNNING on `compliance-risk`, and its Worker SDK is Java:

{shot("compliance-workers", "Workers page in compliance-namespace: one Java Worker RUNNING on compliance-risk")}

Click **Check**.

{FEEDBACK}""")

# =========================================================================== 5
write("05-create-the-endpoint", front("05-create-the-endpoint", 5, "Create the Endpoint",
    "Create compliance-endpoint: a name that routes calls to Compliance.",
    ["""
# The Endpoint routes by name

A Nexus Endpoint is a name registered in the cluster. It routes calls to
Compliance's Namespace and Task Queue. If Compliance moves, only the Endpoint
changes.
"""], 3, TERMINAL_TAB)
+ predict(5, "Payments calls compliance-endpoint. What does Payments need to know about Compliance's Namespace and Task Queue?",
          [("Both.", "The Endpoint stores both, so Payments does not need either."),
           ("Only the Namespace.", "The Endpoint holds the Namespace too."),
           ("Nothing. The Endpoint routes the call.",
            "The Endpoint stores the Namespace and Task Queue. Compliance can move, and Payments changes no code.")], 2)
+ f"""# Your new tab

{TERMINAL} a shell in the lab machine, with the `temporal` CLI. A developer
creates an Endpoint from a terminal like this one, not from Java code.

# Create the Endpoint

**Observe.** Open the {TERMINAL} tab.

**Learn.** You create the Endpoint in the cluster with the CLI. Neither
team's code defines it. Its target is Compliance's Namespace and the Task Queue
its Worker polls.

**Do.** Click the command to run it in the {TERMINAL} tab:

```bash,run
temporal operator nexus endpoint create \\
  --name compliance-endpoint \\
  --target-namespace compliance-namespace \\
  --target-task-queue compliance-risk
```

# Checkpoint

The terminal prints `Endpoint compliance-endpoint successfully created.`

The Temporal UI lists it too. In the {LAB} tab, **1** click the {icon('nexus', 'Nexus')} icon near the bottom of the
left sidebar, and **2** `compliance-endpoint` is there:

{shot("endpoint-ui", "Nexus Endpoints page listing compliance-endpoint")}

Click **Check**.

{FEEDBACK}""")

# =========================================================================== 6
write("06-point-payments-at-the-endpoint", front("06-point-payments-at-the-endpoint", 6,
    "Point Payments at the Endpoint",
    "Tell Payments that compliance-endpoint serves ComplianceNexusService.",
    ["""
# One mapping on the Payments side

Payments names the Service it calls and the Endpoint that serves it. Nothing
calls it yet, so payments keep completing.
"""], 4)
+ predict(6, "Payments now maps ComplianceNexusService to compliance-endpoint, but the Workflow still calls the Activity. You send three payments. What happens?",
          [("They complete, through the local Activity.",
            "A mapping only says where calls would go. Nothing calls through Nexus until the next Challenge."),
           ("They wait for the Endpoint.", "Nothing calls the Endpoint yet, so there is nothing to wait for."),
           ("They fail, because the code is half done.", "Every step of this lab leaves payments working.")], 0)
+ f"""# Map the Service to the Endpoint (TODO 4)

{observe_file("PaymentsWorkerApp.java")}
{snippet(PKG + "/payments/PaymentsWorkerApp.java", "TODO 4", "build the Payments Workflow's options:", before=3)}
**Learn.** `setNexusServiceOptions` maps a Service name to its options, here the
Endpoint. `Shared.COMPLIANCE_SERVICE` and `Shared.COMPLIANCE_ENDPOINT` hold both names.

**Do.**

Return options that map `Shared.COMPLIANCE_SERVICE` to
`NexusServiceOptions` with the Endpoint `Shared.COMPLIANCE_ENDPOINT`.

<details>
<summary>Hint</summary>

```java
NexusServiceOptions endpoint = NexusServiceOptions
        .newBuilder()
        .setEndpoint("some-endpoint")
        .build();
return WorkflowImplementationOptions.newBuilder()
        .setNexusServiceOptions(Map.of(
                "SomeService", endpoint))
        .build();
```

</details>

{solution(SOL + "/payments/PaymentsWorkerApp.java", "TODO 4", "PaymentsWorkerApp.java", before=3)}
# Checkpoint

Nothing changes in the Temporal UI yet. The mapping says where Nexus calls
would go, but the Workflow still calls the Activity. In Challenge 7, Nexus
Operation events replace the Compliance Activity in each payment's history.

The Payments Worker restarts when you save. To confirm nothing broke, click
**Send payments** in the {LAB} tab. All three still complete.

{shot("payments-completed", "Three payments Completed")}

Click **Check**.

{FEEDBACK}""")

# =========================================================================== 7
write("07-call-through-nexus", front("07-call-through-nexus", 7, "Call Compliance Through Nexus",
    "Make the compliance field a Nexus stub. The line that calls it does not change.",
    ["""
# The same call, across the boundary

The Service, handler, Endpoint and mapping are ready. One field is left.
Build it as a Nexus stub, and the same call goes to Compliance's Namespace as a
durable Nexus Operation.
"""], 5)
+ predict(7, "You swap the Activity stub for a Nexus stub. How many lines of the call itself change?",
          [("None.", "The call reads the same. Only how the field is built changes, and the call now goes through the Endpoint."),
           ("About five.", "The stub has the contract's type, so the call line stays exactly as it is."),
           ("The whole method.", "Only the field changes. processPayment does not.")], 0)
+ f"""# Build the field as a Nexus stub (TODO 5)

{observe_file("PaymentProcessingWorkflowImpl.java")}
{snippet(PKG + "/payments/PaymentProcessingWorkflowImpl.java", "TODO 5", "build the `compliance` field:")}
**Learn.** `Workflow.newNexusServiceStub` returns an object of the contract's
type. It finds its Endpoint through the mapping from Challenge 6.

**Do.**

Declare `compliance` as a `ComplianceNexusService` built with
`Workflow.newNexusServiceStub`. Leave the call further down alone.

<details>
<summary>Hint</summary>

```java
private final SomeService some =
        Workflow.newNexusServiceStub(SomeService.class);
```

</details>

{solution(SOL + "/payments/PaymentProcessingWorkflowImpl.java", "TODO 5", "PaymentProcessingWorkflowImpl.java")}
# Checkpoint

When **Payments** is green again, click **Send payments**. Open the newest
**payment-TXN-A**. Its history has Nexus Operation events where the Compliance
Activity used to be.

{shot("txn-a-nexus", "TXN-A's history with Nexus Operation Scheduled and Completed")}

Click **Check**.

{FEEDBACK}""")

# =========================================================================== 8
write("08-cut-the-cord", front("08-cut-the-cord", 8, "Cut the Cord",
    "Delete the last coupling: Compliance's Activity on the Payments Worker.",
    ["""
# The last coupling

Payments no longer calls Compliance's Activity, but its Worker still registers
it. Delete the registration, and the teams share only the contract.
"""], 4)
+ predict(8, "You delete Compliance's Activity from the Payments Worker and send three payments. Do they still complete?",
          [("Yes, through Nexus.", "Payments already calls Compliance through the Endpoint, and nothing used the registration."),
           ("No, because Compliance's code is gone.", "Compliance's code runs on Compliance's Worker, in its own Namespace."),
           ("Only TXN-D.", "TXN-D never needs Compliance, but A and C get their answer through Nexus too.")], 0)
+ f"""# Delete the registration (TODO 6)

{observe_file("PaymentsWorkerApp.java")}
{snippet(PKG + "/payments/PaymentsWorkerApp.java", "TODO 6", "are everything the Payments Worker runs:", before=7)}
**Learn.** Nothing calls that Activity any more. While Payments registers it,
Compliance cannot ship a change to it without a Payments release.

**Do.**

Delete the `registerActivitiesImplementations` call between the TODO 6 markers.

{solution(SOL + "/payments/PaymentsWorkerApp.java", "TODO 6", "PaymentsWorkerApp.java", before=7)}
# Checkpoint

Nothing new appears in the Temporal UI. Payments has called Compliance through
Nexus since Challenge 7, so deleting the unused registration changes no
history. What changes is who ships what: Compliance can now release its code
without a Payments release. You'll see the split in Challenge 9, when Compliance
goes down and TXN-D still completes.

When **Payments** is green again, click **Send payments**. All three still complete:

{shot("payments-completed", "Three payments Completed")}

Click **Check**.

{FEEDBACK}""")

# =========================================================================== 9
write("09-compliance-goes-down", front("09-compliance-goes-down", 9, "Compliance Goes Down",
    "Stop Compliance and watch Payments keep going.",
    ["""
# Challenge 1's outage, on Compliance alone

You repeat the outage from Challenge 1, but this time only Compliance stops.
"""], 4)
+ predict(9, "Compliance is down and you send three payments. What happens to TXN-D now?",
          [("It completes.", "TXN-D never reaches Compliance, and the Payments Worker is up. A and C wait at the boundary."),
           ("It waits with the others.", "That was the monolith. Payments now runs on its own Worker."),
           ("It fails.", "Nothing fails. TXN-D completes, and A and C wait durably for Compliance.")], 0)
+ f"""# Take Compliance down

**Learn.** A Nexus Operation waits durably. Payments has no retry or timeout
code for this. Temporal keeps the call open until Compliance answers.

**Do.**

{shot("compliance-stop", "The dock: Compliance is running")}

1. Click **Compliance** to stop it.
2. Click **Send payments**.

# Checkpoint

TXN-D completes, and TXN-A and TXN-C wait for Compliance:

{shot("compliance-down", "Payments list: TXN-A and TXN-C Running, TXN-D Completed")}

Click **Compliance** to start it again, and watch A and C finish.

Click **Check**.

{FEEDBACK}""")

# =========================================================================== 10
write("10-compliance-is-failing", front("10-compliance-is-failing", 10, "Compliance Is Failing",
    "Make Compliance fail on demand, and see where the retries happen.",
    ["""
# Compliance runs, but its check fails

The Compliance Worker is running, but its check fails. The dock now has a
**Compliance failure rate** control.
"""], 4)
+ predict(10, "Compliance's check fails 80% of the time. Where do the retries happen?",
          [("In the Payments Workflow.", "Payments sees one Nexus Operation, still running. It retries nothing itself."),
           ("Inside Compliance's Namespace. Payments just waits.",
            "The check is Compliance's Activity, retried on Compliance's side. Payments sees one result."),
           ("Nowhere. The payment fails.", "Temporal retries the Activity until it succeeds.")], 1)
+ f"""# Make Compliance fail

**Learn.** A failing check is retried on Compliance's own Activity. Payments
sees one Nexus Operation that is still running.

**Do.**

{shot("failure-rate", "The dock: Compliance failure rate, the 80% preset, Send payments")}

1. Click **Compliance failure rate**.
2. Pick **80%**.
3. Click **Send payments**.

Then switch the Namespace at the top left to `compliance-namespace`, open the
newest **compliance-TXN-A**, and open **Pending Activities**.

# Checkpoint

**1** The attempt count climbs. **2** Each failure is a simulated outage:

{shot("compliance-retries", "Pending Activity CheckCompliance: Attempt 5, Simulated outage")}

Set the failure rate back to **0%**, and watch every payment finish.

Click **Check**.

{FEEDBACK}""")

# =========================================================================== 11
write("11-compliance-moves-to-python", front("11-compliance-moves-to-python", 11, "Stretch: Compliance Moves to Python",
    "Swap Compliance's Java Worker for a Python one. Payments changes nothing.",
    ["""
# Stretch: another SDK

This Challenge is optional, for when you finish early. The Compliance team
rewrote its Worker in Python. Payments stays on Java.
"""], 5)
+ predict(11, "Compliance's Worker is now Python. What must the Java Payments team change?",
          [("Its Nexus stub, to call Python.",
            "The stub names a Service and an Operation, not a language."),
           ("Nothing.",
            "Payments calls the Endpoint by name. The Python Worker serves the same Service and Operation, and the payloads are JSON."),
           ("The Endpoint's target.",
            "The Python Worker polls the same Task Queue in the same Namespace, so the Endpoint already reaches it.")], 1)
+ f"""# Swap in the Python Worker

**Observe.** In the {CODE} tab, press `Ctrl+P` (`Cmd+P` on a Mac) and type
`compliance_worker`. You only read this file:

{shot("open-compliance_worker", "compliance_worker.py: the same Service and Operation names as the Java contract")}

**Learn.** The Python Worker has the Java Worker's Service name, Operation
name and Task Queue, so Payments can't tell which language answers.

**Do.** In the {LAB} tab:

{shot("python-swap", "The dock: Compliance, Compliance · Python and Send payments")}

1. Click **Compliance** to stop the Java Worker.
2. Click **Compliance · Python** to start it. Wait for green.
3. Click **Send payments**.

# Checkpoint

In the {LAB} tab, switch the Namespace at the top left to `compliance-namespace`,
and click the {icon('worker', 'Workers')} icon in the left sidebar. A Worker with the Worker SDK
Python is RUNNING on `compliance-risk`:

{shot("python-workers", "Workers page: the Python Compliance Worker RUNNING on compliance-risk")}

Java Compliance Workers you stopped still show RUNNING for about 6 minutes
after each stop. The dock stops a Worker without telling the server, so the
server waits for its heartbeats to run out before it drops the row.

Click **Worker logs**, then **Compliance · Python**. The Python Worker checked
TXN-A and TXN-C, and all three payments completed. No Java file changed:

{shot("python-log", "Worker logs: the Python Compliance Worker checked TXN-A and TXN-C")}

# Make the Python check fail, then recover

**Learn.** The failure-rate control works on the Python Worker too. Its check
now fails with a Python error, and Temporal retries it inside Compliance's
Namespace, as it did for the Java Worker in Challenge 10. The Java Payments
Workflow still sees one running Nexus Operation.

**Do.** In the {LAB} tab:

1. Click **Compliance failure rate** and pick **100%**.
2. Click **Send payments**.
3. Switch the Namespace at the top left to `compliance-namespace`, open the
   newest **compliance-TXN-A**, and open **Pending Activities**.

Every attempt fails, and Temporal keeps retrying:

{shot("python-retries", "Pending Activity CheckCompliance: attempts climbing, a Python RuntimeError")}

The payment doesn't fail. It waits, because the Retry Policy sets no maximum
attempts.

Set **Compliance failure rate** back to **0%**. Switch the Namespace to
`payments-namespace`. The newest TXN-A, TXN-C and TXN-D are Completed, with
no change to any Java file:

{shot("python-recovered", "payments-namespace: the newest three payments Completed")}

Click **Check**.

{FEEDBACK}""")
print("wrote 11 assignments")
