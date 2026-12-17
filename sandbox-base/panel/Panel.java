// ABOUTME: The lab's Control Panel: the Temporal UI with a dock of controls along the
// bottom, on one port. Starts and stops each Worker (through run-worker), sends the
// Track's sample Workflows, and sets the failure rate of a simulated outage.
//
//   java /opt/panel/Panel.java          (no build: the JDK runs the source file)
//
// Environment:
//   PANEL_PORT      port to serve on, default 8090
//   PANEL_DIR       state folder, default /root/workshop/.panel. Holds panel.json
//                   (written by the Track's setup scripts: which Workers, which
//                   conditions, what Send starts), conditions.json (written here,
//                   read by the Workshop's LabConditions) and logs/<worker>.log
//   PANEL_STATIC    the page's files, default: static/ beside this file
//   PANEL_UI        the Temporal UI, default http://127.0.0.1:8233. The dev server
//                   must run with --ui-public-path /ui, so the UI and the dock share
//                   one origin and Instruqt needs one port.
//
// Only the sandbox can reach this server, and it holds one learner, so nothing here
// is authenticated.

import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.io.RandomAccessFile;
import java.net.InetSocketAddress;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.TimeUnit;
import java.util.regex.Pattern;

public class Panel {
    static final int PORT = Integer.parseInt(env("PANEL_PORT", "8090"));
    static final Path DIR = Path.of(env("PANEL_DIR", "/root/workshop/.panel"));
    static final Path STATIC = Path.of(env("PANEL_STATIC", defaultStatic()));
    static final String UI = env("PANEL_UI", "http://127.0.0.1:8233").replaceAll("/+$", "");
    static final String START = "/__start";

    static final Map<String, Worker> workers = new ConcurrentHashMap<>();
    static final HttpClient http = HttpClient.newBuilder()
            .followRedirects(HttpClient.Redirect.NEVER)
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    public static void main(String[] args) throws IOException {
        Files.createDirectories(DIR.resolve("logs"));
        HttpServer server = HttpServer.create(new InetSocketAddress("0.0.0.0", PORT), 64);
        server.setExecutor(Executors.newVirtualThreadPerTaskExecutor());
        server.createContext("/", Panel::route);
        server.start();
        log("Control Panel on http://0.0.0.0:" + PORT + " (state in " + DIR + ", UI at " + UI + "/ui)");
    }

    // ------------------------------------------------------------------ routing

    static void route(HttpExchange ex) throws IOException {
        String path = ex.getRequestURI().getPath();
        String method = ex.getRequestMethod();
        try {
            if (path.equals("/ui") || path.startsWith("/ui/")) {
                proxy(ex);
            } else if (path.equals(START)) {
                send(ex, 200, "text/html; charset=utf-8", START_PAGE);
            } else if (path.equals("/api/state") && method.equals("GET")) {
                send(ex, 200, "application/json", Json.write(state()));
            } else if (path.startsWith("/api/workers/") && method.equals("POST")) {
                String[] p = path.split("/"); // "", api, workers, <id>, start|stop
                if (p.length != 5) {
                    send(ex, 404, "text/plain", "no such route");
                    return;
                }
                send(ex, 200, "application/json", Json.write(workerAction(p[3], p[4])));
            } else if (path.startsWith("/api/logs/") && method.equals("GET")) {
                send(ex, 200, "text/plain; charset=utf-8", tail(logFile(path.substring("/api/logs/".length())), 400));
            } else if (path.equals("/api/conditions") && method.equals("POST")) {
                Object body = Json.parse(new String(ex.getRequestBody().readAllBytes(), StandardCharsets.UTF_8));
                send(ex, 200, "application/json", Json.write(setConditions(asMap(body))));
            } else if (path.equals("/api/send") && method.equals("POST")) {
                send(ex, 200, "application/json", Json.write(sendSamples()));
            } else if (method.equals("GET")) {
                serveStatic(ex, path.equals("/") ? "index.html" : path.substring(1));
            } else {
                send(ex, 405, "text/plain", "method not allowed");
            }
        } catch (IllegalArgumentException e) {
            send(ex, 400, "application/json", Json.write(Map.of("error", e.getMessage())));
        } catch (Exception e) {
            log("error on " + method + " " + path + ": " + e);
            send(ex, 500, "application/json", Json.write(Map.of("error", String.valueOf(e.getMessage()))));
        } finally {
            ex.close();
        }
    }

