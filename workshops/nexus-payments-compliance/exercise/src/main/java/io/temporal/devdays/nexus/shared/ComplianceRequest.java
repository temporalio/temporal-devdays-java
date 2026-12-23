package io.temporal.devdays.nexus.shared;

/** What Compliance needs to know about a payment. */
public record ComplianceRequest(String transactionId, double amount, String fromCountry, String toCountry) {}
