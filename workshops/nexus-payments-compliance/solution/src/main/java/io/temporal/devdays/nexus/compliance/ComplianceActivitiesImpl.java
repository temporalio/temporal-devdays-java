package io.temporal.devdays.nexus.compliance;

import io.temporal.devdays.nexus.shared.ComplianceRequest;
import io.temporal.devdays.nexus.shared.ComplianceResult;
import io.temporal.devdays.nexus.support.LabConditions;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class ComplianceActivitiesImpl implements ComplianceActivities {
    private static final Logger log = LoggerFactory.getLogger(ComplianceActivitiesImpl.class);
    private final ComplianceChecker checker = new ComplianceChecker();

    @Override
    public ComplianceResult checkCompliance(ComplianceRequest request) {
        LabConditions.maybeFail("compliance");
        ComplianceResult result = checker.check(request);
        log.info("Compliance checked {}: {} risk, {}", request.transactionId(), result.riskLevel(),
                result.approved() ? "approved" : "declined");
        return result;
    }
}
