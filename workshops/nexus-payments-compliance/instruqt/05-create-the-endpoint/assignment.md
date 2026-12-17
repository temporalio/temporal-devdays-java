---
slug: create-the-endpoint
id: mqqklg9svhit
type: challenge
title: 5. Create the Endpoint
teaser: 'Create compliance-endpoint: a name that routes calls to Compliance.'
notes:
- type: text
  contents: |-
    # A name, not an address

    A Nexus Endpoint is a name in the cluster that routes calls to Compliance's
    Namespace and Task Queue. If Compliance moves, only the Endpoint changes.
tabs:
- id: isrlt8j569va
  title: Code
  type: service
  hostname: workshop
  path: /?folder=/root/workshop/nexus-payments-compliance
  port: 8080
- id: gcnuf7ylzh2x
  title: Lab
  type: service
  hostname: workshop
  path: /
  port: 8090
difficulty: advanced
timelimit: 780
enhanced_loading: null
---

# Predict

![The scene before you answer](../assets/05-predict.svg)

**Payments calls compliance-endpoint. What does Payments need to know about Compliance's Namespace and Task Queue?** Click the answer you expect.

<details>
<summary><b>A.</b> Both.</summary>

&#10060; **Not quite.** That is the coupling the Endpoint removes.

![What really happens](../assets/05-reveal.svg)

</details>

<details>
<summary><b>B.</b> Only the Namespace.</summary>

&#10060; **Not quite.** The Endpoint holds the Namespace too.

![What really happens](../assets/05-reveal.svg)

</details>

<details>
<summary><b>C.</b> Nothing: the Endpoint routes the call.</summary>

&#9989; **Correct.** An Endpoint is a name, not an address. Compliance can move and Payments never changes a line.

![What really happens](../assets/05-reveal.svg)

</details>

# Create the Endpoint

**Observe.** In the [button label="Code" background="#444CE7"](tab-0) tab, open a terminal: **Terminal > New Terminal**,
or `Ctrl+` backtick.

**Learn.** The Endpoint belongs to the cluster, not to either team's code. Its
target is Compliance's Namespace and the Task Queue its Worker polls.

**Do.**

- [ ] Run:

```bash
temporal operator nexus endpoint create \
  --name compliance-endpoint \
  --target-namespace compliance-namespace \
  --target-task-queue compliance-risk
```

# Checkpoint

The terminal says the Endpoint was created:

![Terminal: Endpoint compliance-endpoint successfully created](../assets/shots/endpoint-create.png)

Click **Check**.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
