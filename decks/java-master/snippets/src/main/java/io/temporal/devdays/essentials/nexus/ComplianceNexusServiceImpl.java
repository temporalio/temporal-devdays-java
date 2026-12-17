package io.temporal.devdays.essentials.nexus;

import io.nexusrpc.handler.OperationHandler;
import io.nexusrpc.handler.OperationImpl;
import io.nexusrpc.handler.ServiceImpl;
import io.temporal.client.WorkflowOptions;
import io.temporal.nexus.Nexus;
import io.temporal.nexus.WorkflowRunOperation;

// slide: 27-nexus.md "The kitchen: a handler"
@ServiceImpl(service = ComplianceNexusService.class)
public class ComplianceNexusServiceImpl {
    @OperationImpl
    public OperationHandler<ComplianceRequest, ComplianceResult> checkCompliance() {
        return WorkflowRunOperation.fromWorkflowMethod((context, details, input) ->
                Nexus.getOperationContext().getWorkflowClient().newWorkflowStub(
                        ComplianceWorkflow.class,
                        WorkflowOptions.newBuilder()
                                .setWorkflowId("compliance-" + details.getRequestId())
                                .build())
                        ::run);
    }
}
// end slide
