package io.temporal.devdays.essentials.idempotency;

import io.temporal.activity.Activity;
import io.temporal.activity.ActivityInfo;
import io.temporal.devdays.essentials.saga.Order;

/** The charge keyed by the Workflow run and the Activity, for data with no ID of its own. */
public class RunKeyChargeActivities implements ChargeActivities {
  private final PaymentGateway payments;

  public RunKeyChargeActivities(PaymentGateway payments) {
    this.payments = payments;
  }

  // slide: 17-saga-07-related.md "Fallback: run ID + Activity ID"
  @Override
  public String chargePayment(Order order) {
    ActivityInfo info = Activity.getExecutionContext().getInfo();
    String idempotencyKey = info.getWorkflowRunId() + "-" + info.getActivityId();
    return payments.charge(order, idempotencyKey);
  }
  // end slide
}
