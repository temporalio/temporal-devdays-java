package io.temporal.devdays.essentials.idempotency;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.temporal.client.WorkflowClient;
import io.temporal.client.WorkflowOptions;
import io.temporal.devdays.essentials.saga.Order;
import io.temporal.testing.TestWorkflowEnvironment;
import io.temporal.worker.Worker;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

/** The idempotency key slide in 17-saga-07-related.md: both keys, retried and re-run. */
class IdempotencyTest {
  private static final String TASK_QUEUE = "charges";

  private TestWorkflowEnvironment env;
  private WorkflowClient client;
  private final PaymentGateway gateway = new PaymentGateway();

  @BeforeEach
  void setUp() {
    env = TestWorkflowEnvironment.newInstance();
    client = env.getWorkflowClient();
  }

  @AfterEach
  void tearDown() {
    env.close();
  }

  private void start(ChargeActivities activities) {
    Worker worker = env.newWorker(TASK_QUEUE);
    worker.registerWorkflowImplementationTypes(ChargeWorkflowImpl.class);
    worker.registerActivitiesImplementations(activities);
    env.start();
  }

  /** One run of the charge Workflow. The same Workflow ID again is a new run of the same order. */
  private void charge(Order order) {
    client
        .newWorkflowStub(
            ChargeWorkflow.class,
            WorkflowOptions.newBuilder()
                .setTaskQueue(TASK_QUEUE)
                .setWorkflowId("charge-" + order.orderId())
                .build())
        .charge(order);
  }

  @Test
  void theOrderIdKeyIsTheSameOnTheRetrySoTheCardIsChargedOnce() {
    gateway.failOnceAfterCharge();
    start(new NaturalKeyChargeActivities(gateway));
    charge(Order.widget("ORD-1"));

    assertEquals(2, gateway.requests.size(), "the gateway should see the charge and its retry");
    assertEquals(
        gateway.requests.get(0),
        gateway.requests.get(1),
        "NaturalKeyChargeActivities.chargePayment: the retry should send the same key");
    assertEquals(1, gateway.charges.size(), "the card should be charged exactly once");
  }

  @Test
  void theRunIdKeyIsTheSameOnTheRetrySoTheCardIsChargedOnce() {
    gateway.failOnceAfterCharge();
    start(new RunKeyChargeActivities(gateway));
    charge(Order.widget("ORD-2"));

    assertEquals(2, gateway.requests.size(), "the gateway should see the charge and its retry");
    assertEquals(
        gateway.requests.get(0),
        gateway.requests.get(1),
        "RunKeyChargeActivities.chargePayment: the retry should send the same key");
    assertEquals(1, gateway.charges.size(), "the card should be charged exactly once");
  }

  @Test
  void aNewRunOfTheSameOrderKeepsTheOrderIdKey() {
    start(new NaturalKeyChargeActivities(gateway));
    charge(Order.widget("ORD-3"));
    charge(Order.widget("ORD-3"));

    assertEquals(
        1,
        gateway.charges.size(),
        "NaturalKeyChargeActivities.chargePayment: a second run of the same order should send"
            + " the same key, so the gateway charges once");
  }

  @Test
  void aNewRunOfTheSameOrderGetsANewRunIdKey() {
    start(new RunKeyChargeActivities(gateway));
    charge(Order.widget("ORD-4"));
    charge(Order.widget("ORD-4"));

    assertEquals(
        2,
        gateway.charges.size(),
        "RunKeyChargeActivities.chargePayment: a second run has a new run ID, so a new key, so the"
            + " gateway charges again. A reset re-runs the charge the same way");
  }
}
