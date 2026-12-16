package io.temporal.devdays.nexus;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import io.temporal.api.enums.v1.EventType;
import io.temporal.devdays.nexus.compliance.ComplianceWorkerApp;
import io.temporal.devdays.nexus.payments.PaymentsWorkerApp;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Challenge 7: Payments calls Compliance through Nexus, with the same call line. */
class Challenge7NexusCallTest {
    private static final String TODO = "PaymentProcessingWorkflowImpl's compliance field (TODO 5)";

    @Test
    @Tag("challenge7")
    void paymentCallsComplianceThroughNexus() {
        try (Lab lab = new Lab()) {
            PaymentsWorkerApp.registerOn(lab.payments);
            ComplianceWorkerApp.registerOn(lab.compliance);
            lab.start();

            assertEquals("COMPLETED", lab.pay(Lab.TXN_A).status(), "TXN-A should complete");
            assertTrue(lab.lastHistoryHas(EventType.EVENT_TYPE_NEXUS_OPERATION_SCHEDULED),
                    "TXN-A's Event History has no NexusOperationScheduled event, so Compliance still runs as an "
                            + "Activity: " + TODO + " must be Workflow.newNexusServiceStub(ComplianceNexusService.class)");
            assertTrue(lab.lastHistoryHas(EventType.EVENT_TYPE_NEXUS_OPERATION_COMPLETED),
                    "TXN-A's Nexus Operation should complete");

            assertEquals("DECLINED", lab.pay(Lab.TXN_C).status(), "TXN-C is over $50,000: Compliance declines it");
            assertEquals("REJECTED", lab.pay(Lab.TXN_D).status(), "TXN-D has no receiving account: it fails validation");
        }
    }
}
