package io.temporal.devdays.essentials.idempotency;

import io.temporal.activity.ActivityOptions;
import io.temporal.common.RetryOptions;
import io.temporal.devdays.essentials.saga.Order;
import io.temporal.workflow.Workflow;
import java.time.Duration;

/** Not on a slide: one charge, retried after the gateway has already charged the card. */
public class ChargeWorkflowImpl implements ChargeWorkflow {
  private final ChargeActivities activities =
      Workflow.newActivityStub(
          ChargeActivities.class,
          ActivityOptions.newBuilder()
              .setStartToCloseTimeout(Duration.ofSeconds(10))
              .setRetryOptions(
                  RetryOptions.newBuilder().setInitialInterval(Duration.ofSeconds(1)).build())
              .build());

  @Override
  public String charge(Order order) {
    return activities.chargePayment(order);
  }
}
