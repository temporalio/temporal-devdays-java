package io.temporal.devdays.nexus;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;

import io.temporal.devdays.nexus.compliance.ComplianceWorkerApp;
import io.temporal.devdays.nexus.payments.PaymentsWorkerApp;
import io.temporal.workflow.NexusServiceOptions;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Challenge 6: Payments knows which Endpoint serves ComplianceNexusService. */
class Challenge6EndpointMappingTest {
    private static final String TODO = "PaymentsWorkerApp.workflowOptions (TODO 4)";

    @Test
    @Tag("challenge6")
    void paymentsMapsTheServiceToTheEndpoint() {
        NexusServiceOptions options =
                PaymentsWorkerApp.workflowOptions().getNexusServiceOptions().get(Shared.COMPLIANCE_SERVICE);
        assertNotNull(options, TODO + " must map \"" + Shared.COMPLIANCE_SERVICE
                + "\" with setNexusServiceOptions(Map.of(...))");
        assertEquals(Shared.COMPLIANCE_ENDPOINT, options.getEndpoint(),
                TODO + " must set the endpoint to \"" + Shared.COMPLIANCE_ENDPOINT + "\"");
    }

    @Test
    @Tag("challenge6")
    void paymentsStillComplete() {
        try (Lab lab = new Lab()) {
            PaymentsWorkerApp.registerOn(lab.payments);
            ComplianceWorkerApp.registerOn(lab.compliance);
            lab.start();

            assertEquals("COMPLETED", lab.pay(Lab.TXN_A).status(),
                    "TXN-A should still complete after " + TODO);
        }
    }
}
