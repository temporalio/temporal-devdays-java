package io.temporal.devdays.essentials.queries;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import io.temporal.client.WorkflowClient;
import io.temporal.client.WorkflowOptions;
import io.temporal.client.WorkflowQueryException;
import io.temporal.devdays.essentials.queries.QueryLimits.ChildImpl;
import io.temporal.devdays.essentials.queries.QueryLimits.Limits;
import io.temporal.devdays.essentials.queries.QueryLimits.LimitsImpl;
import io.temporal.testing.TestWorkflowEnvironment;
import io.temporal.worker.Worker;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

/**
 * Runs the Workflow from LoanWorkflow.java and LoanWorkflowImpl.java (10-queries.md), and the
 * Queries in QueryLimits.java behind the "What a Query can't do" slide.
 */
class QueriesTest {
  private TestWorkflowEnvironment env;

  @BeforeEach
  void setUp() {
    env = TestWorkflowEnvironment.newInstance();
    Worker worker = env.newWorker("loans");
    worker.registerWorkflowImplementationTypes(
        LoanWorkflowImpl.class, LimitsImpl.class, ChildImpl.class);
    worker.registerActivitiesImplementations((QueryLimits.Credit) applicant -> 700);
    env.start();
  }

  @AfterEach
  void tearDown() {
    env.close();
  }

  @Test
  void aQueryReadsWorkflowStateAndAddsNothingToEventHistory() {
    WorkflowClient client = env.getWorkflowClient();
    LoanWorkflow loan =
        client.newWorkflowStub(
            LoanWorkflow.class,
            WorkflowOptions.newBuilder().setTaskQueue("loans").setWorkflowId("loan-1").build());
    assertEquals(
        new LoanResult("loan-1", "approved"),
        loan.process(new Loan("loan-1")),
        "LoanWorkflowImpl.java: process should return the approved loan");
    int before = client.fetchHistory("loan-1").getEvents().size();

    // Queries still answer after the Workflow has completed.
    for (int i = 0; i < 5; i++) {
      assertEquals(
          "approved",
          loan.getLoanStatus(),
          "LoanWorkflowImpl.java: getLoanStatus should return the current status field");
    }

    assertEquals(
        before,
        client.fetchHistory("loan-1").getEvents().size(),
        "10-queries.md: a Query is not an Event, so querying should not grow Event History");
  }

  @Test
  void theSdkRefusesWhatAQueryCannotDoButLetsAFieldChangeThrough() {
    WorkflowClient client = env.getWorkflowClient();
    Limits limits =
        client.newWorkflowStub(
            Limits.class,
            WorkflowOptions.newBuilder().setTaskQueue("loans").setWorkflowId("limits-1").build());
    WorkflowClient.start(limits::run);

    assertRefused(
        () -> limits.callActivity(), "ReadOnlyException", "calling an Activity from a Query");
    assertRefused(() -> limits.sleep(), "ReadOnlyException", "Workflow.sleep in a Query");
    assertRefused(
        () -> limits.startChild(), "non workflow", "starting a Child Workflow from a Query");

    int before = client.fetchHistory("limits-1").getEvents().size();
    assertEquals(
        1,
        limits.bumpCounter(),
        "10-queries.md (What a Query can't do): the SDK does not stop a Query changing a field");
    assertEquals(
        before,
        client.fetchHistory("limits-1").getEvents().size(),
        "10-queries.md (What a Query can't do): a Query's field change is not recorded anywhere");
    limits.finish();
  }

  private static void assertRefused(Runnable query, String reason, String what) {
    WorkflowQueryException e = assertThrows(WorkflowQueryException.class, query::run);
    String chain = String.valueOf(e.getCause());
    assertTrue(
        chain.contains(reason),
        "10-queries.md (What a Query can't do): the SDK should refuse "
            + what
            + " and fail only that Query, got "
            + chain);
  }
}
