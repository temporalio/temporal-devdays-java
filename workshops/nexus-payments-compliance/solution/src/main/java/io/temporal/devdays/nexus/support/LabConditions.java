package io.temporal.devdays.nexus.support;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.concurrent.ThreadLocalRandom;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Lab plumbing, not Temporal code: lets the Control Panel's failure-rate slider
 * make an Activity fail. The panel writes {"compliance": 80} to
 * .panel/conditions.json; with no file, nothing ever fails.
 */
public final class LabConditions {
    private static final Path FILE = Path.of(
            System.getenv().getOrDefault("LAB_PANEL_DIR", "/root/workshop/.panel"), "conditions.json");

    private LabConditions() {}

    /** Throws, as an outage would, for the given share of calls. */
    public static void maybeFail(String condition) {
        int percent = failureRate(condition);
        if (percent > 0 && ThreadLocalRandom.current().nextInt(100) < percent) {
            throw new IllegalStateException(
                    "Simulated outage: the Control Panel's " + condition + " failure rate is " + percent + "%");
        }
    }

    static int failureRate(String condition) {
        try {
            String json = Files.readString(FILE);
            Matcher m = Pattern.compile("\"" + Pattern.quote(condition) + "\"\\s*:\\s*(\\d+)").matcher(json);
            return m.find() ? Math.min(100, Integer.parseInt(m.group(1))) : 0;
        } catch (IOException | RuntimeException e) {
            return 0;
        }
    }
}
