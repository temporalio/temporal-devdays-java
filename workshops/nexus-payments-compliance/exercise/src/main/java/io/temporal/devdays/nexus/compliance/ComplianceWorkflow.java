package io.temporal.devdays.nexus.compliance;

import io.temporal.devdays.nexus.shared.ComplianceRequest;
import io.temporal.devdays.nexus.shared.ComplianceResult;
import io.temporal.workflow.WorkflowInterface;
import io.temporal.workflow.WorkflowMethod;

@WorkflowInterface
public interface ComplianceWorkflow {
    @WorkflowMethod
    ComplianceResult run(ComplianceRequest request);
}
