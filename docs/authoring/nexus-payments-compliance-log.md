# Authoring log: Calling Another Team's Workflow (Nexus, Java)

New Workshop `nexus-payments-compliance`, Track slug `nexus-java`, Segment
`decks/java-master/segments/27-nexus.md` plus `slides-nexus.md` for a
90-minute Dev Day block. Times are UTC. Built for a customer Dev Day in the week
of 2026-12-21.

| Phase | Start | End |
|---|---|---|
| Research (earlier Nexus Tracks and Decks, learner feedback), plan, clickable prototype | 2026-12-16T19:48Z | 2026-12-16T20:18Z |
| Track: Exercise, Solution, tests; Control Panel in `sandbox-base/panel/` | 2026-12-16T20:18Z | 2026-12-16T20:58Z |
| Other: SDK 1.42.0 / CLI 1.10.2 upgrade of every Workshop (PR #13) | 2026-12-16T20:58Z | 2026-12-16T21:15Z |
| Track: Sandbox Image, Track, Predict scenes, local Track test | 2026-12-16T21:15Z | 2026-12-16T21:40Z |
| Deck: Segment, `NexusMap`, snippets, `slides-nexus.md`, export review | 2026-12-16T21:40Z | 2026-12-16T22:10Z |
| Docs: ADR 0006, README row, panel README, `demo.sh` | 2026-12-16T22:10Z | 2026-12-16T22:30Z |

The phases overlap inside one session (transcript `0dce98d9`), so a time
window cannot split the Deck, the Track and the upgrade cleanly. The session
total is measured with `--transcript 0dce98d9`; the README's cost columns stay
`Pending` until it is split by hand.

Not yet done, needs a person:

- Make the GHCR package `nexus-java-sandbox` public, then push the Track
  (`instruqt track push --force`) and run the live click-through with a timer.
- Record the demo fallback clips into `decks/java-master/public/nexus/`.
- Replace the lab slide's link with the Dev Day's invite link.
