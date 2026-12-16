package io.temporal.devdays.nexus.compliance;

import io.temporal.activity.ActivityOptions;
import io.temporal.common.RetryOptions;
import io.temporal.devdays.nexus.shared.ComplianceRequest;
import io.temporal.devdays.nexus.shared.ComplianceResult;
import io.temporal.workflow.Workflow;
import java.time.Duration;

/** Compliance's own Workflow. When the check fails, it retries here, in Compliance's Namespace. */
public class ComplianceWorkflowImpl implements ComplianceWorkflow {
    private final ComplianceActivities activities = Workflow.newActivityStub(
            ComplianceActivities.class, ComplianceOptions.ACTIVITY_OPTIONS);

    @Override
    public ComplianceResult run(ComplianceRequest request) {
        return activities.checkCompliance(request);
    }

    /** One place for the Compliance Activity's options, so both callers retry it the same way. */
    public static final class ComplianceOptions {
        public static final ActivityOptions ACTIVITY_OPTIONS = ActivityOptions.newBuilder()
                .setStartToCloseTimeout(Duration.ofSeconds(10))
                .setRetryOptions(RetryOptions.newBuilder()
                        .setInitialInterval(Duration.ofSeconds(1))
                        .setMaximumInterval(Duration.ofSeconds(5))
                        .build())
                .build();

        private ComplianceOptions() {}
    }
}
