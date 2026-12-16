---
slug: run-the-monolith
id: iyjiobx8idqf
type: challenge
title: 1. Break the Monolith
teaser: One Worker runs both teams' code. Stop it, and every payment stops.
notes:
- type: text
  contents: |-
    # Their outage is your outage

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
- type: text
  contents: |-
    # One sentence and four words

    **Nexus lets your Workflow call another team's Workflow, in another Namespace,
    as easily as calling an Activity, and wait for it durably.**

    **Service.** The menu: a Java interface listing what Compliance offers.

    **Operation.** One item on the menu: `checkCompliance`.

    **Endpoint.** The front desk: a name, not an address, that routes calls to
    Compliance's Namespace and Task Queue.

    **Handler.** The kitchen: Compliance's code that serves each call, here by
    starting a Workflow Compliance already owns.
tabs:
- id: adzrjbbfgvz4
  title: Code
  type: service
  hostname: workshop
  path: /?folder=/root/workshop/nexus-payments-compliance
  port: 8080
- id: lmv0g4rxajc4
  title: Lab
  type: service
  hostname: workshop
  path: /
  port: 8090
difficulty: advanced
timelimit: 900
enhanced_loading: null
---

# Predict

![The scene before you answer](../assets/01-predict.svg)

**The one Worker stops, and you send three payments. TXN-D fails validation and never needs Compliance. What happens to TXN-D?** Click the answer you expect.

<details>
<summary><b>A.</b> It completes: it never touches Compliance.</summary>

&#10060; **Not quite.** Validation is a step of the same Workflow, and only the stopped Worker can run it.

![What really happens](../assets/01-reveal.svg)

</details>

<details>
<summary><b>B.</b> It waits with the others.</summary>

&#9989; **Correct.** One Worker runs every step for both teams. When it stops, all work stops, even work that never needs Compliance.

![What really happens](../assets/01-reveal.svg)

</details>

<details>
<summary><b>C.</b> It fails.</summary>

&#10060; **Not quite.** Nothing fails: Temporal keeps every payment safe until a Worker comes back. They just cannot move.

![What really happens](../assets/01-reveal.svg)

</details>

# Your tabs

[button label="Lab" background="#444CE7"](tab-1) the Temporal UI, with the Control Panel docked along the bottom:

![The Lab tab: the Temporal UI with the Control Panel dock](../assets/shots/lab-tour.png)

1. **Send payments** starts TXN-A, TXN-C and TXN-D.
2. One chip per Worker: green is running, red is stopped. Click it to stop or start it.
3. **Worker logs** shows what each Worker printed.

[button label="Code" background="#444CE7"](tab-0) VS Code, open on this Workshop. You edit `exercise/`; `solution/` is there to compare:

![The Code tab: VS Code with exercise and solution folders](../assets/shots/code-tour.png)

# Break the monolith

**Learn.** Payments calls Compliance as a local Activity, so one **Monolith**
Worker runs both teams' code.

**Do.**

![The dock: the Monolith chip is stopped](../assets/shots/monolith-start.png)

- [ ] **1** Click **Monolith** to start it. It compiles first: wait until it turns green.
- [ ] **2** Click **Send payments**. All three complete:

![Three payments Completed](../assets/shots/payments-completed.png)

![The dock: the Monolith chip is running](../assets/shots/monolith-stop.png)

- [ ] **1** Click **Monolith** to stop it, as a crash would.
- [ ] **2** Click **Send payments** again. All three stay **Running**:

![Three new payments Running](../assets/shots/payments-running.png)

# Checkpoint

Open the newest **payment-TXN-D**. Its history stops here: no Worker was there to run anything, not even validation.

![TXN-D's Event History stops at Workflow Task Scheduled](../assets/shots/txn-d-waiting.png)

- [ ] Click **Monolith** to start it again, and watch all three finish.

Click **Check**.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
