package io.temporal.devdays.nexus.shared;

/** Compliance's answer: approved or not, a risk level (LOW or HIGH) and why. */
public record ComplianceResult(String transactionId, boolean approved, String riskLevel, String explanation) {}
