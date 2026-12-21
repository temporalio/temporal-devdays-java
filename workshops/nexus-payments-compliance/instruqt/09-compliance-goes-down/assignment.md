---
slug: compliance-goes-down
id: xvbd3r3ytqbq
type: challenge
title: 9. Compliance Goes Down
teaser: Stop Compliance and watch Payments keep going.
notes:
- type: text
  contents: |-
    # Challenge 1's outage, on Compliance alone

    You repeat the outage from Challenge 1, but this time only Compliance stops.
tabs:
- id: ntid4lfdlgfn
  title: Code
  type: service
  hostname: workshop
  path: /?folder=/root/workshop/nexus-payments-compliance
  port: 8080
- id: fbatbogdyszh
  title: Lab
  type: service
  hostname: workshop
  path: /
  port: 8090
difficulty: advanced
timelimit: 840
enhanced_loading: null
---

# Predict

![The scene before you answer](../assets/09-predict.svg)

**Compliance is down and you send three payments. What happens to TXN-D now?** Click the answer you expect.

<details>
<summary><b>A.</b> It completes.</summary>

&#9989; **Correct.** TXN-D never reaches Compliance, and the Payments Worker is up. A and C wait at the boundary.

![What really happens](../assets/09-reveal.svg)

</details>

<details>
<summary><b>B.</b> It waits with the others.</summary>

&#10060; **Not quite.** That was the monolith. Payments now runs on its own Worker.

![What really happens](../assets/09-reveal.svg)

</details>

<details>
<summary><b>C.</b> It fails.</summary>

&#10060; **Not quite.** Nothing fails. TXN-D completes, and A and C wait durably for Compliance.

![What really happens](../assets/09-reveal.svg)

</details>

# Take Compliance down

**Learn.** A Nexus Operation waits durably. Payments has no retry or timeout
code for this. Temporal keeps the call open until Compliance answers.

**Do.**

![The dock: Compliance is running](../assets/shots/compliance-stop.png)

- [ ] **1** Click **Compliance** to stop it.
- [ ] **2** Click **Send payments**.

# Checkpoint

TXN-D completes, and TXN-A and TXN-C wait for Compliance:

![Payments list: TXN-A and TXN-C Running, TXN-D Completed](../assets/shots/compliance-down.png)

- [ ] Click **Compliance** to start it again, and watch A and C finish.

Click **Check**.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
