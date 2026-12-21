---
slug: compliance-is-failing
id: c9wg5pzcglnm
type: challenge
title: 10. Compliance Is Failing
teaser: Make Compliance fail on demand, and see where the retries happen.
notes:
- type: text
  contents: |-
    # Compliance runs, but its check fails

    The Compliance Worker is running, but its check fails. The dock now has a
    **Compliance failure rate** control.
tabs:
- id: yafqhv66gfbq
  title: Code
  type: service
  hostname: workshop
  path: /?folder=/root/workshop/nexus-payments-compliance
  port: 8080
- id: cu5ucxoxecn4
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

![The scene before you answer](../assets/10-predict.svg)

**Compliance's check fails 80% of the time. Where do the retries happen?** Click the answer you expect.

<details>
<summary><b>A.</b> In the Payments Workflow.</summary>

&#10060; **Not quite.** Payments sees one Nexus Operation, still running. It retries nothing itself.

![What really happens](../assets/10-reveal.svg)

</details>

<details>
<summary><b>B.</b> Inside Compliance's Namespace. Payments just waits.</summary>

&#9989; **Correct.** The check is Compliance's Activity, retried on Compliance's side. Payments sees one result.

![What really happens](../assets/10-reveal.svg)

</details>

<details>
<summary><b>C.</b> Nowhere. The payment fails.</summary>

&#10060; **Not quite.** Temporal retries the Activity until it succeeds.

![What really happens](../assets/10-reveal.svg)

</details>

# Make Compliance fail

**Learn.** A failing check is retried on Compliance's own Activity. Payments
sees one Nexus Operation that is still running.

**Do.**

![The dock: Compliance failure rate, the 80% preset, Send payments](../assets/shots/failure-rate.png)

- [ ] **1** Click **Compliance failure rate**.
- [ ] **2** Pick **80%**.
- [ ] **3** Click **Send payments**.
- [ ] Switch the Namespace (top left) to `compliance-namespace`, open the newest
  **compliance-TXN-A**, then **Pending Activities**.

# Checkpoint

**1** The attempt count climbs. **2** Each failure is a simulated outage:

![Pending Activity CheckCompliance: Attempt 5, Simulated outage](../assets/shots/compliance-retries.png)

- [ ] Set the failure rate back to **0%**, and watch every payment finish.

Click **Check**.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
