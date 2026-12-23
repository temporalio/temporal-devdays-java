package io.temporal.devdays.essentials.nexus;

import io.nexusrpc.Operation;
import io.nexusrpc.Service;

// slide: 27-nexus.md "The menu: a Nexus Service"
@Service
public interface ComplianceNexusService {
    @Operation
    ComplianceResult checkCompliance(ComplianceRequest request);
}
// end slide
