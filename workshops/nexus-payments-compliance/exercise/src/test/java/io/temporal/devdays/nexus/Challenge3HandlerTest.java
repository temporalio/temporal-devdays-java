package io.temporal.devdays.nexus;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import io.temporal.devdays.nexus.compliance.ComplianceActivitiesImpl;
import io.temporal.devdays.nexus.compliance.ComplianceNexusServiceImpl;
import io.temporal.devdays.nexus.compliance.ComplianceWorkflowImpl;
import io.temporal.devdays.nexus.shared.ComplianceRequest;
import io.temporal.devdays.nexus.shared.ComplianceResult;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Challenge 3: the handler starts a ComplianceWorkflow and returns its result. */
class Challenge3HandlerTest {
    private static final String TODO = "ComplianceNexusServiceImpl.checkCompliance (TODO 2)";

    @Test
    @Tag("challenge3")
    void handlerIsReturned() {
        assertNotNull(
                assertDoesNotThrow(() -> new ComplianceNexusServiceImpl().checkCompliance(),
                        TODO + " still throws: return WorkflowRunOperation.fromWorkflowMethod(...)"),
                TODO + " returned null: return WorkflowRunOperation.fromWorkflowMethod(...)");
    }

    @Test
    @Tag("challenge3")
    void handlerRunsTheComplianceWorkflow() {
        try (Lab lab = new Lab()) {
            lab.compliance.registerWorkflowImplementationTypes(ComplianceWorkflowImpl.class);
            lab.compliance.registerActivitiesImplementations(new ComplianceActivitiesImpl());
            assertDoesNotThrow(
                    () -> lab.compliance.registerNexusServiceImplementation(new ComplianceNexusServiceImpl()),
                    TODO + " still throws: return WorkflowRunOperation.fromWorkflowMethod(...)");
            lab.payments.registerWorkflowImplementationTypes(ComplianceCaller.Impl.class);
            lab.start();

            ComplianceResult routine = assertDoesNotThrow(
                    () -> lab.newStub(ComplianceCaller.class, Shared.PAYMENTS_TASK_QUEUE)
                            .call(new ComplianceRequest("TXN-A", 250.00, "US", "US")),
                    "A Nexus call to checkCompliance failed: " + TODO
                            + " must start ComplianceWorkflow with its run method");
            assertTrue(routine.approved(), TODO + " must return ComplianceWorkflow's result: TXN-A is approved");

            ComplianceResult large = lab.newStub(ComplianceCaller.class, Shared.PAYMENTS_TASK_QUEUE)
                    .call(new ComplianceRequest("TXN-C", 75_000.00, "US", "US"));
            assertFalse(large.approved(), TODO + " must return ComplianceWorkflow's result: TXN-C is declined");
            assertEquals("HIGH", large.riskLevel(), TODO + " must return ComplianceWorkflow's result");
        }
    }
}
