<!--
  ABOUTME: One Workflow ID as a chain of runs: each run's history fills row by row, it continues
  ABOUTME: as new, and the next run starts with an empty history and only the state it was handed.

  Frontmatter usage (one click plays the whole chain):
    ---
    clicks: 1
    ---

    <ContinueAsNewRuns />

  The click plays once, run after run: each run's history fills over FILL seconds, the bar turns
  yellow near the limit, then the continueAsNew arrow draws, the next run appears and starts
  filling, and a dashed arrow joins the two Run IDs. The last run stays fresh. Anywhere else
  (overview, export) it shows the end state.
-->
<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { onSlideEnter, onSlideLeave, useSlideContext } from '@slidev/client'

const CYCLES = 20
const FILL = 4
const HANDOFF_AT = FILL + 0.2
const NEXT_AT = FILL + 0.8
const LINK_AT = FILL + 1.1
/** Each run starts filling as soon as the previous one's handoff has drawn it. */
const PERIOD = NEXT_AT + 0.3
const VISIBLE_ROWS = 6

const RUNS = [
  { name: 'Run 1', runId: '7c2e9a41-5b3d-4f08-9e61-2d8c0f7a1b55' },
  { name: 'Run 2', runId: 'a41f06d2-c87e-4b19-a3f5-90e2b74d6c18' },
  { name: 'Run 3', runId: 'e90b3c57-1fa4-4e6d-8b20-6c9d15e3a7f0' },
]

const { $clicks } = useSlideContext()

const END = 99
const t = ref(END)
let raf = 0
let started = 0
let active = false

function tick(now: number) {
  t.value = (now - started) / 1000
  if (t.value < (RUNS.length - 2) * PERIOD + LINK_AT + 1) raf = requestAnimationFrame(tick)
}
function show() {
  cancelAnimationFrame(raf)
  if ($clicks.value < 1) { t.value = END; return }
  t.value = 0
  started = performance.now()
  raf = requestAnimationFrame(tick)
}

onSlideEnter(() => { active = true; show() })
onSlideLeave(() => { active = false; cancelAnimationFrame(raf); t.value = END })
watch($clicks, () => { if (active) show() })
onBeforeUnmount(() => cancelAnimationFrame(raf))

const clamp = (x: number) => Math.max(0, Math.min(1, x))

/** How far along a stage of run i is: 0 before the click, then each run PERIOD after the last. The last run never fills. */
function stage(run: number, from: number, length: number) {
  if ($clicks.value < 1 || run >= RUNS.length - 1) return 0
  return clamp((t.value - run * PERIOD - from) / length)
}

/** 0 to 1: how full run i's history is. */
const fill = (i: number) => stage(i, 0, FILL)
/** 0 to 1: the continueAsNew arrow after run i. */
const handoff = (i: number) => stage(i, HANDOFF_AT, 0.5)
/** Run i is on screen: run 1 always, later ones once the previous handoff is drawn. */
const shown = (i: number) => i === 0 || stage(i - 1, NEXT_AT, 0.3) > 0
const nextOpacity = (i: number) => (i === 0 ? 1 : stage(i - 1, NEXT_AT, 0.3))
/** 0 to 1: the dashed arrow from run i's Run ID to the next. */
const link = (i: number) => stage(i, LINK_AT, 0.5)
const closed = (i: number) => handoff(i) >= 1

const cycles = (i: number) => Math.round(fill(i) * CYCLES)
const rows = (i: number) => {
  const done = cycles(i)
  const first = Math.max(1, done - VISIBLE_ROWS + 1)
  return Array.from({ length: done - first + 1 }, (_, k) => i * CYCLES + first + k)
}
const nearLimit = (i: number) => fill(i) >= 0.75

const handoffs = computed(() => RUNS.slice(1).map((_, i) => `cyclesCompleted: ${(i + 1) * CYCLES}`))
</script>

<template>
  <figure class="can" aria-label="One Workflow ID, three runs. Each run's history fills up, it continues as new and passes cyclesCompleted to the next run, which starts with an empty history and a new Run ID.">
    <div class="wid">
      <span class="label">Workflow ID</span>
      <code>subscription-42</code>
      <span class="hint">what callers see: one Workflow</span>
    </div>

    <div class="row">
      <template v-for="(run, i) in RUNS" :key="run.name">
        <div v-if="i > 0" class="handoff">
          <div class="slot-head" />
          <div class="slot-id">
            <div class="link" :style="{ transform: `scaleX(${link(i - 1)})` }" />
            <span class="link-label" :style="{ opacity: link(i - 1) }">new Run ID</span>
          </div>
          <div class="slot-rows" :style="{ opacity: handoff(i - 1) > 0 ? 1 : 0 }">
            <code class="call">continueAsNew</code>
            <div class="arrow" :style="{ transform: `scaleX(${handoff(i - 1)})` }" />
            <span class="state" :style="{ opacity: handoff(i - 1) }">{{ handoffs[i - 1] }}</span>
          </div>
        </div>

        <div class="run" :class="{ done: closed(i) }" :style="{ opacity: shown(i) ? nextOpacity(i) : 0 }">
          <div class="slot-head"><strong>{{ run.name }}</strong></div>
          <div class="slot-id"><code class="runid">{{ run.runId }}</code></div>
          <div class="hist-label">
            <span>History</span>
            <span v-if="fill(i) === 0">fresh</span>
            <span v-else-if="nearLimit(i)" class="suggested">near the limit</span>
          </div>
          <div class="bar">
            <div class="fill" :class="{ warn: nearLimit(i) }" :style="{ width: `${fill(i) * 90}%` }" />
            <div class="limit" />
          </div>
          <div class="slot-rows">
            <TransitionGroup name="hrow" tag="ul" class="hrows">
              <li v-for="m in rows(i)" :key="m">Billed month {{ m }}</li>
            </TransitionGroup>
          </div>
          <div class="status">{{ closed(i) ? 'Continued-As-New' : 'Running' }}</div>
        </div>
      </template>
    </div>
  </figure>
