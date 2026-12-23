package io.temporal.devdays.nexus;

import io.temporal.activity.ActivityOptions;
import io.temporal.common.RetryOptions;
import io.temporal.devdays.nexus.shared.ComplianceRequest;
import io.temporal.devdays.nexus.shared.ComplianceResult;
import io.temporal.workflow.Workflow;
import io.temporal.workflow.WorkflowInterface;
import io.temporal.workflow.WorkflowMethod;
import java.time.Duration;

/**
 * Test-only: asks the Worker it runs on for Compliance's Activity, once. It
 * fails when that Worker no longer has the Activity registered.
 */
@WorkflowInterface
public interface ActivityProbe {
    @WorkflowMethod
    ComplianceResult probe(ComplianceRequest request);

    class Impl implements ActivityProbe {
        @Override
        public ComplianceResult probe(ComplianceRequest request) {
            return Workflow.newUntypedActivityStub(ActivityOptions.newBuilder()
                            .setStartToCloseTimeout(Duration.ofSeconds(5))
                            .setRetryOptions(RetryOptions.newBuilder().setMaximumAttempts(1).build())
                            .build())
                    .execute("CheckCompliance", ComplianceResult.class, request);
        }
    }
}
