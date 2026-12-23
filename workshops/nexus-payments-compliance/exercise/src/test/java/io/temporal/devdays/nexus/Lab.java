package io.temporal.devdays.nexus;

import io.temporal.api.enums.v1.EventType;
import io.temporal.client.WorkflowClient;
import io.temporal.client.WorkflowOptions;
import io.temporal.devdays.nexus.payments.PaymentProcessingWorkflow;
import io.temporal.devdays.nexus.shared.PaymentRequest;
import io.temporal.devdays.nexus.shared.PaymentResult;
import io.temporal.testing.TestWorkflowEnvironment;
import io.temporal.worker.Worker;
import java.util.UUID;

/**
 * One in-memory Temporal service with both teams' Task Queues and the
 * compliance-endpoint Nexus Endpoint pointing at Compliance's Task Queue.
 * Tests register what they need on {@link #payments} and {@link #compliance},
 * then call {@link #start()}.
 */
final class Lab implements AutoCloseable {
    static final PaymentRequest TXN_A = new PaymentRequest("TXN-A", 250.00, "US", "US", "ACC-001", "ACC-002");
    static final PaymentRequest TXN_C = new PaymentRequest("TXN-C", 75_000.00, "US", "US", "ACC-005", "ACC-006");
    static final PaymentRequest TXN_D = new PaymentRequest("TXN-D", 0.00, "US", "US", "ACC-007", null);

    final TestWorkflowEnvironment env = TestWorkflowEnvironment.newInstance();
    final Worker payments = env.newWorker(Shared.PAYMENTS_TASK_QUEUE);
    final Worker compliance = env.newWorker(Shared.COMPLIANCE_TASK_QUEUE);

    Lab() {
        env.createNexusEndpoint(Shared.COMPLIANCE_ENDPOINT, Shared.COMPLIANCE_TASK_QUEUE);
    }

    Lab start() {
        env.start();
        return this;
    }

    WorkflowClient client() {
        return env.getWorkflowClient();
    }

    /** The Workflow Id of the last {@link #pay} call, to read its Event History. */
    String lastWorkflowId;

    PaymentResult pay(PaymentRequest request) {
        lastWorkflowId = "payment-" + request.transactionId() + "-" + UUID.randomUUID();
        return client().newWorkflowStub(
                        PaymentProcessingWorkflow.class,
                        WorkflowOptions.newBuilder()
                                .setTaskQueue(Shared.PAYMENTS_TASK_QUEUE)
                                .setWorkflowId(lastWorkflowId)
                                .build())
                .processPayment(request);
    }

    boolean lastHistoryHas(EventType type) {
        return client().fetchHistory(lastWorkflowId).getEvents().stream()
                .anyMatch(e -> e.getEventType() == type);
    }

    <T> T newStub(Class<T> workflow, String taskQueue) {
        return client().newWorkflowStub(workflow, WorkflowOptions.newBuilder()
                .setTaskQueue(taskQueue)
                .setWorkflowId(workflow.getSimpleName() + "-" + UUID.randomUUID())
                .build());
    }

    @Override
    public void close() {
        env.close();
    }
}
