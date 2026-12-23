package io.temporal.devdays.essentials.nexus;

import io.temporal.worker.Worker;
import io.temporal.worker.WorkerFactory;

/** The shipping team's Worker: it runs the Workflow and handles the Nexus Service. */
public final class ShippingWorker {
  public static final String TASK_QUEUE = "shipping";

  private ShippingWorker() {}

  public static Worker register(WorkerFactory factory) {
    // slide: 24b-nexus.md "Wiring it up"
    Worker worker = factory.newWorker("shipping");
    worker.registerWorkflowImplementationTypes(ShipmentWorkflowImpl.class);
    worker.registerNexusServiceImplementation(new ShippingServiceImpl());
    // end slide
    return worker;
  }
}