    // ------------------------------------------------------------------ state

    /** The Track's panel.json, read fresh each time so a Challenge's setup can change it. */
    static Map<String, Object> config() {
        try {
            return asMap(Json.parse(Files.readString(DIR.resolve("panel.json"))));
        } catch (IOException e) {
            return Map.of();
        }
    }

    static Map<String, Object> state() {
        Map<String, Object> cfg = config();
        List<Object> ws = new ArrayList<>();
        for (Object o : list(cfg.get("workers"))) {
            Map<String, Object> w = asMap(o);
            String id = (String) w.get("id");
            Map<String, Object> out = new LinkedHashMap<>(w);
            out.put("state", workerState(id));
            ws.add(out);
        }
        Map<String, Object> conds = conditions();
        List<Object> cs = new ArrayList<>();
        for (Object o : list(cfg.get("conditions"))) {
            Map<String, Object> c = new LinkedHashMap<>(asMap(o));
            c.put("value", conds.getOrDefault((String) c.get("id"), 0));
            cs.add(c);
        }
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("title", cfg.getOrDefault("title", "Control Panel"));
        out.put("ui", cfg.getOrDefault("ui", "/ui/"));
        out.put("send", cfg.containsKey("send") ? asMap(cfg.get("send")).getOrDefault("label", "Send") : null);
        out.put("workers", ws);
        out.put("conditions", cs);
        out.put("temporal", temporalUp());
        return out;
    }

    static boolean temporalUp() {
        try {
            HttpResponse<Void> r = http.send(HttpRequest.newBuilder(URI.create(UI + "/ui/"))
                    .timeout(Duration.ofSeconds(2)).GET().build(), HttpResponse.BodyHandlers.discarding());
            return r.statusCode() < 500;
        } catch (Exception e) {
            return false;
        }
    }

    // ------------------------------------------------------------------ Workers

    record Worker(Process process, long startedAt, long logOffset) {}

    static Map<String, Object> workerConfig(String id) {
        for (Object o : list(config().get("workers"))) {
            Map<String, Object> w = asMap(o);
            if (id.equals(w.get("id"))) return w;
        }
        throw new IllegalArgumentException("no Worker '" + id + "' in panel.json");
    }

    /**
     * up: its JVM is running and has said it is polling. starting: the JVM is
     * compiling or connecting. crashed: run-worker is waiting for a save after the
     * Worker exited (a compile error or an exception). down: stopped.
     */
    static String workerState(String id) {
        Worker w = workers.get(id);
        if (w == null || !w.process().isAlive()) return "down";
        boolean child = w.process().children().anyMatch(ProcessHandle::isAlive);
        if (!child) {
            return System.currentTimeMillis() - w.startedAt() < 4000 ? "starting" : "crashed";
        }
        return readFrom(logFile(id), w.logOffset()).contains("polling") ? "up" : "starting";
    }

    static synchronized Map<String, Object> workerAction(String id, String action) throws IOException {
        Map<String, Object> cfg = workerConfig(id);
        switch (action) {
            case "start" -> startWorker(id, cfg);
            case "stop" -> stopWorker(id);
            case "restart" -> {
                stopWorker(id);
                startWorker(id, cfg);
            }
            default -> throw new IllegalArgumentException("unknown action " + action);
        }
        return Map.of("id", id, "state", workerState(id));
    }

