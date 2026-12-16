# The Java Nexus Workshop lives here, not in its topic repo

ADR 0001 sends a Port whose Workshop already lives in a Temporal-owned topic
repo into that repo, and named `edu-nexus-code` as its example. The Java Nexus
Workshop is the exception: it lives in this repo, as
`workshops/nexus-payments-compliance/`, with its Segment in
`decks/java-master/segments/27-nexus.md`.

`edu-nexus-code/java` is a written tutorial with no Track, no tests and no
Checks, on an older SDK. Building the Java Track there means rebuilding what
this repo already has: the shared Sandbox base image, the Check and Skip
helpers, `verify-content`, `test-track-local` and proven Solutions. The other
languages' Tracks in that repo also let Checks pass on incomplete work, which
learner feedback named as the first thing to fix.

## Considered Options

- **A new `java/` Track in `edu-nexus-code`**, as ADR 0001 says, was rejected
  for the reasons above, and because a customer Dev Day needed the Track within
  a week.
- **Rewriting `edu-nexus-code/java` in place** was rejected: it is a published
  tutorial that learners follow as written.

## Consequences

The Workshop adds a Control Panel to `sandbox-base` (`sandbox-base/panel/`),
which any later multi-Worker Track can reuse; see ADR 0003.

`edu-nexus-code` keeps its own Nexus Tracks for its other languages. The two
are not kept in step.
