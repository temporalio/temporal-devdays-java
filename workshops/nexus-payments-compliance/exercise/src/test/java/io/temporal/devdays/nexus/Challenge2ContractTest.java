package io.temporal.devdays.nexus;

import static org.junit.jupiter.api.Assertions.assertTrue;

import io.nexusrpc.Operation;
import io.nexusrpc.Service;
import io.temporal.devdays.nexus.shared.ComplianceNexusService;
import io.temporal.devdays.nexus.shared.ComplianceRequest;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Challenge 2: the contract. One test per check, worded for the learner (ADR 0002). */
class Challenge2ContractTest {

    @Test
    @Tag("challenge2")
    void contractIsANexusService() {
        assertTrue(ComplianceNexusService.class.isAnnotationPresent(Service.class),
                "ComplianceNexusService.java: put @Service on the ComplianceNexusService interface (TODO 1)");
    }

    @Test
    @Tag("challenge2")
    void checkComplianceIsAnOperation() throws NoSuchMethodException {
        assertTrue(ComplianceNexusService.class
                        .getMethod("checkCompliance", ComplianceRequest.class)
                        .isAnnotationPresent(Operation.class),
                "ComplianceNexusService.java: put @Operation on the checkCompliance method (TODO 1)");
    }
}
