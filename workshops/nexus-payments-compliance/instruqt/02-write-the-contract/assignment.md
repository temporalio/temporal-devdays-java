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

    With Nexus the two teams share only a contract: the calls, and their input and
    result types. The code that implements them stays in Compliance's project.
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
timelimit: 840
enhanced_loading: null
---

# Predict

![The scene before you answer](../assets/02-predict.svg)

**Payments needs Compliance's answer. What goes in the contract the two teams share?** Click the answer you expect.

<details>
<summary><b>A.</b> The risk rules.</summary>

&#10060; **Not quite.** The rules are Compliance's own code. Compliance changes them without asking Payments.

![What really happens](../assets/02-reveal.svg)

</details>

<details>
<summary><b>B.</b> The call: its name, its input type and its result type.</summary>

&#9989; **Correct.** A Nexus Service lists the calls and their types. Compliance can change how it decides without touching Payments.

![What really happens](../assets/02-reveal.svg)

</details>

<details>
<summary><b>C.</b> The ComplianceWorkflow class.</summary>

&#10060; **Not quite.** That is Compliance's implementation. Sharing it would couple the teams again.

![What really happens](../assets/02-reveal.svg)

</details>

# Make the interface a Nexus Service (TODO 1)

**Observe.** In the [button label="Code" background="#444CE7"](tab-0) tab, press `Ctrl+P` (`Cmd+P` on a Mac) and type `ComplianceNexusService`:

![Quick Open with ComplianceNexusService.java picked](../assets/shots/open-ComplianceNexusService.png)

<!-- snippet: exercise/src/main/java/io/temporal/devdays/nexus/shared/ComplianceNexusService.java TODO 1 dedent=1 -->
Lines 11-16 are a plain Java interface in `shared`:

```java
// TODO 1 start: make this a Nexus Service
public interface ComplianceNexusService {
    ComplianceResult checkCompliance(
            ComplianceRequest request);
}
// TODO 1 end
```

**Learn.** `@Service` makes the interface a Nexus Service, and `@Operation`
marks each method another team may call.

**Do.**

Put `@Service` on the interface and `@Operation` on `checkCompliance`.
The imports are already there.

<details>
<summary>Hint</summary>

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

<!-- snippet: solution/src/main/java/io/temporal/devdays/nexus/shared/ComplianceNexusService.java TODO 1 dedent=1 -->
Lines 11-18 of `solution/.../ComplianceNexusService.java`:

```java
// TODO 1 start: make this a Nexus Service
@Service
public interface ComplianceNexusService {
    @Operation
    ComplianceResult checkCompliance(
            ComplianceRequest request);
}
// TODO 1 end
```

</details>

# Checkpoint

Nothing changes in the Temporal UI yet, because nothing runs this contract.
The first visible result comes in Challenge 4, when the Compliance Worker
appears on the Workers page.

Click **Check**. It names any annotation that is missing.

---

**Please share your feedback so we can make better content for you.** The
**Feedback** tab takes a few seconds, and it is the only way we find out which
parts of this landed.
