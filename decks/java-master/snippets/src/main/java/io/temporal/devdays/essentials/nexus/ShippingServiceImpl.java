package io.temporal.devdays.essentials.nexus;

import io.nexusrpc.handler.OperationHandler;
import io.nexusrpc.handler.OperationImpl;
import io.nexusrpc.handler.ServiceImpl;
import io.temporal.client.WorkflowOptions;
import io.temporal.nexus.Nexus;
import io.temporal.nexus.WorkflowRunOperation;

// slide: 24b-nexus.md "The handler: implementing the Service"
@ServiceImpl(service = ShippingService.class)
public class ShippingServiceImpl {
  @OperationImpl
  public OperationHandler<String, String> quote() {
    return OperationHandler.sync((ctx, details, orderId) -> "USD 12.50 for " + orderId);
  }

  @OperationImpl
  public OperationHandler<String, String> ship() {
    return WorkflowRunOperation.fromWorkflowMethod(
        (ctx, details, orderId) ->
            Nexus.getOperationContext()
                    .getWorkflowClient()
                    .newWorkflowStub(
                        ShipmentWorkflow.class,
                        WorkflowOptions.newBuilder().setWorkflowId("shipment-" + orderId).build())
                ::ship);
  }
}
// end slide
