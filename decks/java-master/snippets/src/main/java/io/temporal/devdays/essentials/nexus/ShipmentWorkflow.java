package io.temporal.devdays.essentials.nexus;

import io.temporal.workflow.WorkflowInterface;
import io.temporal.workflow.WorkflowMethod;

/** The shipping team's own Workflow, started by the ship Operation. */
@WorkflowInterface
public interface ShipmentWorkflow {
  @WorkflowMethod
  String ship(String orderId);
}
