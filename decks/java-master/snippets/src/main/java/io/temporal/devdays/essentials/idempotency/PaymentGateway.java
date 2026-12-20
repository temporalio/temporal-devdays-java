package io.temporal.devdays.essentials.idempotency;

import io.temporal.devdays.essentials.saga.Order;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * A stand-in payment gateway for the idempotency slide in 17-saga-07-related.md. It ignores a charge
 * whose idempotency key it has already seen, and can be told to fail once after charging: the
 * timeout-after-a-successful-write that makes a retry dangerous.
 */
public class PaymentGateway {
  /** Charges by idempotency key: what actually hit the card. */
  public final Map<String, Order> charges = new ConcurrentHashMap<>();

  /** Every request's idempotency key, in order, duplicates included. */
  public final List<String> requests = new CopyOnWriteArrayList<>();

  private final AtomicInteger failuresAfterCharge = new AtomicInteger();

  public void failOnceAfterCharge() {
    failuresAfterCharge.set(1);
  }

  public String charge(Order order, String idempotencyKey) {
    requests.add(idempotencyKey);
    charges.putIfAbsent(idempotencyKey, order);
    if (failuresAfterCharge.getAndUpdate(n -> Math.max(0, n - 1)) > 0) {
      throw new IllegalStateException("connection reset after charging");
    }
    return "ch_" + idempotencyKey;
  }
}
