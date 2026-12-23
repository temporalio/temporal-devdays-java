---
slug: compliance-moves-to-python
id: gqlxc03awoky
type: challenge
title: '11. Stretch: Compliance Moves to Python'
teaser: Swap Compliance's Java Worker for a Python one. Payments changes nothing.
notes:
- type: text
  contents: |-
    # Stretch: another SDK

    This Challenge is optional, for when you finish early. The Compliance team
    rewrote its Worker in Python. Payments stays on Java.
tabs:
- id: drj0wthpxety
  title: Code
  type: service
  hostname: workshop
  path: /?folder=/root/workshop/nexus-payments-compliance
  port: 8080
- id: oc7upcye88cf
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

![The scene before you answer](../assets/11-predict.svg)

**Compliance's Worker is now Python. What must the Java Payments team change?** Click the answer you expect.

<details>
<summary><b>A.</b> Its Nexus stub, to call Python.</summary>

&#10060; **Not quite.** The stub names a Service and an Operation, not a language.

![What really happens](../assets/11-reveal.svg)

</details>

<details>
<summary><b>B.</b> Nothing.</summary>

&#9989; **Correct.** Payments calls the Endpoint by name. The Python Worker serves the same Service and Operation, and the payloads are JSON.

![What really happens](../assets/11-reveal.svg)

</details>

<details>
<summary><b>C.</b> The Endpoint's target.</summary>

&#10060; **Not quite.** The Python Worker polls the same Task Queue in the same Namespace, so the Endpoint already reaches it.

![What really happens](../assets/11-reveal.svg)

</details>

# Swap in the Python Worker

**Observe.** In the [button label="Code" background="#444CE7"](tab-0) tab, press `Ctrl+P` (`Cmd+P` on a Mac) and type
`compliance_worker`. You only read this file:

![compliance_worker.py: the same Service and Operation names as the Java contract](../assets/shots/open-compliance_worker.png)

**Learn.** The Python Worker has the Java Worker's Service name, Operation
name and Task Queue, so Payments can't tell which language answers.

**Do.** In the [button label="Lab" background="#444CE7"](tab-1) tab:

![The dock: Compliance, Compliance · Python and Send payments](../assets/shots/python-swap.png)

1. Click **Compliance** to stop the Java Worker.
2. Click **Compliance · Python** to start it. Wait for green.
3. Click **Send payments**.

# Checkpoint

In the [button label="Lab" background="#444CE7"](tab-1) tab, switch the Namespace at the top left to `compliance-namespace`,
and click the <img src="../assets/icons/worker.svg" alt="" width="20" height="20" style="display:inline;vertical-align:-4px;margin:0 2px"> **Workers** icon in the left sidebar. A Worker with the Worker SDK
Python is RUNNING on `compliance-risk`:

![Workers page: the Python Compliance Worker RUNNING on compliance-risk](../assets/shots/python-workers.png)

Java Compliance Workers you stopped still show RUNNING for about 6 minutes
after each stop. The dock stops a Worker without telling the server, so the
server waits for its heartbeats to run out before it drops the row.

Click **Worker logs**, then **Compliance · Python**. The Python Worker checked
TXN-A and TXN-C, and all three payments completed. No Java file changed:

![Worker logs: the Python Compliance Worker checked TXN-A and TXN-C](../assets/shots/python-log.png)

# Make the Python check fail, then recover

**Learn.** The failure-rate control works on the Python Worker too. Its check
now fails with a Python error, and Temporal retries it inside Compliance's
Namespace, as it did for the Java Worker in Challenge 10. The Java Payments
Workflow still sees one running Nexus Operation.

**Do.** In the [button label="Lab" background="#444CE7"](tab-1) tab:

1. Click **Compliance failure rate** and pick **100%**.
2. Click **Send payments**.
3. Switch the Namespace at the top left to `compliance-namespace`, open the
   newest **compliance-TXN-A**, and open **Pending Activities**.

Every attempt fails, and Temporal keeps retrying:

![Pending Activity CheckCompliance: attempts climbing, a Python RuntimeError](../assets/shots/python-retries.png)

The payment doesn't fail. It waits, because the Retry Policy sets no maximum
attempts.

Set **Compliance failure rate** back to **0%**. Switch the Namespace to
`payments-namespace`. The newest TXN-A, TXN-C and TXN-D are Completed, with
no change to any Java file:

![payments-namespace: the newest three payments Completed](../assets/shots/python-recovered.png)

Click **Check**.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
