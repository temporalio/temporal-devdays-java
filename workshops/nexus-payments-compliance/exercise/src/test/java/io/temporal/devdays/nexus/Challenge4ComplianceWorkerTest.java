package io.temporal.devdays.nexus;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertTrue;

import io.temporal.devdays.nexus.compliance.ComplianceWorkerApp;
import io.temporal.devdays.nexus.shared.ComplianceRequest;
import io.temporal.devdays.nexus.shared.ComplianceResult;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Challenge 4: the Compliance Worker serves the Nexus Service. */
class Challenge4ComplianceWorkerTest {

    @Test
    @Tag("challenge4")
    void complianceWorkerServesTheNexusService() {
        try (Lab lab = new Lab()) {
            ComplianceWorkerApp.registerOn(lab.compliance);
            lab.payments.registerWorkflowImplementationTypes(ComplianceCaller.Impl.class);
            lab.start();

            ComplianceResult result = assertDoesNotThrow(
                    () -> lab.newStub(ComplianceCaller.class, Shared.PAYMENTS_TASK_QUEUE)
                            .call(new ComplianceRequest("TXN-A", 250.00, "US", "US")),
                    "Nothing answered the Nexus call: ComplianceWorkerApp.registerOn must call "
                            + "worker.registerNexusServiceImplementation(new ComplianceNexusServiceImpl()) (TODO 3)");
            assertTrue(result.approved(), "TXN-A should be approved through the Compliance Worker");
        }
    }
}
