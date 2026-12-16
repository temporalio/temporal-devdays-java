package io.temporal.devdays.nexus.payments;

import io.temporal.client.WorkflowClient;
import io.temporal.client.WorkflowClientOptions;
import io.temporal.devdays.nexus.Shared;
import io.temporal.devdays.nexus.compliance.ComplianceActivitiesImpl;
import io.temporal.serviceclient.WorkflowServiceStubs;
import io.temporal.worker.Worker;
import io.temporal.worker.WorkerFactory;
import io.temporal.worker.WorkflowImplementationOptions;
import io.temporal.workflow.NexusServiceOptions;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** Payments' Worker, in Payments' own Namespace. */
public class PaymentsWorkerApp {
    private static final Logger log = LoggerFactory.getLogger(PaymentsWorkerApp.class);

    public static void main(String[] args) {
        WorkflowClient client = WorkflowClient.newInstance(
                WorkflowServiceStubs.newLocalServiceStubs(),
                WorkflowClientOptions.newBuilder().setNamespace(Shared.PAYMENTS_NAMESPACE).build());
        WorkerFactory factory = WorkerFactory.newInstance(client);
        registerOn(factory.newWorker(Shared.PAYMENTS_TASK_QUEUE));
        factory.start();
        log.info("Payments Worker polling {} in {}", Shared.PAYMENTS_TASK_QUEUE, Shared.PAYMENTS_NAMESPACE);
    }

    /** Everything the Payments Worker runs. */
    public static void registerOn(Worker worker) {
        worker.registerWorkflowImplementationTypes(workflowOptions(), PaymentProcessingWorkflowImpl.class);
        worker.registerActivitiesImplementations(new PaymentActivitiesImpl());
        // TODO 6 start: Compliance's code should not run in the Payments Worker
        // TODO 6 end
    }

    /** Options for the Payments Workflow: which Nexus Endpoint serves which Nexus Service. */
    public static WorkflowImplementationOptions workflowOptions() {
        // TODO 4 start: tell Payments which Nexus Endpoint serves ComplianceNexusService
        return WorkflowImplementationOptions.newBuilder()
                .setNexusServiceOptions(Map.of(
                        Shared.COMPLIANCE_SERVICE,
                        NexusServiceOptions.newBuilder().setEndpoint(Shared.COMPLIANCE_ENDPOINT).build()))
                .build();
        // TODO 4 end
    }
}
