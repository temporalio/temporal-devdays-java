---
slug: write-the-contract
id: wiijnyihqsol
type: challenge
title: 2. Write the Contract
teaser: 'Turn ComplianceNexusService into a Nexus Service: the menu Compliance offers.'
notes:
- type: text
  contents: |-
    # What should Payments depend on?

    Today Payments imports Compliance's classes. Any change Compliance makes can
    break Payments' build.

    With Nexus, the two teams share only a contract: the names of the calls and
    their input and result types. Compliance's code stays Compliance's.
tabs:
- id: vmxq1yyajrz3
  title: Code
  type: service
  hostname: workshop
  path: /?folder=/root/workshop/nexus-payments-compliance
  port: 8080
- id: lpuexqcmsub0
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

![The scene before you answer](../assets/02-predict.svg)

Payments needs Compliance's answer. What goes in the contract the two teams share?

- **A.** The risk rules.
- **B.** The call: its name, its input type and its result type.
- **C.** The ComplianceWorkflow class.

Pick one in your head, then open the answer. It plays out what really happens.

<details>
<summary>Show what happens</summary>

![What really happens](../assets/02-reveal.svg)

**B. The call: its name, its input type and its result type.** A Nexus Service is the menu, not the kitchen. It names the Operations and their types, and nothing else, so Compliance can change how it decides without touching Payments.

</details>

# Make the interface a Nexus Service (TODO 1)

**Observe.** Open `ComplianceNexusService.java` in the [button label="Code" background="#444CE7"](tab-0) tab. Press `Ctrl+P` (`Cmd+P` on a Mac) and type the file name. It is in the
`shared` package: the only code both teams compile against.

<!-- snippet: exercise/src/main/java/io/temporal/devdays/nexus/shared/ComplianceNexusService.java TODO 1 -->
Lines 11-15 are a plain Java interface with one method:

```java
// TODO 1 start: make this interface a Nexus Service, and checkCompliance one of its Operations
public interface ComplianceNexusService {
    ComplianceResult checkCompliance(ComplianceRequest request);
}
// TODO 1 end
```

**Learn.** Two annotations from `io.nexusrpc` turn it into a contract. `@Service`
marks the interface as a Nexus Service, named `ComplianceNexusService`.
`@Operation` marks each method another team may call. The records it uses,
`ComplianceRequest` and `ComplianceResult`, sit beside it in `shared`.

**Do.**

- [ ] Between the TODO 1 markers, put `@Service` on the interface and
  `@Operation` on `checkCompliance`. The imports are already there.

<details>
<summary>Hint</summary>

Annotations go on the line above what they mark:

```java
@SomeAnnotation
public interface Menu {
    @OtherAnnotation
    Dish order(Request request);
}
```

</details>

<details>
<summary>Show solution</summary>

<!-- snippet: solution/src/main/java/io/temporal/devdays/nexus/shared/ComplianceNexusService.java TODO 1 -->
Lines 11-17 of `solution/.../ComplianceNexusService.java`:

```java
// TODO 1 start: make this interface a Nexus Service, and checkCompliance one of its Operations
@Service
public interface ComplianceNexusService {
    @Operation
    ComplianceResult checkCompliance(ComplianceRequest request);
}
// TODO 1 end
```

</details>

# Checkpoint

Nothing runs differently yet: the Monolith still checks compliance as an
Activity. Send payments in the [button label="Lab" background="#444CE7"](tab-1) tab if you like; they still complete.

Click **Check**. It reads the annotations and names the one that is missing.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
