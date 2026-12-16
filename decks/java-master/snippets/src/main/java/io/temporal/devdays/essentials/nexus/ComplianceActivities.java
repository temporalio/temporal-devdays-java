package io.temporal.devdays.essentials.nexus;

import io.temporal.activity.ActivityInterface;

@ActivityInterface
public interface ComplianceActivities {
    ComplianceResult checkCompliance(ComplianceRequest request);
}
