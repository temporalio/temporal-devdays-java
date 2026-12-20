<!--
  ABOUTME: One long Activity whose API call hangs a quarter of the way through,
  ABOUTME: run without Heartbeats (clicks 0-1) and with them (click 2).

  Usage:
    ---
    clicks: 2
    ---

    <HeartbeatRace />

  Click 0 shows the line at rest. Click 1 plays the scene without Heartbeats,
  click 2 switches to the scene with them and plays it. Each plays once, in
  DURATION seconds. Anywhere else (overview, export) it shows its end state.

  The failure is a hang, not an error: an API that throws would fail the
  Activity at once, Heartbeats or not. Silence is what Heartbeats catch.

  Without: the shuttle crosses the whole line, the hang at a quarter goes
  unnoticed, and the failure only surfaces at the end (as a Start-To-Close
  Timeout, which the speaker notes name). With: the shuttle sends Heartbeats to
  the Temporal Service at a steady beat; stuck in the hung call, it never sends
  the next one, and the Service raises a Heartbeat Timeout when that one is due.
  The shuttle stops there.
-->
<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { onSlideEnter, onSlideLeave, useSlideContext } from '@slidev/client'

const DURATION = 5
const CRASH = DURATION / 4
// A Heartbeat every 0.8 s. The second goes out just before the hang, and the
// Service raises the alarm when the third is due.
const BEATS = [0.1, 0.9]
const FLIGHT = 0.55
const DETECT = 1.9

const X0 = 110
const X1 = 890
const LINE_Y = 330
const LOGO = { x: 500, y: 118, size: 112 }
const CRASH_X = X0 + (X1 - X0) * (CRASH / DURATION)

const { $clicks } = useSlideContext()
const scene = computed(() => ($clicks.value >= 2 ? 'with' : 'without'))

const END = 99
const t = ref(END)
let raf = 0
let started = 0
let active = false

function tick(now: number) {
  t.value = (now - started) / 1000
  if (t.value < DURATION + 2) raf = requestAnimationFrame(tick)
}
function play() {
  cancelAnimationFrame(raf)
  t.value = 0
  started = performance.now()
  raf = requestAnimationFrame(tick)
}

/** Click 0 waits at the start; clicks 1 and 2 each play a scene. */
function show() {
  cancelAnimationFrame(raf)
  if ($clicks.value >= 1) play()
  else t.value = 0
}

onSlideEnter(() => { active = true; show() })
onSlideLeave(() => { active = false; cancelAnimationFrame(raf); t.value = END })
watch($clicks, () => { if (active) show() })
onBeforeUnmount(() => cancelAnimationFrame(raf))

const detected = computed(() => scene.value === 'with' && t.value >= DETECT)
const stopAt = computed(() => (scene.value === 'with' ? DETECT : DURATION))
const shuttleX = computed(() => X0 + (X1 - X0) * (Math.min(t.value, stopAt.value) / DURATION))

const crashed = computed(() => t.value >= CRASH)
/** 0 to 1: how much of the red X is drawn. */
const xDraw = computed(() => Math.max(0, Math.min(1, (t.value - CRASH) / 0.35)))
const finished = computed(() => scene.value === 'without' && t.value >= DURATION)
/** 0 to 1: how much of each line of the closing message is written. */
const WIPE = 0.55
const MESSAGE = ['Hey, it turns out', 'there was a problem', 'way back there!']
const MSG_Y = LINE_Y - 150
const MSG_LINE = 46
const MSG_W = 460
const wipes = computed(() =>
  MESSAGE.map((_, i) => Math.max(0, Math.min(1, (t.value - DURATION - i * WIPE) / WIPE))),
)

/** Heartbeats in flight: from where the shuttle was when it sent them, up to the logo. */
const hearts = computed(() =>
  scene.value !== 'with'
    ? []
    : BEATS.filter((b) => t.value >= b && t.value < b + FLIGHT).map((b) => {
        const p = (t.value - b) / FLIGHT
        const sx = X0 + (X1 - X0) * (b / DURATION)
        const ex = LOGO.x
        const sy = LINE_Y - 18
        const ey = LOGO.y + LOGO.size / 2 + 8
        const x = sx + (ex - sx) * p
        const y = sy + (ey - sy) * p - Math.sin(p * Math.PI) * 40
        return { key: b, x, y, o: p < 0.85 ? 1 : (1 - p) / 0.15 }
      }),
)
/** The logo pulses briefly each time a Heartbeat lands. */
const pulse = computed(() =>
  scene.value === 'with' && BEATS.some((b) => t.value >= b + FLIGHT && t.value < b + FLIGHT + 0.25),
)
</script>

