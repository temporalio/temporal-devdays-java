package io.temporal.devdays.nexus.payments;

import io.temporal.activity.ActivityOptions;
import io.temporal.devdays.nexus.compliance.ComplianceActivities;
import io.temporal.devdays.nexus.compliance.ComplianceWorkflowImpl.ComplianceOptions;
import io.temporal.devdays.nexus.shared.ComplianceNexusService;
import io.temporal.devdays.nexus.shared.ComplianceRequest;
import io.temporal.devdays.nexus.shared.ComplianceResult;
import io.temporal.devdays.nexus.shared.PaymentRequest;
import io.temporal.devdays.nexus.shared.PaymentResult;
import io.temporal.workflow.Workflow;
import java.time.Duration;

/** Validate the payment, ask Compliance, then pay. */
public class PaymentProcessingWorkflowImpl implements PaymentProcessingWorkflow {
    private final PaymentActivities payments = Workflow.newActivityStub(
            PaymentActivities.class,
            ActivityOptions.newBuilder().setStartToCloseTimeout(Duration.ofSeconds(30)).build());

    // TODO 5 start: call Compliance through Nexus, not as a local Activity
    private final ComplianceActivities compliance =
            Workflow.newActivityStub(ComplianceActivities.class, ComplianceOptions.ACTIVITY_OPTIONS);
    // TODO 5 end

    @Override
    public PaymentResult processPayment(PaymentRequest request) {
        String id = request.transactionId();
        if (!payments.validatePayment(request)) {
            return new PaymentResult(id, "REJECTED", null, "Failed validation", null);
        }

        ComplianceResult check = compliance.checkCompliance(
                new ComplianceRequest(id, request.amount(), request.fromCountry(), request.toCountry()));
        if (!check.approved()) {
            return new PaymentResult(id, "DECLINED", check.riskLevel(), check.explanation(), null);
        }

        String confirmation = payments.executePayment(request);
        return new PaymentResult(id, "COMPLETED", check.riskLevel(), check.explanation(), confirmation);
    }
}
