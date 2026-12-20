package io.temporal.devdays.essentials.idempotency;

import io.temporal.devdays.essentials.saga.Order;

/** The charge keyed by the order ID, which never changes for this order. */
public class NaturalKeyChargeActivities implements ChargeActivities {
  private final PaymentGateway payments;

  public NaturalKeyChargeActivities(PaymentGateway payments) {
    this.payments = payments;
  }

  // slide: 17-saga-07-related.md "From the order ID"
  @Override
  public String chargePayment(Order order) {
    String idempotencyKey = "charge-" + order.orderId();
    return payments.charge(order, idempotencyKey);
  }
  // end slide
}
