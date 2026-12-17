#!/bin/bash
# ABOUTME: Runs the Deck's live Nexus demo on the presenter's laptop, in this
# Track's own Sandbox Image, so the room sees the Control Panel the lab uses.
#
#   demo.sh monolith [image]   one Monolith Worker runs Payments and Compliance (demo 1)
#   demo.sh split    [image]   the finished lab: Payments calls Compliance through Nexus (demo 2),
#                              with the prebuilt Python Compliance Worker ready to swap in
#   demo.sh stop               remove the demo container
#
# Then open http://localhost:8090 (the Temporal UI with the panel dock).
# [image] defaults to nexus-java-sandbox:local, then the pinned image in config.yml.
set -euo pipefail

HERE="$(cd "$(dirname "$0")/.." && pwd)"
NAME=nexus-demo
MODE="${1:?usage: demo.sh monolith|split|stop [image]}"

if [ "$MODE" = stop ]; then
    docker rm -f "$NAME" >/dev/null 2>&1 || true
    echo "Demo container removed."
    exit 0
fi
[ "$MODE" = monolith ] || [ "$MODE" = split ] || { echo "usage: demo.sh monolith|split|stop [image]" >&2; exit 2; }

IMAGE="${2:-}"
if [ -z "$IMAGE" ]; then
    if docker image inspect nexus-java-sandbox:local >/dev/null 2>&1; then
        IMAGE=nexus-java-sandbox:local
    else
        IMAGE="$(grep -oE 'ghcr.io/[^ ]+' "$HERE/instruqt/config.yml" | head -1)"
    fi
fi

docker rm -f "$NAME" >/dev/null 2>&1 || true
echo "==> Starting $IMAGE"
docker run -d --rm --name "$NAME" -p 8090:8090 \
    -v "$HERE/instruqt:/opt/track:ro" "$IMAGE" sleep infinity >/dev/null
x() { docker exec "$NAME" bash -lc "$1"; }

x 'mkdir -p /opt/instruqt/bootstrap && touch /opt/instruqt/bootstrap/host-bootstrap-completed'
echo "==> Booting Temporal and the Control Panel (about a minute)"
x 'bash /opt/track/track_scripts/setup-workshop' | tail -1

W=/root/workshop/nexus-payments-compliance
if [ "$MODE" = monolith ]; then
    x "panelctl stage /opt/lab/panel/monolith.json && panelctl start payments && panelctl wait payments"
else
    x "cp -r $W/solution/src/. $W/exercise/src/"
    # A new Namespace takes a few seconds to become visible to the server.
    x "for _ in \$(seq 1 30); do
          temporal operator nexus endpoint create --address 127.0.0.1:7233 --name compliance-endpoint \
              --target-namespace compliance-namespace --target-task-queue compliance-risk >/dev/null 2>&1 && exit 0
          sleep 1
       done; echo 'could not create compliance-endpoint' >&2; exit 1"
    x "panelctl stage /opt/lab/panel/split-python.json && panelctl condition compliance 0 \
        && panelctl start payments && panelctl start compliance \
        && panelctl wait payments && panelctl wait compliance"
fi

echo "==> Ready: open http://localhost:8090  (stop with: demo.sh stop)"
