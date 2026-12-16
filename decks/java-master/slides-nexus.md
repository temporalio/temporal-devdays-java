---
theme: ./theme
title: "Calling Another Team's Workflow: Java"
info: |
  ## Calling another team's Workflow, Java
  A 90-minute Dev Day block: 30 minutes of interactive slides, the 45-minute
  Nexus lab, and 15 minutes of Q&A. The slides are segments/27-nexus.md from
  the Essentials Deck (slides.md), so both stay in step.
author: Nikolay Advolodkin
keywords: temporal,java,nexus,namespaces
colorSchema: dark
fonts:
  sans: "Inter"
  mono: "Noto Sans Mono"
  weights: "200,300,400,500,600"
  italic: false
mdc: true
themeConfig:
  footer: "Calling another team's Workflow | Java"
  toc:
    - id: nexus
      label: Calling another team's Workflow
    - id: lab
      label: "Lab: Call Another Team's Workflow"
    - id: qa
      label: Q&A
layout: cover
variant: planet-teal
---

# Calling Another Team's Workflow

## Java · Temporal Nexus

<!--
Run with: npx slidev slides-nexus.md

Timing: 30 minutes of slides with an interaction every few minutes, 45 minutes
of lab, 15 minutes of Q&A. Two live demos use the lab's own Control Panel:
before the session run workshops/nexus-payments-compliance/sandbox/demo.sh
monolith and keep http://localhost:8090 open in a tab.
-->

---
src: ./segments/00-open.md
---

---
layout: section
---

<ZiggyHero scene="bridge">

# Calling another team's Workflow

Across Namespaces, durably

</ZiggyHero>

<!--
Segment 27 is the Nexus block of a customer Dev Day: 30 minutes of slides, the
45-minute lab, then 15 minutes of Q&A. It runs on its own as slides-nexus.md.
The live demos use the lab's own Sandbox Image
(workshops/nexus-payments-compliance/sandbox/demo.sh).
-->

---
src: ./segments/27-nexus.md
---

---
layout: exercise
minutes: 45
heading: "Lab: Call Another Team's Workflow"
---

<CopyLink href="https://play.instruqt.com/temporal/tracks/nexus-java" />

Seven Challenges · two tabs · one change each

<!--
The Nexus Workshop's lab (workshops/nexus-payments-compliance): Payments and
Compliance start in one Worker and end in two Namespaces joined by a Nexus
Endpoint. 44 minutes of Challenges; the Track's own limit is 60.

Replace the link with the invite link before the Dev Day. Leave this slide up
while people open the lab.
-->

---
layout: qa
---

<!--
Fifteen minutes. The Q&A bank, for questions the slides left out on purpose.

- Sync vs async Operations: a handler can answer in the request (sync, must
  finish within 10 seconds) or start a Workflow and answer later (async, up to
  60 days ScheduleToClose). The lab uses async, fromWorkflowMethod.
- Operation tokens and callbacks: an async Operation returns a token; when the
  handler Workflow finishes, the server calls back the caller. You never see
  either in code.
- The Nexus Registry: in Temporal Cloud, Endpoints live in an account-wide
  registry with access policies (which caller Namespaces may call) and audit
  logs. Terraform manages them.
- Security: callers need no credentials for the target Namespace. Cloud
  enforces the Endpoint's allow-list. Per-Endpoint encryption keys: a codec gets
  NexusSerializationContext (Endpoint, Service, Operation), experimental in Java
  SDK 1.42.0.
- Cost and limits: an Operation is billed like other actions in Cloud. 30
  in-flight Nexus Operations per Workflow; 100 Endpoints per account by default
  (support can raise it).
- Cross-region and multi-cloud: Cloud routes Nexus calls across regions and
  across AWS and GCP.
- Self-hosted: Nexus is on by default from Server 1.30; cross-namespace calls
  work in one cluster. External Endpoints are experimental.
- Schema changes: treat the Service like any API. Add Operations or optional
  fields; version by adding a new Operation, not by changing one.
- Nexus vs Signals: Signals are fire-and-forget into a Workflow you know the ID
  of, in a Namespace you can write to. Nexus is a typed request with a result,
  routed by name, across Namespaces.
- What's coming: the @TemporalOperation / TemporalNexusClient handler style and
  Standalone Nexus Operations (calls from outside a Workflow), both
  experimental or preview in Java today.

Sources: Temporal docs, Evaluate > Nexus (limits), Self-hosted Nexus guide,
Java Nexus feature guide and Standalone Operations page.
-->

---
layout: end
---

# Thank you!
