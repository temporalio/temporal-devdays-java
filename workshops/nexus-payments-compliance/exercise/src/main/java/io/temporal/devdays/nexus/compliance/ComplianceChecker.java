package io.temporal.devdays.nexus.compliance;

import io.temporal.devdays.nexus.shared.ComplianceRequest;
import io.temporal.devdays.nexus.shared.ComplianceResult;
import java.util.Set;

/** Compliance's business rules. Plain Java: no Temporal here. */
public class ComplianceChecker {
    private static final Set<String> SANCTIONED = Set.of("North Korea", "Iran", "Cuba", "Syria");

    public ComplianceResult check(ComplianceRequest request) {
        if (SANCTIONED.contains(request.fromCountry()) || SANCTIONED.contains(request.toCountry())) {
            return new ComplianceResult(request.transactionId(), false, "HIGH",
                    "A sanctioned country is involved. Blocked.");
        }
        if (request.amount() > 50_000) {
            return new ComplianceResult(request.transactionId(), false, "HIGH",
                    "Over the $50,000 limit. Needs enhanced due diligence.");
        }
        return new ComplianceResult(request.transactionId(), true, "LOW", "No concerns.");
    }
}
