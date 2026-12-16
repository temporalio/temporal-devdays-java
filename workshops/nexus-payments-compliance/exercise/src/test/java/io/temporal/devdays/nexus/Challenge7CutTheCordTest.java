package io.temporal.devdays.nexus;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import io.temporal.client.WorkflowFailedException;
import io.temporal.devdays.nexus.compliance.ComplianceWorkerApp;
import io.temporal.devdays.nexus.payments.PaymentsWorkerApp;
import io.temporal.devdays.nexus.shared.ComplianceRequest;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Challenge 7: the Payments Worker no longer runs any Compliance code. */
class Challenge7CutTheCordTest {

    @Test
    @Tag("challenge7")
    void paymentsWorkerNoLongerRunsComplianceCode() {
        try (Lab lab = new Lab()) {
            PaymentsWorkerApp.registerOn(lab.payments);
            lab.payments.registerWorkflowImplementationTypes(ActivityProbe.Impl.class);
            ComplianceWorkerApp.registerOn(lab.compliance);
            lab.start();

            assertThrows(WorkflowFailedException.class,
                    () -> lab.newStub(ActivityProbe.class, Shared.PAYMENTS_TASK_QUEUE)
                            .probe(new ComplianceRequest("TXN-A", 250.00, "US", "US")),
                    "The Payments Worker still runs Compliance's Activity: delete the "
                            + "registerActivitiesImplementations(new ComplianceActivitiesImpl()) line in "
                            + "PaymentsWorkerApp.registerOn (TODO 6)");

            assertEquals("COMPLETED", lab.pay(Lab.TXN_A).status(),
                    "TXN-A should complete with Compliance's code only on the Compliance Worker");
        }
    }
}
