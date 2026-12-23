package io.temporal.devdays.essentials.nexus;

import io.temporal.workflow.WorkflowInterface;
import io.temporal.workflow.WorkflowMethod;

/** The orders team's Workflow: the caller. */
@WorkflowInterface
public interface OrderWorkflow {
  @WorkflowMethod
  String placeOrder(String orderId);
}
