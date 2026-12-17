package io.temporal.devdays.essentials.nexus;

import io.temporal.workflow.Workflow;

/** The same call after Nexus: Compliance's Workflow, in Compliance's Namespace. */
public class AfterNexus {
    // slide: 27-nexus.md "After: Compliance's Workflow, through Nexus"
    private final ComplianceNexusService compliance =
            Workflow.newNexusServiceStub(ComplianceNexusService.class);

    ComplianceResult approve(ComplianceRequest request) {
        return compliance.checkCompliance(request);
    }
    // end slide
}
