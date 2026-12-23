package io.temporal.devdays.essentials.nexus;

public class ComplianceWorkflowImpl implements ComplianceWorkflow {
    @Override
    public ComplianceResult run(ComplianceRequest request) {
        return new ComplianceResult(request.amount() <= 50_000, request.amount() <= 50_000 ? "LOW" : "HIGH");
    }
}
