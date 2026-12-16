package io.temporal.devdays.nexus.payments;

import io.temporal.client.WorkflowClient;
import io.temporal.client.WorkflowClientOptions;
import io.temporal.client.WorkflowOptions;
import io.temporal.devdays.nexus.Shared;
import io.temporal.devdays.nexus.shared.PaymentRequest;
import io.temporal.serviceclient.WorkflowServiceStubs;
import java.util.List;
import java.util.concurrent.ThreadLocalRandom;

/**
 * Sends three payments and exits without waiting. Watch them in the Temporal UI.
 * TXN-A is routine, TXN-C is too large for Compliance, TXN-D fails validation
 * and never needs Compliance at all.
 */
public class Starter {
    static final List<PaymentRequest> PAYMENTS = List.of(
            new PaymentRequest("TXN-A", 250.00, "US", "US", "ACC-001", "ACC-002"),
            new PaymentRequest("TXN-C", 75_000.00, "US", "US", "ACC-005", "ACC-006"),
            new PaymentRequest("TXN-D", 0.00, "US", "US", "ACC-007", null));

    public static void main(String[] args) {
        WorkflowServiceStubs service = WorkflowServiceStubs.newLocalServiceStubs();
        WorkflowClient client = WorkflowClient.newInstance(
                service, WorkflowClientOptions.newBuilder().setNamespace(Shared.PAYMENTS_NAMESPACE).build());
        String batch = Integer.toString(ThreadLocalRandom.current().nextInt(0x1000, 0x10000), 16);
        for (PaymentRequest payment : PAYMENTS) {
            String workflowId = "payment-" + payment.transactionId() + "-" + batch;
            PaymentProcessingWorkflow workflow = client.newWorkflowStub(
                    PaymentProcessingWorkflow.class,
                    WorkflowOptions.newBuilder()
                            .setTaskQueue(Shared.PAYMENTS_TASK_QUEUE)
                            .setWorkflowId(workflowId)
                            .build());
            WorkflowClient.start(workflow::processPayment, payment);
            System.out.println("Sent " + workflowId);
        }
        service.shutdown();
        System.exit(0);
    }
}
