package io.temporal.devdays.essentials.nexus;

import io.temporal.activity.ActivityOptions;
import io.temporal.workflow.Workflow;
import java.time.Duration;

/** The Payments Workflow's call to Compliance, before Nexus: a local Activity. */
public class BeforeNexus {
    static final ActivityOptions OPTIONS =
            ActivityOptions.newBuilder().setStartToCloseTimeout(Duration.ofSeconds(10)).build();

    // slide: 27-nexus.md "Before: an Activity in your Worker"
    private final ComplianceActivities compliance =
            Workflow.newActivityStub(ComplianceActivities.class, OPTIONS);

    ComplianceResult approve(ComplianceRequest request) {
        return compliance.checkCompliance(request);
    }
    // end slide
}