    static void startWorker(String id, Map<String, Object> cfg) throws IOException {
        Worker existing = workers.get(id);
        if (existing != null && existing.process().isAlive()) return;
        String project = (String) config().getOrDefault("project", ".");
        Path logFile = logFile(id);
        Files.writeString(logFile, "\n── started from the Control Panel ──\n",
                java.nio.file.StandardOpenOption.CREATE, java.nio.file.StandardOpenOption.APPEND);
        long offset = Files.size(logFile);
        // "exec" runs a Maven execution through run-worker. "command" runs anything
        // else (a Worker in another SDK), in "dir"; it should restart on save too.
        List<String> command = cfg.containsKey("command")
                ? list(cfg.get("command")).stream().map(String::valueOf).toList()
                : List.of("run-worker", (String) cfg.get("exec"));
        String dir = (String) cfg.getOrDefault("dir", project);
        ProcessBuilder pb = new ProcessBuilder(command)
                .directory(Path.of(dir).toFile())
                .redirectErrorStream(true)
                .redirectOutput(ProcessBuilder.Redirect.appendTo(logFile.toFile()));
        workers.put(id, new Worker(pb.start(), System.currentTimeMillis(), offset));
        log("started Worker " + id);
    }

    /** Kills the Worker outright, as a crash would: no graceful shutdown. */
    static void stopWorker(String id) {
        Worker w = workers.remove(id);
        if (w == null) return;
        w.process().descendants().forEach(ProcessHandle::destroyForcibly);
        w.process().destroyForcibly();
        try {
            w.process().waitFor(5, TimeUnit.SECONDS);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        try {
            Files.writeString(logFile(id), "\n── stopped from the Control Panel ──\n",
                    java.nio.file.StandardOpenOption.CREATE, java.nio.file.StandardOpenOption.APPEND);
        } catch (IOException ignored) {
        }
        log("stopped Worker " + id);
    }

    static Path logFile(String id) {
        if (!id.matches("[a-z0-9-]+")) throw new IllegalArgumentException("bad Worker id");
        return DIR.resolve("logs").resolve(id + ".log");
    }

    // ------------------------------------------------------------------ conditions

    static Map<String, Object> conditions() {
        try {
            return asMap(Json.parse(Files.readString(DIR.resolve("conditions.json"))));
        } catch (Exception e) {
            return new LinkedHashMap<>();
        }
    }

    static synchronized Map<String, Object> setConditions(Map<String, Object> update) throws IOException {
        Map<String, Object> current = new LinkedHashMap<>(conditions());
        for (var e : update.entrySet()) {
            if (!(e.getValue() instanceof Number n)) throw new IllegalArgumentException(e.getKey() + " must be a number");
            current.put(e.getKey(), Math.max(0, Math.min(100, n.intValue())));
        }
        Path tmp = DIR.resolve("conditions.json.tmp");
        Files.writeString(tmp, Json.write(current));
        Files.move(tmp, DIR.resolve("conditions.json"), java.nio.file.StandardCopyOption.REPLACE_EXISTING,
                java.nio.file.StandardCopyOption.ATOMIC_MOVE);
        return current;
    }

    // ------------------------------------------------------------------ Send

    /** Starts each sample Workflow in panel.json's send block with the temporal CLI, which is quick. */
    static Map<String, Object> sendSamples() throws IOException, InterruptedException {
        Map<String, Object> s = asMap(config().get("send"));
        if (s.isEmpty()) throw new IllegalArgumentException("panel.json has no send block");
        String batch = Integer.toHexString(ThreadLocalRandom.current().nextInt(0x1000, 0x10000));
        List<Object> sent = new ArrayList<>();
        List<Object> failed = new ArrayList<>();
        for (Object o : list(s.get("items"))) {
            Map<String, Object> item = asMap(o);
            String id = s.getOrDefault("idPrefix", "") + (String) item.get("id") + "-" + batch;
            Process p = new ProcessBuilder("temporal", "workflow", "start",
                    "--address", env("TEMPORAL_ADDRESS", "127.0.0.1:7233"),
                    "--namespace", (String) s.get("namespace"),
                    "--task-queue", (String) s.get("taskQueue"),
                    "--type", (String) s.get("type"),
                    "--workflow-id", id,
                    "--input", Json.write(item.get("input")))
                    .redirectErrorStream(true).start();
            String out = new String(p.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
            if (p.waitFor() == 0) {
                sent.add(id);
            } else {
                failed.add(id + ": " + out.strip());
            }
        }
        return Map.of("sent", sent, "failed", failed);
    }

    // ------------------------------------------------------------------ the Temporal UI, frameable

    static final Set<String> HOP = Set.of("connection", "keep-alive", "proxy-authenticate",
            "proxy-authorization", "te", "trailer", "transfer-encoding", "upgrade", "host", "content-length",
            "expect");
    static final Pattern FRAME_ANCESTORS = Pattern.compile("\\s*frame-ancestors[^;]*;?", Pattern.CASE_INSENSITIVE);

    /**
     * Passes the request to the Temporal UI and the answer back, minus the headers that
     * stop a browser from showing the UI in a frame (X-Frame-Options, CSP frame-ancestors).
     */
    static void proxy(HttpExchange ex) throws IOException {
        String target = UI + ex.getRequestURI().getRawPath()
                + (ex.getRequestURI().getRawQuery() == null ? "" : "?" + ex.getRequestURI().getRawQuery());
        HttpRequest.Builder rb = HttpRequest.newBuilder(URI.create(target)).timeout(Duration.ofMinutes(5));
        for (var h : ex.getRequestHeaders().entrySet()) {
            String name = h.getKey().toLowerCase(Locale.ROOT);
            if (HOP.contains(name)) continue;
            for (String v : h.getValue()) {
                // The UI checks that a write comes from its own origin.
                rb.header(h.getKey(), name.equals("origin") ? UI : v);
            }
        }
        String method = ex.getRequestMethod();
        byte[] body = ex.getRequestBody().readAllBytes();
        rb.method(method, body.length == 0 ? HttpRequest.BodyPublishers.noBody()
                : HttpRequest.BodyPublishers.ofByteArray(body));
        HttpResponse<InputStream> r;
        try {
            r = http.send(rb.build(), HttpResponse.BodyHandlers.ofInputStream());
        } catch (IOException | InterruptedException e) {
            send(ex, 502, "text/plain; charset=utf-8",
                    "The Temporal UI isn't answering yet. The dev server may still be starting: reload in a moment.");
            return;
        }
        for (var h : r.headers().map().entrySet()) {
            String name = h.getKey().toLowerCase(Locale.ROOT);
            if (HOP.contains(name) || name.equals("x-frame-options") || name.startsWith(":")) continue;
            for (String v : h.getValue()) {
                if (name.equals("content-security-policy")) {
                    v = FRAME_ANCESTORS.matcher(v).replaceAll("").strip();
                    if (v.isEmpty()) continue;
                }
                if (name.equals("location") && v.startsWith(UI)) v = v.substring(UI.length());
                ex.getResponseHeaders().add(h.getKey(), v);
            }
        }
        long length = r.headers().firstValueAsLong("content-length").orElse(-1);
        boolean noBody = method.equals("HEAD") || r.statusCode() == 204 || r.statusCode() == 304;
        ex.sendResponseHeaders(r.statusCode(), noBody ? -1 : (length >= 0 ? (length == 0 ? -1 : length) : 0));
        try (InputStream in = r.body(); OutputStream out = ex.getResponseBody()) {
            if (noBody) return;
            byte[] buf = new byte[16384];
            int n;
            while ((n = in.read(buf)) > 0) {
                out.write(buf, 0, n);
                out.flush(); // long-polls and streams arrive as they come
            }
        } catch (IOException ignored) {
            // the browser went away mid-stream
        }
    }

    // Beside the dock the UI's own sidebar only takes room, so it starts collapsed (the UI
    // keeps that in localStorage as navOpen). Someone who opens it again keeps it open.
    static final String START_PAGE = """
            <!doctype html><meta charset="utf-8"><title>Temporal UI</title><script>
            try { if (localStorage.getItem('navOpen') === null) localStorage.setItem('navOpen', 'false'); } catch (e) {}
            var to = new URLSearchParams(location.search).get('to') || '/ui/';
            location.replace(to.charAt(0) === '/' && to.charAt(1) !== '/' ? to : '/ui/');
            </script>""";

    // ------------------------------------------------------------------ static files

    static final Map<String, String> TYPES = Map.of(
            "html", "text/html; charset=utf-8", "css", "text/css; charset=utf-8",
            "js", "text/javascript; charset=utf-8", "svg", "image/svg+xml", "woff2", "font/woff2",
            "png", "image/png", "txt", "text/plain; charset=utf-8");

    static void serveStatic(HttpExchange ex, String rel) throws IOException {
        Path file = STATIC.resolve(rel).normalize();
        if (!file.startsWith(STATIC) || !Files.isRegularFile(file)) {
            send(ex, 404, "text/plain", "not found");
            return;
        }
        String ext = rel.substring(rel.lastIndexOf('.') + 1);
        ex.getResponseHeaders().set("Cache-Control", "no-cache");
        send(ex, 200, TYPES.getOrDefault(ext, "application/octet-stream"), Files.readAllBytes(file));
    }

    // ------------------------------------------------------------------ helpers

    static void send(HttpExchange ex, int status, String type, String body) throws IOException {
        send(ex, status, type, body.getBytes(StandardCharsets.UTF_8));
    }

    static void send(HttpExchange ex, int status, String type, byte[] body) throws IOException {
        ex.getResponseHeaders().set("Content-Type", type);
        ex.sendResponseHeaders(status, body.length == 0 ? -1 : body.length);
        if (body.length > 0) {
            try (OutputStream out = ex.getResponseBody()) {
                out.write(body);
            }
        }
    }

    static final Pattern ANSI = Pattern.compile("\u001B\\[[;\\d]*[A-Za-z]");

    /** The last lines of a log, without colour codes. */
    static String tail(Path file, int lines) {
        String text = readFrom(file, Math.max(0, size(file) - 200_000));
        String[] all = ANSI.matcher(text).replaceAll("").split("\n", -1);
        int from = Math.max(0, all.length - lines);
        return String.join("\n", java.util.Arrays.copyOfRange(all, from, all.length));
    }

    static long size(Path file) {
        try {
            return Files.size(file);
        } catch (IOException e) {
            return 0;
        }
    }

    static String readFrom(Path file, long offset) {
        try (RandomAccessFile f = new RandomAccessFile(file.toFile(), "r")) {
            long len = f.length();
            if (offset >= len) return "";
            byte[] b = new byte[(int) Math.min(len - offset, 2_000_000)];
            f.seek(offset);
            f.readFully(b);
            return new String(b, StandardCharsets.UTF_8);
        } catch (IOException e) {
            return "";
        }
    }

    @SuppressWarnings("unchecked")
    static Map<String, Object> asMap(Object o) {
        return o instanceof Map<?, ?> m ? (Map<String, Object>) m : Map.of();
    }

    @SuppressWarnings("unchecked")
    static List<Object> list(Object o) {
        return o instanceof List<?> l ? (List<Object>) l : List.of();
    }

    static String env(String name, String fallback) {
        String v = System.getenv(name);
        return v == null || v.isBlank() ? fallback : v;
    }

    static String defaultStatic() {
        try {
            Path self = Path.of(Panel.class.getProtectionDomain().getCodeSource().getLocation().toURI());
            return (Files.isDirectory(self) ? self : self.getParent()).resolve("static").toString();
        } catch (Exception e) {
            return "/opt/panel/static";
        }
    }

    static void log(String msg) {
        System.out.println("[panel] " + msg);
    }

    // ------------------------------------------------------------------ a small JSON reader and writer

    static final class Json {
        private final String s;
        private int i;

        private Json(String s) {
            this.s = s;
        }

        static Object parse(String text) {
            Json p = new Json(text);
            Object v = p.value();
            p.ws();
            if (p.i != p.s.length()) throw new IllegalArgumentException("trailing characters in JSON");
            return v;
        }

        private void ws() {
            while (i < s.length() && Character.isWhitespace(s.charAt(i))) i++;
        }

        private Object value() {
            ws();
            if (i >= s.length()) throw new IllegalArgumentException("unexpected end of JSON");
            char c = s.charAt(i);
            if (c == '{') {
                i++;
                Map<String, Object> m = new LinkedHashMap<>();
                ws();
                if (s.charAt(i) == '}') {
                    i++;
                    return m;
                }
                while (true) {
                    ws();
                    String k = string();
                    ws();
                    expect(':');
                    m.put(k, value());
                    ws();
                    if (s.charAt(i) == ',') {
                        i++;
                        continue;
                    }
                    expect('}');
                    return m;
                }
            }
            if (c == '[') {
                i++;
                List<Object> l = new ArrayList<>();
                ws();
                if (s.charAt(i) == ']') {
                    i++;
                    return l;
                }
                while (true) {
                    l.add(value());
                    ws();
                    if (s.charAt(i) == ',') {
                        i++;
                        continue;
                    }
                    expect(']');
                    return l;
                }
            }
            if (c == '"') return string();
            if (s.startsWith("true", i)) {
                i += 4;
                return true;
            }
            if (s.startsWith("false", i)) {
                i += 5;
                return false;
            }
            if (s.startsWith("null", i)) {
                i += 4;
                return null;
            }
            int start = i;
            while (i < s.length() && "+-0123456789.eE".indexOf(s.charAt(i)) >= 0) i++;
            String num = s.substring(start, i);
            if (num.isEmpty()) throw new IllegalArgumentException("bad JSON at " + start);
            return num.matches("-?\\d+") ? (Object) Long.parseLong(num) : (Object) Double.parseDouble(num);
        }

        private void expect(char c) {
            if (i >= s.length() || s.charAt(i) != c) throw new IllegalArgumentException("expected '" + c + "' at " + i);
            i++;
        }

        private String string() {
            expect('"');
            StringBuilder b = new StringBuilder();
            while (true) {
                char c = s.charAt(i++);
                if (c == '"') return b.toString();
                if (c != '\\') {
                    b.append(c);
                    continue;
                }
                char e = s.charAt(i++);
                switch (e) {
                    case 'n' -> b.append('\n');
                    case 't' -> b.append('\t');
                    case 'r' -> b.append('\r');
                    case 'b' -> b.append('\b');
                    case 'f' -> b.append('\f');
                    case 'u' -> {
                        b.append((char) Integer.parseInt(s.substring(i, i + 4), 16));
                        i += 4;
                    }
                    default -> b.append(e);
                }
            }
        }

        static String write(Object v) {
            StringBuilder b = new StringBuilder();
            write(b, v);
            return b.toString();
        }

        private static void write(StringBuilder b, Object v) {
            if (v == null) {
                b.append("null");
            } else if (v instanceof String str) {
                b.append('"');
                for (char c : str.toCharArray()) {
                    switch (c) {
                        case '"' -> b.append("\\\"");
                        case '\\' -> b.append("\\\\");
                        case '\n' -> b.append("\\n");
                        case '\r' -> b.append("\\r");
                        case '\t' -> b.append("\\t");
                        default -> {
                            if (c < 0x20) b.append(String.format("\\u%04x", (int) c));
                            else b.append(c);
                        }
                    }
                }
                b.append('"');
            } else if (v instanceof Map<?, ?> m) {
                b.append('{');
                boolean first = true;
                for (var e : m.entrySet()) {
                    if (!first) b.append(',');
                    first = false;
                    write(b, String.valueOf(e.getKey()));
                    b.append(':');
                    write(b, e.getValue());
                }
                b.append('}');
            } else if (v instanceof List<?> l) {
                b.append('[');
                for (int k = 0; k < l.size(); k++) {
                    if (k > 0) b.append(',');
                    write(b, l.get(k));
                }
                b.append(']');
            } else if (v instanceof Double d && d == Math.rint(d) && !Double.isInfinite(d)) {
                b.append(String.format(Locale.ROOT, "%.1f", d));
            } else {
                b.append(v);
            }
        }
    }
}
