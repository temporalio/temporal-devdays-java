# A second SDK only when crossing SDKs is the lesson

"One SDK per Workshop" keeps a Java Workshop from turning into a tour of
other-language versions of itself. Nexus is different: one of its selling
points is that teams on different SDKs call each other through the same
contract. The Nexus Workshop shows that with a stretch Challenge in which the
Compliance team moves to Python and the Java Payments code does not change.

A Workshop may use a second SDK when calling across SDKs is what it teaches.
The second SDK's code is prebuilt: the learner reads it and runs it, and it is
never a TODO, never a Check on learner code, and nothing in the Java Challenges
depends on it. Only the Workshops, Deck Segments and SDKs listed in
`scripts/verify-content.sh` may name the second SDK; it still fails on any
other SDK named anywhere.

Listed today: `workshops/nexus-payments-compliance/` and
`decks/java-master/segments/27-nexus.md`, Python.

## Considered Options

- **Learners write the Python handler** was rejected: a two-language lab needs
  Python tests and Checks, and the Java Challenges already fill 45 minutes.
- **Dropping the rule** was rejected: it still keeps every other Workshop on
  one SDK.

## Consequences

The Nexus Sandbox Image installs Python and the pinned Python SDK. The Control
Panel can start a Worker from any command (`command` in `panel.json`), not just
a Maven execution.
