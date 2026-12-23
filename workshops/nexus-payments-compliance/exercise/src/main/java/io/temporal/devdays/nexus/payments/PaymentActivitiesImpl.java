package io.temporal.devdays.nexus.payments;

import io.temporal.devdays.nexus.shared.PaymentRequest;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class PaymentActivitiesImpl implements PaymentActivities {
    private static final Logger log = LoggerFactory.getLogger(PaymentActivitiesImpl.class);
    private final PaymentGateway gateway = new PaymentGateway();

    @Override
    public boolean validatePayment(PaymentRequest request) {
        boolean valid = gateway.isValid(request);
        log.info("Validated {}: {}", request.transactionId(), valid ? "valid" : "rejected");
        return valid;
    }

    @Override
    public String executePayment(PaymentRequest request) {
        String confirmation = gateway.execute(request);
        log.info("Paid {}: {}", request.transactionId(), confirmation);
        return confirmation;
    }
}
