package io.temporal.devdays.nexus.payments;

import io.temporal.devdays.nexus.shared.PaymentRequest;
import io.temporal.devdays.nexus.shared.PaymentResult;
import io.temporal.workflow.WorkflowInterface;
import io.temporal.workflow.WorkflowMethod;

@WorkflowInterface
public interface PaymentProcessingWorkflow {
    @WorkflowMethod
    PaymentResult processPayment(PaymentRequest request);
}
