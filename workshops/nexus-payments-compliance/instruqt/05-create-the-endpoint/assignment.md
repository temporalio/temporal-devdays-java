---
slug: create-the-endpoint
id: mqqklg9svhit
type: challenge
title: 5. Create the Endpoint
teaser: 'Create compliance-endpoint: a name that routes calls to Compliance.'
notes:
- type: text
  contents: |-
    # The Endpoint routes by name

    A Nexus Endpoint is a name registered in the cluster. It routes calls to
    Compliance's Namespace and Task Queue. If Compliance moves, only the Endpoint
    changes.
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

&#10060; **Not quite.** The Endpoint stores both, so Payments does not need either.

![What really happens](../assets/05-reveal.svg)

</details>

<details>
<summary><b>B.</b> Only the Namespace.</summary>

&#10060; **Not quite.** The Endpoint holds the Namespace too.

![What really happens](../assets/05-reveal.svg)

</details>

<details>
<summary><b>C.</b> Nothing. The Endpoint routes the call.</summary>

&#9989; **Correct.** The Endpoint stores the Namespace and Task Queue. Compliance can move, and Payments changes no code.

![What really happens](../assets/05-reveal.svg)

</details>

# Create the Endpoint

**Observe.** In the [button label="Code" background="#444CE7"](tab-0) tab, open a terminal: **Terminal > New Terminal**,
or `Ctrl+` backtick.

**Learn.** You create the Endpoint in the cluster with the CLI. Neither
team's code defines it. Its target is Compliance's Namespace and the Task Queue
its Worker polls.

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
