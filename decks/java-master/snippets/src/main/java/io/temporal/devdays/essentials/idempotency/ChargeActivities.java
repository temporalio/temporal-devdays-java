package io.temporal.devdays.essentials.idempotency;

import io.temporal.activity.ActivityInterface;
import io.temporal.devdays.essentials.saga.Order;

/** The order's charge, implemented twice: once per way to build its idempotency key. */
@ActivityInterface
public interface ChargeActivities {
  String chargePayment(Order order);
}
