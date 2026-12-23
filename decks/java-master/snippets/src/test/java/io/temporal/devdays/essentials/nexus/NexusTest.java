package io.temporal.devdays.essentials.nexus;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.temporal.api.enums.v1.EventType;
import io.temporal.api.enums.v1.WorkflowExecutionStatus;
import io.temporal.api.history.v1.HistoryEvent;
import io.temporal.client.WorkflowClient;
import io.temporal.client.WorkflowExecutionDescription;
import io.temporal.client.WorkflowOptions;
import io.temporal.testing.TestWorkflowEnvironment;
import java.util.List;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

/**
 * 24b-nexus.md: the orders team's Workflow calls the shipping team's Nexus Service through an
 * Endpoint. One sync Operation, one that starts a Workflow.
 */
class NexusTest {
  private static final String ORDERS_QUEUE = "orders";

  private TestWorkflowEnvironment env;
  private WorkflowClient client;

  @BeforeEach
  void setUp() {
    env = TestWorkflowEnvironment.newInstance();
    // The Endpoint the caller names. Against a real server, `temporal operator nexus endpoint
    // create` does this.
    env.createNexusEndpoint("shipping-endpoint", ShippingWorker.TASK_QUEUE);
    ShippingWorker.register(env.getWorkerFactory());
    env.newWorker(ORDERS_QUEUE).registerWorkflowImplementationTypes(OrderWorkflowImpl.class);
    env.start();
    client = env.getWorkflowClient();
  }

  @AfterEach
  void tearDown() {
    env.close();
  }

  @Test
  void theCallerGetsBothOperationResultsThroughTheEndpoint() {
    OrderWorkflow order =
        client.newWorkflowStub(
            OrderWorkflow.class,
            WorkflowOptions.newBuilder()
                .setTaskQueue(ORDERS_QUEUE)
                .setWorkflowId("order-o-1")
                .build());

    String result = order.placeOrder("o-1");

    assertEquals(
        "USD 12.50 for o-1, TRACK-o-1",
        result,
        "OrderWorkflowImpl.placeOrder: shipping.quote(...) and shipping.ship(...) should each"
            + " block until their Operation completes and return its result");
  }

  @Test
  void theAsyncOperationRunsAsTheHandlersOwnWorkflow() {
    client
        .newWorkflowStub(
            OrderWorkflow.class,
            WorkflowOptions.newBuilder()
                .setTaskQueue(ORDERS_QUEUE)
                .setWorkflowId("order-o-2")
                .build())
        .placeOrder("o-2");

    WorkflowExecutionDescription shipment =
        client.newUntypedWorkflowStub("shipment-o-2").describe();
    assertEquals(
        "ShipmentWorkflow",
        shipment.getWorkflowType(),
        "ShippingServiceImpl.ship: the Operation should start a ShipmentWorkflow");
    assertEquals(
        WorkflowExecutionStatus.WORKFLOW_EXECUTION_STATUS_COMPLETED,
        shipment.getStatus(),
        "ShippingServiceImpl.ship: 'shipment-o-2' should run to completion on the shipping"
            + " Worker");
    assertEquals(
        "shipping",
        shipment.getTaskQueue(),
        "ShippingServiceImpl.ship: with no Task Queue in its WorkflowOptions, the Workflow runs"
            + " on the handler Worker's Task Queue");

    List<HistoryEvent> events =
        client.fetchHistory("order-o-2").getHistory().getEventsList();
    assertEquals(
        2,
        count(events, EventType.EVENT_TYPE_NEXUS_OPERATION_SCHEDULED),
        "OrderWorkflowImpl.placeOrder: the caller's history should schedule two Operations");
    assertEquals(
        2,
        count(events, EventType.EVENT_TYPE_NEXUS_OPERATION_COMPLETED),
        "OrderWorkflowImpl.placeOrder: both Operations should complete in the caller's history");
    assertEquals(
        1,
        count(events, EventType.EVENT_TYPE_NEXUS_OPERATION_STARTED),
        "ShippingServiceImpl: only the async Operation, ship, records a Started event; quote"
            + " is sync and completes straight away");
  }

  private static long count(List<HistoryEvent> events, EventType type) {
    return events.stream().filter(e -> e.getEventType() == type).count();
  }
}
