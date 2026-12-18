<!--
  ABOUTME: The customer-support ticket flow from 01-why-temporal-tickets.md,
  ABOUTME: with the presenter's red marks drawn in one by one on each click.

  The diagram starts clean. Each click draws the next mark in MARKS below:
  an X where a step can fail outright, a curved arrow where a step has to be
  retried, and finally the two big question marks together. Reorder MARKS to
  change the narrative; set the slide's `clicks:` to the number of distinct
  `at` values.

    ---
    clicks: 8
    ---

    <TicketFlow />

  Coordinates are in a 1000 x 562 box, the shape of the original slide.
-->
<script setup lang="ts">
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'

type Box = { x: number; y: number; w: number; label: string; kind?: 'head' | 'done' }
type Mark = { at: number; kind: 'x' | 'arrow' | 'question'; d: string; dot?: string; tip?: string }

const STEP_H = 24

const BOXES: Box[] = [
  // Low priority
  { x: 23, y: 230, w: 147, label: 'LOW Priority Path', kind: 'head' },
  { x: 23, y: 279, w: 147, label: 'send_auto_response()' },
  { x: 23, y: 319, w: 147, label: 'search_knowledge_base()' },
  { x: 23, y: 441, w: 105, label: 'assign_agent()' },
  { x: 23, y: 482, w: 105, label: 'resolve_ticket()' },
  { x: 196, y: 441, w: 105, label: 'notify_customer()' },
  { x: 102, y: 528, w: 105, label: 'Ticket Resolved', kind: 'done' },
  // Medium priority
  { x: 426, y: 230, w: 147, label: 'MEDIUM Priority Path', kind: 'head' },
  { x: 426, y: 279, w: 147, label: 'assign_agent()' },
  { x: 426, y: 319, w: 147, label: 'investigate_issue()' },
  { x: 363, y: 441, w: 105, label: 'resolve_ticket()' },
  { x: 503, y: 441, w: 146, label: 'escalate_to_engineering()' },
  { x: 447, y: 492, w: 105, label: 'Ticket Resolved', kind: 'done' },
  // High priority
  { x: 829, y: 230, w: 147, label: 'HIGH Priority Path', kind: 'head' },
  { x: 829, y: 279, w: 147, label: 'assign_agent() (senior)' },
  { x: 829, y: 319, w: 147, label: 'escalate_to_engineering()' },
  { x: 829, y: 362, w: 147, label: 'apply_urgent_fix()' },
  { x: 829, y: 404, w: 147, label: 'notify_customer()' },
  { x: 829, y: 446, w: 147, label: 'notify_management()' },
  { x: 850, y: 487, w: 105, label: 'Ticket Resolved', kind: 'done' },
]

// Connectors, each ending in an arrowhead.
const LINES: string[] = [
  'M500,60 V68',
  'M500,108 V131',
  // Priority? out to the three paths
  'M463,147 H97 V230', 'M537,147 H902 V230', 'M500,183 V230',
  // Low
  'M97,262 V279', 'M97,303 V319', 'M97,343 V364',
  'M65,390 V441', 'M75,465 V482', 'M129,390 H248 V441',
  'M75,506 V541 H102', 'M248,465 V541 H207',
  // Medium
  'M500,262 V279', 'M500,303 V319', 'M500,343 V364',
  'M468,390 H415 V441', 'M532,390 H576 V441',
  'M415,465 V505 H447', 'M576,465 V505 H552',
  // High
  'M902,262 V279', 'M902,303 V319', 'M902,343 V362', 'M902,386 V404',
  'M902,428 V446', 'M902,470 V487',
]

const LABELS = [
  { x: 265, y: 141, t: 'Low' }, { x: 718, y: 141, t: 'High' }, { x: 530, y: 205, t: 'Medium' },
  { x: 38, y: 416, t: 'No' }, { x: 188, y: 385, t: 'Yes' },
  { x: 433, y: 385, t: 'No' }, { x: 551, y: 385, t: 'Yes' },
]

const x = (cx: number, cy: number, r = 9) =>
  `M${cx - r},${cy - r} L${cx + r},${cy + r} M${cx + r},${cy - r} L${cx - r},${cy + r}`

// The narrative, in click order. Marks that share an `at` appear together.
const MARKS: Mark[] = [
  { at: 1, kind: 'x', d: x(810, 291) },                                       // senior agent unavailable
  { at: 2, kind: 'x', d: x(316, 453) },                                       // notify_customer fails (low)
  { at: 3, kind: 'arrow', d: 'M578,333 C612,330 612,292 582,287', tip: 'M591,280 L582,287 L592,293' },          // investigate -> assign (medium)
  { at: 4, kind: 'x', d: x(663, 453) },                                       // escalation fails (medium)
  { at: 5, kind: 'arrow', d: 'M175,333 C209,330 209,292 179,287', tip: 'M188,280 L179,287 L189,293' },          // search KB -> auto-response (low)
  { at: 6, kind: 'arrow', d: 'M133,495 C167,492 167,454 137,449', tip: 'M146,442 L137,449 L147,455' },          // resolve -> assign (low)
  { at: 7, kind: 'arrow', d: 'M826,375 C792,370 790,330 822,327', tip: 'M813,320 L822,327 L812,333' },          // urgent fix -> escalate (high)
  {
    at: 8, kind: 'question',
    d: 'M78,200 C70,110 130,50 195,52 C255,54 262,110 262,170 L264,262 C280,300 320,330 362,366',
    dot: 'M388,386 L408,403',
  },
  {
    at: 8, kind: 'question',
    d: 'M413,200 C405,120 470,78 535,78 C590,78 607,110 607,160 L608,252 C615,280 635,300 655,315',
    dot: 'M672,335 L698,354',
  },
]

