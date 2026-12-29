<!--
  ABOUTME: The same Activity crashing twice, without and with a Heartbeat Timeout. Set `clicks: 3`.
  ABOUTME: Two timelines on one 0-70 minute axis, so the time lost is the gap you can see.

  Both rows: a 60-minute Start-To-Close Timeout, about 50 minutes of work,
  Heartbeats with progress details, and a Worker crash at 10 minutes. Only the
  bottom row sets a Heartbeat Timeout. Click 0: both run and heartbeat.
  1: the crash. 2: the top row waits out Start-To-Close, then resumes from the
  last Heartbeat (details reach the next attempt with or without a Heartbeat
  Timeout). 3: the bottom row's Heartbeat Timeout fires 30 seconds after the
  crash and attempt 2 resumes, finishing before the top row has even retried.
-->
<script setup lang="ts">
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'
import TemporalIcon from './TemporalIcon.vue'

const SAY = [
  'The same Activity, twice. Both send Heartbeats; only the bottom one sets a Heartbeat Timeout',
  '10 minutes in, the Worker crashes',
  'No Heartbeat Timeout: Temporal notices only when Start-To-Close expires, then resumes from the last Heartbeat',
  'Heartbeat Timeout: the Heartbeats stop, and 30 seconds later Temporal retries',
]

const { $clicks } = useSlideContext()
const step = computed(() => Math.min(Math.max($clicks.value, 0), SAY.length - 1))

// 0-70 minutes across x = 200..950.
const X0 = 200
const PER_MIN = 750 / 70
const x = (min: number) => X0 + min * PER_MIN

const CRASH = x(10)
const STC = x(60)
const HB_FIRE = x(10.5)
const DONE = x(50.5)
const TICKS = [0, 10, 20, 30, 40, 50, 60, 70]
const BEATS = Array.from({ length: 7 }, (_, i) => x(0.7 + i * 1.35))

const TOP = 100
const BOTTOM = 225
</script>

<template>
  <figure class="hb">
    <svg viewBox="0 0 980 330" role="img" aria-label="Without a Heartbeat Timeout a crashed Activity is retried only after the 60-minute Start-To-Close Timeout, from scratch; with a 30-second Heartbeat Timeout it is retried 30 seconds after the crash and resumes from its last Heartbeat">
      <!-- Row labels -->
      <TemporalIcon svg primitive="Timeout" :x="20" :y="TOP - 20" :size="18" class="ic muted-ic" />
      <text x="46" :y="TOP - 5" class="row-label">No Heartbeat</text>
      <text x="46" :y="TOP + 13" class="row-label">Timeout</text>
      <text x="20" :y="TOP + 36" class="row-sub">Start-To-Close 60 min</text>

      <TemporalIcon svg primitive="Heartbeat" :x="20" :y="BOTTOM - 20" :size="18" class="ic hb-ic" />
      <text x="46" :y="BOTTOM - 5" class="row-label">Heartbeat</text>
      <text x="46" :y="BOTTOM + 13" class="row-label">Timeout 30s</text>
      <text x="20" :y="BOTTOM + 36" class="row-sub">Start-To-Close 60 min</text>

      <!-- Tracks and the axis -->
      <line :x1="X0" :y1="TOP" x2="950" :y2="TOP" class="track" />
      <line :x1="X0" :y1="BOTTOM" x2="950" :y2="BOTTOM" class="track" />
      <g v-for="m in TICKS" :key="m">
        <line :x1="x(m)" y1="290" :x2="x(m)" y2="296" class="tick" />
        <text :x="x(m)" y="314" text-anchor="middle" class="axis">{{ m }} min</text>
      </g>
      <line :x1="X0" y1="290" x2="950" y2="290" class="tick" />
      <line :x1="STC" y1="60" :x2="STC" y2="290" class="stc-line" />

      <!-- Attempt 1, both rows -->
      <rect :x="X0" :y="TOP - 11" :width="CRASH - X0" height="22" rx="6" class="run" />
      <text :x="X0 + 10" :y="TOP + 5" class="bar-text">attempt 1</text>
      <rect :x="X0" :y="BOTTOM - 11" :width="CRASH - X0" height="22" rx="6" class="run" />
      <text :x="X0 + 10" :y="BOTTOM + 5" class="bar-text">attempt 1</text>

      <!-- Heartbeats, both rows; they stop at the crash -->
      <g v-for="(bx, i) in BEATS" :key="bx">
        <line
          v-for="row in [TOP, BOTTOM]" :key="row"
          :x1="bx" :y1="row - 26" :x2="bx" :y2="row - 16"
          class="beat" :class="{ live: step === 0 }" :style="{ animationDelay: `${i * 0.18}s` }"
        />
      </g>

      <!-- The crash -->
      <g class="fade" :class="{ on: step >= 1 }">
        <TemporalIcon svg name="xmark-circle-solid" :x="CRASH - 11" :y="TOP - 11" :size="22" class="ic crash-ic" />
        <TemporalIcon svg name="xmark-circle-solid" :x="CRASH - 11" :y="BOTTOM - 11" :size="22" class="ic crash-ic" />
        <text :x="CRASH + 16" :y="TOP + 30" class="crash-text">Worker crashes</text>
      </g>

      <!-- Top: nobody notices until Start-To-Close -->
      <g class="fade" :class="{ on: step >= 2 }">
        <rect :x="CRASH + 12" :y="TOP - 5" :width="STC - CRASH - 12" height="10" rx="5" class="dead" :class="{ grow: step >= 2 }" />
        <text :x="(CRASH + STC) / 2" :y="TOP - 18" text-anchor="middle" class="lost">50 minutes: nobody knows it's dead</text>
      </g>
      <g class="fade late" :class="{ on: step >= 2 }">
        <TemporalIcon svg primitive="Timeout" :x="STC - 10" :y="TOP - 44" :size="20" class="ic fail-ic" />
        <rect :x="STC + 4" :y="TOP - 11" :width="950 - STC - 4" height="22" rx="6" class="retry-bar" />
        <text :x="STC + 12" :y="TOP + 5" class="bar-text">attempt 2</text>
        <text x="950" :y="TOP + 32" text-anchor="end" class="note fail">resumes · done at ~100 min →</text>
      </g>

      <!-- Bottom: Heartbeat Timeout fires 30s later, attempt 2 resumes -->
      <g class="fade" :class="{ on: step >= 3 }">
        <TemporalIcon svg primitive="Heartbeat" :x="HB_FIRE - 6" :y="BOTTOM - 46" :size="20" class="ic hb-ic" />
        <text :x="HB_FIRE + 20" :y="BOTTOM - 31" class="note hb">30s later: retry</text>
      </g>
      <g class="fade late" :class="{ on: step >= 3 }">
        <rect :x="HB_FIRE + 12" :y="BOTTOM - 11" :width="DONE - HB_FIRE - 12" height="22" rx="6" class="run resumed" />
        <text :x="HB_FIRE + 22" :y="BOTTOM + 5" class="bar-text">attempt 2, resumes from the last Heartbeat</text>
        <TemporalIcon svg name="check-circle" :x="DONE + 6" :y="BOTTOM - 11" :size="22" class="ic ok-ic" />
        <text :x="DONE + 34" :y="BOTTOM + 5" class="note ok">done</text>
      </g>
    </svg>

    <figcaption>{{ SAY[step] }}</figcaption>
  </figure>
