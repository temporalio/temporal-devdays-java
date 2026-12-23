# AGENTS.md

This repo holds the Java half of the Temporal DevDays program: Workshops
(Deck, Track, Exercise and Solution) that are assembled into customer Dev Days.

Read [`CONTEXT.md`](CONTEXT.md) before writing anything, and use its terms
exactly — Workshop, Dev Day, Track, Challenge, Check, Deck, Exercise, Solution,
Level, Authoring, Port. Read [`docs/adr/`](docs/adr/) before moving content
between repos or changing the Sandbox Image.

## House rules

- **No customer names**, anywhere: code, Decks, Tracks, ADRs, commit messages.
  Refer to "a customer Dev Day" and a date instead.
- **One SDK per Workshop.** A Workshop teaches Java and never names the other
  SDKs or other-language versions of itself. `scripts/verify-content.sh` fails
  otherwise. The one exception is a Workshop whose lesson is calling across
  SDKs: its second-SDK code is prebuilt, never a TODO, and it is listed in
  `verify-content.sh` (ADR 0007).
  Another: the Nexus diagram (`decks/java-master/components/NexusFlow.vue`)
  labels the handler team with another language, to show that Nexus connects
  teams across SDKs.
- **Exercise and Solution are structurally identical.** Same files, same names,
  same tests. The Exercise differs only where a numbered TODO is left undone.
- **TODOs are numbered** (`// TODO 1 start` ... `// TODO 1 end`, `TODO 2a`,
  `TODO 2b`) and match the Track's Challenge assignments. Stretch TODOs are
  marked `STRETCH` and nothing later depends on them.
- **Temporal Primitives are capitalized and have one icon.** Every Primitive
  in `CONTEXT.md` is capitalized in prose (slides, speaker notes, Tracks,
  Checks, test messages, ADRs), never in code, identifiers, CLI flags or URLs.
  Ordinary verbs stay lowercase ("update the Endpoint"); reword the generic
  sense ("a business process", not "a business workflow"). Icons are optional,
  but a Primitive's icon is always its own: `<TemporalIcon primitive="Task
  Queue" />`, mapped once in `decks/java-master/components/TemporalIcon.vue`.
  Every other functional icon also comes from that Temporal UI set, never an
  emoji; ZiggyHero mascot art is exempt.
- **A Track step that clicks a Temporal UI icon shows that icon**, inline
  before its name: the Temporal UI's own drawing (`TemporalIcon.vue`), white on
  the button blue, saved under the Track's `assets/icons/`. The learner links
  the word to the symbol they then click.
- **Callout notes go in the screenshot.** When a screenshot numbers several
  highlights, put each one's explanation next to its highlight (`note:` in the
  `shot()` marks), in blank space, never over code. Don't explain the numbers
  in the text below.
- **Every UI we build is responsive.** The Control Panel, Deck components and
  any page in a Sandbox fit the width they're given, from a phone-width
  Instruqt tab to a wide monitor: nothing runs off the edge or needs a
  sideways scroll. Rows wrap, and labels give way before controls do. Check a
  UI change at 1600, 1150, 900, 700 and 420 px wide before calling it done.
- **Every Workshop has one Level**: Foundations or Advanced.
- **Solutions are proven**: `mvn test` in `solution/` must pass, using
  `TestWorkflowEnvironment`, or a dev server the test starts itself
  (`DevServer` in the template) when the in-memory server cannot reproduce
  the behaviour.
- **Tests are grouped per Challenge** with JUnit 5 `@Tag("challengeN")`, and
  their assertion messages are written for learners: name the file, the method
  and the TODO (ADR 0002).
- **Every PR that adds a Deck or a Workshop adds its README row** in the same
  PR. Fill in what the PR contains, mark the rest `Pending`, and run
  `bash scripts/check-readme-index.sh`. The README index check fails the PR
  otherwise.
- **The first Challenge explains every tab.** A `# Your tabs` section lists
  each tab in the Challenge's `tabs:`, with its button and one line on what it
  is for, worded for this Workshop. Never just say the buttons are clickable.
- **One change at a time: Observe, Learn, Do.** Each TODO gets its own
  section, in the order the learner makes them: open the file and show the
  code (Observe), say what it does today and why that matters (Learn), then the
  edit as one plain sentence with its own hint and solution (Do). Never a "Where"
  section of snippets followed by a separate "Change it" list. Challenges that
  change no code say so in their heading ("Read the code").
- **Actions are sentences or numbered steps, never checkboxes.** Instruqt
  draws `- [ ]` as a box the learner cannot tick. One action is a plain
  sentence. Several in a row are a numbered list whose numbers match the
  callouts in the screenshot above it, with each wait in the same step as the
  click that causes it.
- **One Task, one file per Challenge.** A Challenge asks for exactly one Task
  (CONTEXT.md) and opens at most one file. Two goals are two Challenges.
- **Every Challenge opens with a Predict whose answers are clickable.** One
  `<details>` per option: it says right or wrong, why, and plays the reveal
  scene. Never "pick one in your head".
- **Screenshots over text.** Every instruction in the Lab, the Temporal UI or
  the editor is an annotated screenshot with numbered highlights and one line
  per click, generated by a script from the real Sandbox Image, never taken by
  hand. Learn is at most two sentences. Code stays text, and every code line
  fits in 60 characters (`scripts/check-snippets.py` fails otherwise; use
  `dedent=1` on snippet markers). Workshops written before these three rules
  follow them at their next edit.
- **Every Challenge ends by asking for feedback.** The last thing in each
  assignment is the feedback block from the assignment skeleton, pointing at
  the **Feedback** tab. `scripts/verify-content.sh` fails otherwise.
- New Workshops start from `workshops/_template/`. Sandbox Images build `FROM`
  the shared `sandbox-base/` image (ADR 0003).

## Layout

```
sandbox-base/      the shared Sandbox base image, Check and Skip helpers
workshops/<slug>/
  exercise/        learner starts here (Maven project)
  solution/        completed counterpart
  instruqt/        the Track
  sandbox/         the Workshop's Sandbox Image (FROM sandbox-base)
decks/<slug>/      the Slidev Deck (none yet)
docs/adr/          decisions
docs/authoring/    cost records
scripts/           tooling
```

## Toolchain

Java 21, Maven 3.9, one `pom.xml` per Exercise and Solution tree, Temporal
Java SDK (`io.temporal:temporal-sdk`, `temporal-testing`), JUnit 5. Packages are
`io.temporal.devdays.<workshop>`. The Worker and starter run with
`mvn -q compile exec:java@worker` and `mvn -q compile exec:java@starter`.
