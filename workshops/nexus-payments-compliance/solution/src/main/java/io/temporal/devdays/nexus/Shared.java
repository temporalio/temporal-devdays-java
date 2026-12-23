package io.temporal.devdays.nexus;

/** Names both teams agree on. Each team owns its own Namespace and Task Queue. */
public final class Shared {
    public static final String PAYMENTS_NAMESPACE = "payments-namespace";
    public static final String PAYMENTS_TASK_QUEUE = "payments-processing";

    public static final String COMPLIANCE_NAMESPACE = "compliance-namespace";
    public static final String COMPLIANCE_TASK_QUEUE = "compliance-risk";

    /** The Nexus Endpoint you create with the CLI in Challenge 5. A name, not an address. */
    public static final String COMPLIANCE_ENDPOINT = "compliance-endpoint";
    /** The Nexus Service's name: the interface name of ComplianceNexusService. */
    public static final String COMPLIANCE_SERVICE = "ComplianceNexusService";

    private Shared() {}
}
