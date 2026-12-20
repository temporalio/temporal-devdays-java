package io.temporal.devdays.essentials.saga;

import io.temporal.activity.ActivityOptions;
import io.temporal.common.RetryOptions;
import io.temporal.failure.ActivityFailure;
import io.temporal.workflow.Saga;
import io.temporal.workflow.Workflow;
import java.time.Duration;

/**
 * OrderFulfillmentWorkflowImpl with one mistake: the refund is registered after the charge instead
 * of before it. Backs the "register after" side of 17-saga-04-when-to-register.md, where a charge
 * that lands and then fails is never refunded.
 */
public class RegisterAfterWorkflowImpl implements OrderFulfillmentWorkflow {
  private final OrderActivities activities =
      Workflow.newActivityStub(
          OrderActivities.class,
          ActivityOptions.newBuilder()
              .setStartToCloseTimeout(Duration.ofSeconds(10))
              .setRetryOptions(
                  RetryOptions.newBuilder()
                      .setInitialInterval(Duration.ofMillis(100))
                      .setMaximumAttempts(2)
                      .build())
              .build());

  private final OrderActivities undos =
      Workflow.newActivityStub(
          OrderActivities.class,
          ActivityOptions.newBuilder().setStartToCloseTimeout(Duration.ofSeconds(10)).build());

  @Override
  public OrderResult fulfill(Order order) {
    Saga saga =
        new Saga(new Saga.Options.Builder().setContinueWithError(true).build());

    try {
      saga.addCompensation(undos::releaseInventoryIfReserved, order);
      activities.reserveInventory(order);

      // slide: 17-saga-04-when-to-register.md "Register after the step"
      activities.chargePayment(order);
      saga.addCompensation(undos::refundPaymentIfCharged, order);
      // end slide

      String trackingNumber = activities.dispatchCourier(order);
      return new OrderResult(order.orderId(), trackingNumber);
    } catch (ActivityFailure e) {
      saga.compensate();
      throw e;
    }
  }
}
