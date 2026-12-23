package io.temporal.devdays.essentials.nexus;

public class ShipmentWorkflowImpl implements ShipmentWorkflow {
  @Override
  public String ship(String orderId) {
    return "TRACK-" + orderId;
  }
}
