package io.temporal.devdays.nexus.shared;

/**
 * What a payment ended as: COMPLETED, DECLINED (Compliance said no) or REJECTED
 * (it failed validation, so Compliance was never asked).
 */
public record PaymentResult(
        String transactionId,
        String status,
        String riskLevel,
        String explanation,
        String confirmation) {}
