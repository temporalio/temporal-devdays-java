package io.temporal.devdays.nexus.compliance;

import io.nexusrpc.handler.OperationHandler;
import io.nexusrpc.handler.OperationImpl;
import io.nexusrpc.handler.OperationStartDetails;
import io.nexusrpc.handler.ServiceImpl;
import io.temporal.client.WorkflowOptions;
import io.temporal.devdays.nexus.shared.ComplianceNexusService;
import io.temporal.devdays.nexus.shared.ComplianceRequest;
import io.temporal.devdays.nexus.shared.ComplianceResult;
import io.temporal.nexus.Nexus;
import io.temporal.nexus.WorkflowRunOperation;

/**
 * The kitchen behind the menu: how Compliance serves checkCompliance. Each
 * call starts a ComplianceWorkflow in Compliance's own Namespace.
 */
@ServiceImpl(service = ComplianceNexusService.class)
public class ComplianceNexusServiceImpl {

    @OperationImpl
    public OperationHandler<ComplianceRequest, ComplianceResult>
            checkCompliance() {
        // TODO 2 start: start ComplianceWorkflow
        return WorkflowRunOperation.fromWorkflowMethod(
                (context, details, input) ->
                        newWorkflow(details, input)::run);
        // TODO 2 end
    }

    /** A stub for a new ComplianceWorkflow in Compliance's Namespace. */
    static ComplianceWorkflow newWorkflow(
            OperationStartDetails details, ComplianceRequest input) {
        String id = "compliance-" + input.transactionId()
                + "-" + details.getRequestId();
        return Nexus.getOperationContext().getWorkflowClient()
                .newWorkflowStub(ComplianceWorkflow.class,
                        WorkflowOptions.newBuilder().setWorkflowId(id).build());
    }
}