</template>

<style scoped>
.can { margin: 0.8rem 0 0; display: flex; flex-direction: column; gap: 0.9rem; }

.wid {
  display: flex; align-items: baseline; gap: 0.8rem; padding: 0.45rem 0.9rem;
  border: 1px dashed var(--temporal-border-hi); border-radius: 0.6rem;
}
.wid .label { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--temporal-text-muted); }
.wid code { font-size: 1rem !important; color: var(--temporal-text-strong); }
.wid .hint { margin-left: auto; font-size: 0.8rem; color: var(--temporal-text-muted); }

.row { display: flex; align-items: stretch; gap: 0; }

/* Every column stacks the same fixed-height slots, so the handoff arrows line up with the runs. */
.slot-head { height: 1.6rem; display: flex; align-items: center; }
.slot-id { height: 2.5rem; margin-top: 0.3rem; display: flex; align-items: center; position: relative; }
.slot-rows { height: 8.6rem; margin-top: 0.6rem; }

.run {
  flex: 1 1 0; min-width: 0; padding: 0.7rem 0.8rem; border-radius: 0.6rem;
  border: 1px solid var(--temporal-green); background: var(--temporal-bg-elev);
  display: flex; flex-direction: column;
  transition: border-color 0.35s ease;
}
.run.done { border-color: var(--temporal-border); }
.slot-head strong { color: var(--temporal-text-strong); font-size: 1.15rem; }

.runid {
  display: block; width: 100%; text-align: center; overflow-wrap: anywhere;
  font-size: 0.64rem !important; line-height: 1rem !important; white-space: normal; padding: 0.2rem 0.4rem !important;
  border: 1.5px solid var(--temporal-yellow); border-radius: 0.3rem;
  color: var(--temporal-text-strong); background: transparent !important;
}

.hist-label {
  display: flex; justify-content: space-between; gap: 0.5rem; white-space: nowrap;
  font-size: 0.75rem; color: var(--temporal-text-muted); margin-top: 0.5rem; height: 1.1rem;
}
.suggested { color: var(--temporal-yellow); }
.bar { position: relative; height: 0.7rem; border-radius: 999px; background: var(--temporal-border); margin-top: 0.25rem; }
.fill { height: 100%; border-radius: 999px; background: var(--temporal-green); transition: background 0.6s ease; }
.fill.warn { background: var(--temporal-yellow); }
.limit { position: absolute; right: 0; top: -3px; bottom: -3px; width: 3px; border-radius: 2px; background: var(--temporal-red); }

.hrows {
  list-style: none; margin: 0 !important; padding: 0 !important; height: 100%; overflow: hidden;
  display: flex; flex-direction: column; justify-content: flex-end;
}
.hrows li {
  margin: 0 !important; padding: 0.1rem 0.45rem !important; font-size: 0.72rem !important; line-height: 1.25rem !important;
  border-left: 2px solid var(--temporal-border-hi); color: var(--temporal-text);
  font-family: var(--slidev-code-font-family, monospace);
}
.hrows li::before, .hrows li::marker { content: none !important; }
.hrow-enter-from { opacity: 0; transform: translateY(0.6rem); }
.hrow-enter-active { transition: opacity 0.18s ease, transform 0.18s ease; }
.hrow-leave-active { display: none; }

.status { margin-top: 0.4rem; font-size: 0.8rem; color: var(--temporal-green); }
.run.done .status { color: var(--temporal-text-muted); }

.handoff { flex: 0 0 6.6rem; padding: 0.7rem 0; display: flex; flex-direction: column; }
.handoff .slot-id { justify-content: center; }
.link {
  position: absolute; left: -0.8rem; right: -0.8rem; top: 50%; height: 0;
  border-top: 2px dashed var(--temporal-yellow); transform-origin: left;
}
.link::after {
  content: ''; position: absolute; right: -2px; top: -7px;
  border-left: 9px solid var(--temporal-yellow); border-top: 6px solid transparent; border-bottom: 6px solid transparent;
}
.link-label { position: absolute; top: calc(50% + 0.3rem); font-size: 0.62rem; color: var(--temporal-yellow); white-space: nowrap; }

.handoff .slot-rows { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 0.35rem; padding: 0 0.4rem; }
.call { font-size: 0.72rem !important; color: var(--temporal-lavender); }
.arrow { position: relative; width: 100%; height: 2px; background: var(--temporal-lavender); transform-origin: left; }
.arrow::after {
  content: ''; position: absolute; right: -2px; top: -5px;
  border-left: 9px solid var(--temporal-lavender); border-top: 6px solid transparent; border-bottom: 6px solid transparent;
}
.state {
  font-family: var(--slidev-code-font-family, monospace); font-size: 0.66rem; padding: 0.1rem 0.45rem;
  border-radius: 999px; border: 1px solid var(--temporal-lavender); color: var(--temporal-text-strong); white-space: nowrap;
}
</style>