<template>
  <div class="hb">
    <p class="col-eyebrow hb-eyebrow">{{ scene === 'with' ? 'With Heartbeats' : 'Without Heartbeats' }}</p>
    <svg viewBox="0 0 1000 430" class="hb-svg">
      <g v-if="scene === 'with'">
        <circle
          :cx="LOGO.x" :cy="LOGO.y + LOGO.size / 2" :r="LOGO.size / 2 + 16"
          class="ring" :class="{ alarm: detected, pulse }"
        />
        <TemporalLogo
          :x="LOGO.x - LOGO.size / 2" :y="LOGO.y" :width="LOGO.size" :height="LOGO.size"
          class="logo"
        />
        <text :x="LOGO.x" :y="LOGO.y - 22" class="label center">Temporal Service</text>
        <g v-if="detected" class="alert">
          <text :x="LOGO.x + LOGO.size / 2 + 34" :y="LOGO.y + 50" class="bad big">Heartbeat Timeout</text>
          <text :x="LOGO.x + LOGO.size / 2 + 34" :y="LOGO.y + 80" class="label">Caught early. Retrying now.</text>
        </g>
      </g>

      <line :x1="X0" :y1="LINE_Y" :x2="X1" :y2="LINE_Y" class="track" />
      <line :x1="X0" :y1="LINE_Y" :x2="shuttleX" :y2="LINE_Y" class="done" />
      <circle :cx="X0" :cy="LINE_Y" r="7" class="end" />
      <circle :cx="X1" :cy="LINE_Y" r="7" class="end" />
      <text :x="X0" :y="LINE_Y + 42" class="label center">Process started</text>
      <text :x="X1" :y="LINE_Y + 42" class="label center">Process finished</text>

      <g v-if="crashed">
        <line
          :x1="CRASH_X - 16" :y1="LINE_Y - 16" :x2="CRASH_X + 16" :y2="LINE_Y + 16"
          class="cross" pathLength="1" :stroke-dashoffset="1 - Math.min(1, xDraw * 2)"
        />
        <line
          :x1="CRASH_X + 16" :y1="LINE_Y - 16" :x2="CRASH_X - 16" :y2="LINE_Y + 16"
          class="cross" pathLength="1" :stroke-dashoffset="1 - Math.max(0, xDraw * 2 - 1)"
        />
        <text :x="CRASH_X" :y="LINE_Y - 32" class="bad center">API stopped responding</text>
      </g>

      <g v-for="h in hearts" :key="h.key" :transform="`translate(${h.x} ${h.y})`" :opacity="h.o">
        <path class="heart" d="M0 6 C-12 -4 -10 -14 -3 -14 C0 -14 0 -11 0 -10 C0 -11 0 -14 3 -14 C10 -14 12 -4 0 6 Z" transform="scale(1.4)" />
      </g>

      <circle :cx="shuttleX" :cy="LINE_Y" r="12" class="shuttle" :class="{ stopped: detected }" />

      <g v-if="finished" :transform="`rotate(3 ${X1} ${MSG_Y + MSG_LINE * 2})`">
        <template v-for="(line, i) in MESSAGE" :key="i">
          <clipPath :id="`hb-wipe-${i}`">
            <rect :x="X1 - MSG_W" :y="MSG_Y + i * MSG_LINE - 40" :width="MSG_W * wipes[i] + 10" :height="MSG_LINE + 6" />
          </clipPath>
          <text :x="X1" :y="MSG_Y + i * MSG_LINE" class="marker right" :clip-path="`url(#hb-wipe-${i})`">{{ line }}</text>
        </template>
      </g>
    </svg>
  </div>
</template>

<style scoped>
.hb { position: relative; margin-top: 0.4rem; }
.hb-eyebrow { margin-bottom: 0 !important; }
.hb-svg { width: 100%; height: auto; display: block; overflow: visible; }

.track { stroke: rgba(199, 215, 254, 0.25); stroke-width: 4; stroke-linecap: round; }
.done { stroke: rgba(199, 215, 254, 0.7); stroke-width: 4; stroke-linecap: round; }
.end { fill: rgba(199, 215, 254, 0.7); }
.shuttle { fill: var(--temporal-green); filter: drop-shadow(0 0 8px rgba(89, 253, 160, 0.6)); transition: fill 0.3s; }
.shuttle.stopped { fill: var(--temporal-red); filter: drop-shadow(0 0 8px rgba(237, 54, 14, 0.7)); }

.cross { stroke: var(--temporal-red); stroke-width: 6; stroke-linecap: round; stroke-dasharray: 1; }
.heart { fill: #FF6B8A; }

/* White, never mint: the logo's brand rule (see TemporalLogo.vue). */
.logo { color: #fff; }
.ring { fill: none; stroke: rgba(199, 215, 254, 0.18); stroke-width: 3; transition: stroke 0.25s, stroke-width 0.25s; }
.ring.pulse { stroke: #FF6B8A; stroke-width: 5; }
.ring.alarm { stroke: var(--temporal-red); stroke-width: 6; }

.label { fill: rgba(199, 215, 254, 0.85); font-size: 22px; font-family: Inter, sans-serif; }
.bad { fill: #FF6B5B; font-size: 22px; font-weight: 600; font-family: Inter, sans-serif; }
.big { font-size: 28px; }
.marker { fill: #FF6B5B; font-family: "Permanent Marker", cursive; font-size: 36px; }
.center { text-anchor: middle; }
.right { text-anchor: end; }
.alert { animation: pop 0.35s ease-out; }
@keyframes pop { from { opacity: 0; } to { opacity: 1; } }
</style>
