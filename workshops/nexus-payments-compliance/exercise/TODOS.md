# TODOs

Every TODO in this Workshop, in the order you do them. Each Challenge in the
Track covers one row, and its Check fails until that row is done. Challenge 1
changes no code.

| TODO | Challenge | File | What to do |
|---|---|---|---|
| 1 | 2 | `shared/ComplianceNexusService.java` | Put `@Service` on the interface and `@Operation` on `checkCompliance`. |
| 2 | 3 | `compliance/ComplianceNexusServiceImpl.java` | Make `checkCompliance()` return `WorkflowRunOperation.fromWorkflowMethod(...)`, starting `ComplianceWorkflow`. |
| 3 | 4 | `compliance/ComplianceWorkerApp.java` | Register `ComplianceNexusServiceImpl` with `worker.registerNexusServiceImplementation`. |
| 4 | 6 | `payments/PaymentsWorkerApp.java` | In `workflowOptions()`, map `ComplianceNexusService` to the `compliance-endpoint` Endpoint. |
| 5 | 7 | `payments/PaymentProcessingWorkflowImpl.java` | Make the `compliance` field a Nexus stub: `Workflow.newNexusServiceStub(ComplianceNexusService.class)`. |
| 6 | 8 | `payments/PaymentsWorkerApp.java` | Delete the line that registers `ComplianceActivitiesImpl` on the Payments Worker. |

Each TODO sits between a `// TODO N start` and a `// TODO N end` comment. Change
only the lines between them.
