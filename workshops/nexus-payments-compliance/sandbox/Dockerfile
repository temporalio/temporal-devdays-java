# Sandbox Image for Nexus: Payments and Compliance (Java). FROM the shared base (ADR 0003), which
# already holds JDK 21, Maven, the Temporal CLI, code-server with Java support,
# watchexec, the Check/Skip/run helpers, the Control Panel and a warm ~/.m2.
# Build context is workshops/nexus-payments-compliance/ so this can COPY exercise/ and solution/.
#
#   docker buildx build --platform linux/amd64 \
#     -f sandbox/Dockerfile -t ghcr.io/nadvolod/nexus-java-sandbox:latest --push .
#
# Local test on Apple Silicon, native and against a local base:
#   docker buildx build --platform linux/arm64 --build-arg BASE=devdays-java-sandbox-base:local \
#     -f sandbox/Dockerfile -t nexus-java-sandbox:local --load .
#   scripts/test-track-local.sh workshops/nexus-payments-compliance nexus-java-sandbox:local

# Pinned by digest, not :latest. Re-pin after every base rebuild with:
#   docker buildx imagetools inspect ghcr.io/nadvolod/devdays-java-sandbox-base:latest --format "{{.Manifest.Digest}}"
ARG BASE=ghcr.io/nadvolod/devdays-java-sandbox-base@sha256:af8d60a210039258782d9f2ecce97ef7cdba7ba748a4d49c648110eeb35e79e5
FROM ${BASE}

# --- Bake the workshop source -------------------------------------------------
# Straight to /root/workshop. Skip splices single TODOs from solution/ into
# exercise/ (workshop-solve), so no pristine copy is needed.
ENV WORKSHOP=/root/workshop/nexus-payments-compliance
COPY exercise/ ${WORKSHOP}/exercise/
COPY solution/ ${WORKSHOP}/solution/
# The Control Panel's config for each stage of the Track; each Challenge's setup
# copies one to /root/workshop/.panel/panel.json.
COPY sandbox/panel/ /opt/lab/panel/

# --- The Python Compliance team (stretch Challenge 11, ADR 0007) -------------
# Prebuilt, never a TODO: the learner swaps it in for the Java Compliance Worker
# and sees Payments change nothing. The import proves the Nexus handler loads.
RUN apt-get update && apt-get install -y --no-install-recommends python3-venv \
    && rm -rf /var/lib/apt/lists/*
COPY compliance-python/ ${WORKSHOP}/compliance-python/
RUN python3 -m venv /opt/compliance-python \
    && /opt/compliance-python/bin/pip install -q --no-cache-dir \
       -r ${WORKSHOP}/compliance-python/requirements.txt \
    && cd ${WORKSHOP}/compliance-python \
    && /opt/compliance-python/bin/python -c "import compliance_worker" \
    && rm -rf __pycache__

# --- Pre-warm and prove -------------------------------------------------------
# The Solution's tests must pass, offline, or the build fails. The Exercise must
# compile as shipped; compiling both its builds now makes the learner's first
# run-worker and first Check take seconds.
#
# PROVE=0 skips running the Solution's tests (still compiles them). Use it only
# for an amd64 build under emulation on Apple Silicon; prove the same commit
# with an arm64 build first.
ARG PROVE=1
WORKDIR ${WORKSHOP}/solution
RUN if [ "$PROVE" = "1" ]; then mvn -B -q -o test; else mvn -B -q -o test-compile; fi \
    && rm -rf target

WORKDIR ${WORKSHOP}/exercise
RUN mvn -B -q -o compile \
    && mvn -B -q -o -Dbuild.dir=target-check test-compile \
    && mvn -B -q -o -Dbuild.dir=target-payments-worker compile \
    && mvn -B -q -o -Dbuild.dir=target-compliance-worker compile

WORKDIR /root
CMD ["/bin/bash"]
