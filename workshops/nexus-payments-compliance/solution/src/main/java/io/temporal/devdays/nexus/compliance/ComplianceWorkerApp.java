package io.temporal.devdays.nexus.compliance;

import io.temporal.client.WorkflowClient;
import io.temporal.client.WorkflowClientOptions;
import io.temporal.devdays.nexus.Shared;
import io.temporal.serviceclient.WorkflowServiceStubs;
import io.temporal.worker.Worker;
import io.temporal.worker.WorkerFactory;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** Compliance's Worker, in Compliance's own Namespace. */
public class ComplianceWorkerApp {
    private static final Logger log = LoggerFactory.getLogger(ComplianceWorkerApp.class);

    public static void main(String[] args) {
        WorkflowClient client = WorkflowClient.newInstance(
                WorkflowServiceStubs.newLocalServiceStubs(),
                WorkflowClientOptions.newBuilder().setNamespace(Shared.COMPLIANCE_NAMESPACE).build());
        WorkerFactory factory = WorkerFactory.newInstance(client);
        registerOn(factory.newWorker(Shared.COMPLIANCE_TASK_QUEUE));
        factory.start();
        log.info("Compliance Worker polling {} in {}", Shared.COMPLIANCE_TASK_QUEUE, Shared.COMPLIANCE_NAMESPACE);
    }

    /** Everything the Compliance Worker runs. */
    public static void registerOn(Worker worker) {
        worker.registerWorkflowImplementationTypes(
                ComplianceWorkflowImpl.class);
        worker.registerActivitiesImplementations(
                new ComplianceActivitiesImpl());
        // TODO 3 start: answer Nexus calls on this Worker
        worker.registerNexusServiceImplementation(
                new ComplianceNexusServiceImpl());
        // TODO 3 end
    }
}
