package io.temporal.devdays.essentials.queries;

import io.temporal.activity.ActivityInterface;
import io.temporal.activity.ActivityOptions;
import io.temporal.workflow.QueryMethod;
import io.temporal.workflow.SignalMethod;
import io.temporal.workflow.Workflow;
import io.temporal.workflow.WorkflowInterface;
import io.temporal.workflow.WorkflowMethod;
import java.time.Duration;

/**
 * Not on a slide: each Query here tries one thing from the "What a Query can't do" slide in
 * 10-queries.md, so the test can show which ones the SDK refuses and which it lets through.
 */
public final class QueryLimits {
  private QueryLimits() {}

  @ActivityInterface
  public interface Credit {
    int score(String applicant);
  }

  @WorkflowInterface
  public interface Child {
    @WorkflowMethod
    String run();
  }

  public static class ChildImpl implements Child {
    @Override
    public String run() {
      return "done";
    }
  }

  @WorkflowInterface
  public interface Limits {
    @WorkflowMethod
    int run();

    @SignalMethod
    void finish();

    // Can't: the SDK refuses each of these and fails the Query.
    @QueryMethod
    int callActivity();

    @QueryMethod
    int sleep();

    @QueryMethod
    String startChild();

    // Shouldn't: the SDK lets this through, and nothing records it.
    @QueryMethod
    int bumpCounter();
  }

  public static class LimitsImpl implements Limits {
    private final Credit credit =
        Workflow.newActivityStub(
            Credit.class,
            ActivityOptions.newBuilder().setStartToCloseTimeout(Duration.ofSeconds(5)).build());

    private boolean finished;
    private int counter;

    @Override
    public int run() {
      Workflow.await(() -> finished);
      return counter;
    }

    @Override
    public void finish() {
      finished = true;
    }

    @Override
    public int callActivity() {
      return credit.score("applicant");
    }

    @Override
    public int sleep() {
      Workflow.sleep(Duration.ofSeconds(1));
      return counter;
    }

    @Override
    public String startChild() {
      return Workflow.newChildWorkflowStub(Child.class).run();
    }

    @Override
    public int bumpCounter() {
      return ++counter;
    }
  }
}
