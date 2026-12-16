package io.temporal.devdays.nexus.compliance;

import io.nexusrpc.handler.OperationHandler;
import io.nexusrpc.handler.OperationImpl;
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
    public OperationHandler<ComplianceRequest, ComplianceResult> checkCompliance() {
        // TODO 2 start: start ComplianceWorkflow and hand its result back to the caller
        throw new UnsupportedOperationException("TODO 2");
        // TODO 2 end
    }
}
