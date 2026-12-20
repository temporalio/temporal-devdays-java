package io.temporal.devdays.essentials.idempotency;

import io.temporal.devdays.essentials.saga.Order;
import io.temporal.workflow.WorkflowInterface;
import io.temporal.workflow.WorkflowMethod;

@WorkflowInterface
public interface ChargeWorkflow {
  @WorkflowMethod
  String charge(Order order);
}
