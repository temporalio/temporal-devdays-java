package io.temporal.devdays.essentials.nexus;

import io.temporal.workflow.NexusOperationOptions;
import io.temporal.workflow.NexusServiceOptions;
import io.temporal.workflow.Workflow;
import java.time.Duration;

// slide: 24b-nexus.md "The caller: a Nexus stub in a Workflow"
public class OrderWorkflowImpl implements OrderWorkflow {
  private final ShippingService shipping =
      Workflow.newNexusServiceStub(
          ShippingService.class,
          NexusServiceOptions.newBuilder()
              .setEndpoint("shipping-endpoint")
              .setOperationOptions(
                  NexusOperationOptions.newBuilder()
                      .setScheduleToCloseTimeout(Duration.ofMinutes(10))
                      .build())
              .build());

  @Override
  public String placeOrder(String orderId) {
    String price = shipping.quote(orderId);
    String tracking = shipping.ship(orderId);
    return price + ", " + tracking;
  }
}
// end slide
