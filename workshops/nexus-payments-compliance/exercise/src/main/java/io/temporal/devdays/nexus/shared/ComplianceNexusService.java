package io.temporal.devdays.nexus.shared;

import io.nexusrpc.Operation;
import io.nexusrpc.Service;

/**
 * The contract between the two teams: the menu Compliance offers. Payments
 * depends on this interface and the records beside it, never on Compliance's
 * code.
 */
// TODO 1 start: make this interface a Nexus Service, and checkCompliance one of its Operations
public interface ComplianceNexusService {
    ComplianceResult checkCompliance(ComplianceRequest request);
}
// TODO 1 end
