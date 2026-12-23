#!/bin/bash
# ABOUTME: Repo-local content guardrails.
#
#   1. Every assignment snippet matches its code (scripts/check-snippets.py).
#   2. One SDK per Workshop (AGENTS.md): no Workshop, Track or Deck names another
#      Temporal SDK language. One exception: the Nexus diagram
#      (decks/java-master/components/NexusFlow.vue) tags the two teams with
#      different languages, because cross-language calls are part of the point.
#   3. Every Challenge ends by asking for feedback (AGENTS.md).
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FAIL=0

python3 "$ROOT/scripts/check-snippets.py" || FAIL=1

DIRS=()
for d in "$ROOT/workshops" "$ROOT/decks"; do [ -d "$d" ] && DIRS+=("$d"); done
# ADR 0007: a Workshop whose lesson is calling across SDKs may name its second
# SDK, and only that one. "path prefix|language" per line.
CROSS_SDK=(
    "workshops/nexus-payments-compliance/|Python"
    "decks/java-master/segments/27-nexus.md|Python"
)
HITS="$(grep -rnIE '\b(Python|TypeScript|JavaScript|Golang|Go SDK|Python SDK|\.NET|C#|Ruby SDK|PHP SDK)\b' \
    "${DIRS[@]}" \
    --exclude-dir=target --exclude-dir=target-check --exclude-dir=node_modules \
    --exclude-dir=_template --exclude-dir=theme \
    --exclude='package-lock.json' \
    --exclude='NexusFlow.vue' 2>/dev/null || true)"
for entry in "${CROSS_SDK[@]}"; do
    prefix="$ROOT/${entry%%|*}"; lang="${entry##*|}"
    # Drop a hit only if the allowed language is the sole SDK it names.
    HITS="$(printf '%s\n' "$HITS" | awk -v p="$prefix" -v l="$lang" '
        index($0, p) == 1 {
            line = $0; gsub(l " SDK", "", line); gsub(l, "", line)
            if (line !~ /(Python|TypeScript|JavaScript|Golang|Go SDK|\.NET|C#|Ruby SDK|PHP SDK)/) next
        }
        { print }' | sed '/^$/d')"
done
if [ -n "$HITS" ]; then
    echo "[FAIL] content names another SDK language (one SDK per Workshop):"
    echo "$HITS" | sed 's/^/       - /'
    FAIL=1
else
    echo "[ OK ] no other SDK language named in Workshops or Decks"
fi

MISSING=()
for f in "$ROOT"/workshops/*/instruqt/*/assignment.md; do
    [ -e "$f" ] || continue
    tail -n 4 "$f" | grep -q 'Please share your feedback' || MISSING+=("${f#$ROOT/}")
done
if [ ${#MISSING[@]} -gt 0 ]; then
    echo "[FAIL] Challenge does not end by asking for feedback (copy the block from the assignment skeleton):"
    printf '       - %s\n' "${MISSING[@]}"
    FAIL=1
else
    echo "[ OK ] every Challenge ends by asking for feedback"
fi
exit $FAIL
