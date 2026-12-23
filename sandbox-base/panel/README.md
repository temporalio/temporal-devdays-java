# Control Panel

The Lab tab for Tracks that run more than one Worker: the real Temporal UI
fills the page, and a dock along the bottom lets the learner Start and Stop
each Worker, read its log, send sample Workflows and turn on a failure
condition. It is one Java source file run with `java Panel.java`
(`jdk.httpserver`, no dependencies), plus the static page in `static/`.

The base image copies it to `/opt/panel/`. It only runs when a Track starts it,
so Tracks that do not use it are unaffected.

## Starting it

In the Track's `track_scripts/setup-workshop`:

1. Start the dev server with `--ui-public-path /ui`, so the UI can be served
   from the panel's own origin and the Lab tab needs one port.
2. Copy the Track's first panel config to `/root/workshop/.panel/panel.json`.
3. `nohup java /opt/panel/Panel.java > /tmp/panel.log 2>&1 &`. It listens on
   8090, which `config.yml` lists under `ports:`.

Each Challenge's `setup-workshop` switches config with `panelctl stage <file>`;
the page picks the change up on its next poll.

## The config (`panel.json`)

| Field | What it does |
|---|---|
| `title` | The dock's heading. |
| `project` | The Maven project the Workers run from. |
| `ui` | The Temporal UI page to open, under `/ui`. |
| `workers` | One chip each: `id`, `label`, and `exec`, the `exec:java@<id>` execution in the project's `pom.xml`. Each runs under `run-worker`, so saving a file restarts it. A Worker in another SDK (ADR 0007) gives `command`, an argument list, and `dir` instead of `exec`; wrap it in `watchexec --restart` with absolute `--workdir`, `--watch` and script paths (under Instruqt watchexec runs its command in `/root`) so saving restarts it too, and have it log a line containing `polling` once it is up. |
| `conditions` | Optional sliders, 0–100%. Values are written to `conditions.json` in the panel directory, where the Workshop's code reads them. |
| `send` | Optional **Send** button: a Namespace, Task Queue, Workflow type, id prefix and the inputs to start. |

See `workshops/nexus-payments-compliance/sandbox/panel/` for working configs.

## How it works

- `/ui/*` is proxied to the dev server's UI on 8233, with `X-Frame-Options` and
  CSP `frame-ancestors` removed so the page can frame it. `/__start` sets the
  UI's nav to collapsed before the first load.
- A Worker is **up** when its process is alive and its log shows it polling,
  **starting** before that, **crashed** when the process died on its own, and
  **down** when stopped from the panel.
- Logs live in `/root/workshop/.panel/logs/<id>.log`.

## API, and `panelctl`

Setup, Check and Skip scripts drive the panel with `panelctl` (in
`sandbox-base/bin/`), which calls the same API the page does:

| `panelctl` | API |
|---|---|
| `stage <file>` | copies the file to `panel.json` |
| `start\|stop\|restart <id>` | `POST /api/workers/<id>/<action>` |
| `state <id>`, `wait <id>` | `GET /api/state` |
| `send` | `POST /api/send` |
| `condition <id> <percent>` | `POST /api/conditions` |
| `mark <id> <text>` | writes a marker line into the Worker's log |

`GET /api/logs/<id>` returns a log's last 400 lines.

The page's look (tokens, fonts, dock and pop-ups) follows the Tempo Control
Panel. The fonts in `static/fonts/` are OFL, bundled so the page works offline.

Anything that can reach port 8090 can stop Workers. That is fine in a
single-learner sandbox; do not expose it elsewhere.
