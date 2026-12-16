package io.temporal.devdays.nexus;

import io.temporal.devdays.nexus.shared.ComplianceNexusService;
import io.temporal.devdays.nexus.shared.ComplianceRequest;
import io.temporal.devdays.nexus.shared.ComplianceResult;
import io.temporal.workflow.NexusOperationOptions;
import io.temporal.workflow.NexusServiceOptions;
import io.temporal.workflow.Workflow;
import io.temporal.workflow.WorkflowInterface;
import io.temporal.workflow.WorkflowMethod;
import java.time.Duration;

/**
 * Test-only: a Workflow that calls Compliance through the Endpoint, so the
 * Compliance side can be tested before Payments is changed.
 */
@WorkflowInterface
public interface ComplianceCaller {
    @WorkflowMethod
    ComplianceResult call(ComplianceRequest request);

    class Impl implements ComplianceCaller {
        private final ComplianceNexusService compliance = Workflow.newNexusServiceStub(
                ComplianceNexusService.class,
                NexusServiceOptions.newBuilder()
                        .setEndpoint(Shared.COMPLIANCE_ENDPOINT)
                        .setOperationOptions(NexusOperationOptions.newBuilder()
                                .setScheduleToCloseTimeout(Duration.ofSeconds(20))
                                .build())
                        .build());

        @Override
        public ComplianceResult call(ComplianceRequest request) {
            return compliance.checkCompliance(request);
        }
    }
}
