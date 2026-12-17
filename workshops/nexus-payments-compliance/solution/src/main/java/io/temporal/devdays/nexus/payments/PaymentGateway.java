package io.temporal.devdays.nexus.payments;

import io.temporal.devdays.nexus.shared.PaymentRequest;

/** Payments' business logic. Plain Java: no Temporal here. */
public class PaymentGateway {

    public boolean isValid(PaymentRequest request) {
        return request.amount() > 0 && request.fromAccount() != null && request.toAccount() != null;
    }

    public String execute(PaymentRequest request) {
        try {
            Thread.sleep(300);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        return "CONF-" + request.transactionId() + "-" + System.currentTimeMillis() % 100_000;
    }
}
