package io.temporal.devdays.nexus.payments;

import io.temporal.activity.ActivityInterface;
import io.temporal.devdays.nexus.shared.PaymentRequest;

@ActivityInterface
public interface PaymentActivities {
    boolean validatePayment(PaymentRequest request);

    String executePayment(PaymentRequest request);
}
