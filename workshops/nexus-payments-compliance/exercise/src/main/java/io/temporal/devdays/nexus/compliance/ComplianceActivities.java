package io.temporal.devdays.nexus.compliance;

import io.temporal.activity.ActivityInterface;
import io.temporal.devdays.nexus.shared.ComplianceRequest;
import io.temporal.devdays.nexus.shared.ComplianceResult;

@ActivityInterface
public interface ComplianceActivities {
    ComplianceResult checkCompliance(ComplianceRequest request);
}
