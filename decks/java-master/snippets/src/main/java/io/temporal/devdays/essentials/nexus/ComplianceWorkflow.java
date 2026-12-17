package io.temporal.devdays.essentials.nexus;

import io.temporal.workflow.WorkflowInterface;
import io.temporal.workflow.WorkflowMethod;

@WorkflowInterface
public interface ComplianceWorkflow {
    @WorkflowMethod
    ComplianceResult run(ComplianceRequest request);
}