</template>

<style scoped>
.hb { margin: 0.6rem 0 0; display: flex; flex-direction: column; gap: 0.6rem; }
text { font-size: 14px; fill: var(--temporal-text-strong); }
.row-label { font-size: 15px; font-weight: 700; }
.row-sub { font-size: 11.5px; fill: var(--temporal-text-muted); }
.axis { font-size: 11.5px; fill: var(--temporal-text-muted); }
.track { stroke: var(--temporal-border); stroke-width: 2; }
.tick { stroke: var(--temporal-border-hi); stroke-width: 1; }
.stc-line { stroke: var(--temporal-text-muted); stroke-width: 1; stroke-dasharray: 3 4; opacity: 0.6; }
.ic { color: var(--temporal-text-strong); }
.muted-ic { color: var(--temporal-text-muted); }
.hb-ic { color: var(--temporal-magenta); }
.crash-ic, .fail-ic { color: var(--temporal-red); }
.ok-ic { color: var(--temporal-green); }

.run { fill: color-mix(in srgb, var(--temporal-green) 30%, var(--temporal-bg-elev)); stroke: var(--temporal-green); stroke-width: 1.2; }
.retry-bar { fill: color-mix(in srgb, var(--temporal-yellow) 22%, var(--temporal-bg-elev)); stroke: var(--temporal-yellow); stroke-width: 1.2; }
.bar-text { font-size: 12px; font-weight: 600; }

.beat { stroke: var(--temporal-magenta); stroke-width: 2.5; stroke-linecap: round; }
.beat.live { animation: pulse 1.3s ease-in-out infinite; }
@keyframes pulse { 0%, 100% { opacity: 0.35; } 50% { opacity: 1; } }

.crash-text { font-size: 12px; font-weight: 700; fill: var(--temporal-red); }
.dead { fill: color-mix(in srgb, var(--temporal-red) 35%, transparent); transform-box: fill-box; transform-origin: left center; transform: scaleX(0); }
.dead.grow { transform: scaleX(1); transition: transform 1.6s ease-in-out; }
.lost { font-size: 13px; font-weight: 600; fill: var(--temporal-red); }
.note { font-size: 13px; font-weight: 600; }
.note.fail { fill: var(--temporal-yellow); }
.note.hb { fill: var(--temporal-magenta); }
.note.ok { fill: var(--temporal-green); }

.fade { opacity: 0; transition: opacity 0.45s ease; }
.fade.on { opacity: 1; }
.fade.late.on { transition-delay: 1.4s; }
.fade.late.on:has(.resumed) { transition-delay: 0.5s; }

figcaption { font-size: 1.15rem; color: var(--temporal-text-strong); min-height: 1.6em; text-align: center; }
</style>