const { $clicks } = useSlideContext()
const shown = (m: Mark) => $clicks.value >= m.at
const marks = computed(() => MARKS.map((m) => ({ ...m, on: shown(m) })))
</script>

<template>
  <svg class="ticket-flow" viewBox="0 0 1000 562" role="img"
    aria-label="Customer Support Ticket System: low, medium and high priority paths">
    <defs>
      <marker id="tf-head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0,0 L10,5 L0,10 z" class="head" />
      </marker>
    </defs>

    <text x="500" y="22" class="title">Customer Support Ticket System</text>

    <circle cx="500" cy="48" r="12" class="start" />
    <text x="500" y="51" class="start-label">START</text>

    <rect x="422" y="68" width="155" height="40" rx="4" class="box head" />
    <text x="500" y="85" class="box-label strong">SupportTicketSystem</text>
    <text x="500" y="100" class="box-label">process_ticket()</text>

    <path v-for="d in LINES" :key="d" :d="d" class="line" marker-end="url(#tf-head)" />

    <polygon points="500,131 537,157 500,183 463,157" class="diamond" />
    <text x="500" y="160" class="diamond-label">Priority?</text>
    <polygon points="97,364 129,390 97,416 65,390" class="diamond" />
    <text x="97" y="388" class="diamond-label small">Solution</text>
    <text x="97" y="398" class="diamond-label small">Found?</text>
    <polygon points="500,364 532,390 500,416 468,390" class="diamond" />
    <text x="500" y="388" class="diamond-label small">Needs</text>
    <text x="500" y="398" class="diamond-label small">Escalation?</text>

    <text v-for="l in LABELS" :key="l.t + l.x" :x="l.x" :y="l.y" class="edge-label">{{ l.t }}</text>

    <g v-for="b in BOXES" :key="b.label + b.x + b.y">
      <rect :x="b.x" :y="b.y" :width="b.w" :height="b.kind === 'head' ? 32 : STEP_H + (b.kind === 'done' ? 3 : 0)" rx="4"
        class="box" :class="b.kind" />
      <text :x="b.x + b.w / 2" :y="b.y + (b.kind === 'head' ? 20 : 16)" class="box-label" :class="b.kind">{{ b.label }}</text>
    </g>

    <g v-for="(m, i) in marks" :key="i" class="mark" :class="[m.kind, { on: m.on }]">
      <path :d="m.d" pathLength="1" />
      <path v-if="m.tip" :d="m.tip" pathLength="1" class="tip" />
      <path v-if="m.dot" :d="m.dot" pathLength="1" class="dot" />
    </g>
  </svg>
</template>

<style scoped>
.ticket-flow {
  width: 100%;
  height: 100%;
  font-family: var(--slidev-theme-font-sans, Inter, sans-serif);
}
.title {
  fill: var(--temporal-text-strong);
  font-size: 13px;
  font-weight: 600;
  text-anchor: middle;
}
.start { fill: #444ce7; }
.start-label { fill: #fff; font-size: 6px; font-weight: 600; text-anchor: middle; }
.line {
  fill: none;
  stroke: #444ce7;
  stroke-width: 1.4;
}
.head { fill: #444ce7; }
.box {
  fill: var(--temporal-bg-elev);
  stroke: #3b82f6;
  stroke-width: 1.2;
}
.box.head { fill: #1e2340; stroke: #444ce7; }
.box.done { fill: rgba(89, 253, 160, 0.12); stroke: var(--temporal-green); }
.box-label {
  fill: var(--temporal-text-strong);
  font-family: var(--slidev-theme-font-mono, 'Noto Sans Mono', monospace);
  font-size: 9px;
  text-anchor: middle;
}
.box-label.head,
.box-label.strong {
  font-family: var(--slidev-theme-font-sans, Inter, sans-serif);
  font-size: 11px;
  font-weight: 600;
}
.box-label.done {
  font-family: var(--slidev-theme-font-sans, Inter, sans-serif);
  font-size: 8px;
}
.diamond {
  fill: #3a2410;
  stroke: #d97706;
  stroke-width: 1.2;
}
.diamond-label {
  fill: var(--temporal-text-strong);
  font-size: 8px;
  text-anchor: middle;
}
.diamond-label.small { font-size: 6.5px; }
.edge-label {
  fill: #6b74f0;
  font-size: 8px;
  font-weight: 600;
  text-anchor: middle;
}

/* The red marks: drawn in like a pen stroke when their click arrives. */
.mark path {
  fill: none;
  stroke: #ff2d2d;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  /* Hidden outright until drawn: a round cap on a zero-length dash still
     paints a dot. */
  opacity: 0;
  transition: stroke-dashoffset 0.5s ease-out, opacity 0s;
}
.mark.on path { stroke-dashoffset: 0; opacity: 1; }
.mark.x path { stroke-width: 2.2; transition-duration: 0.3s; }
.mark.arrow path { stroke-width: 1.8; }
.mark.question path { stroke-width: 12; transition-duration: 1.1s; }
.mark.arrow .tip { transition-delay: 0.45s; transition-duration: 0.15s; }
.mark.question .dot { transition-delay: 1s; transition-duration: 0.2s; }
</style>
