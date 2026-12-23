package io.temporal.devdays.nexus.shared;

/** A payment to make. A missing account or an amount of zero or less fails validation. */
public record PaymentRequest(
        String transactionId,
        double amount,
        String fromCountry,
        String toCountry,
        String fromAccount,
        String toAccount) {}
