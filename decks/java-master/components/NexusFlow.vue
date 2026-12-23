<!--
  ABOUTME: Two teams and what Temporal provides between them, one click per step. Set `clicks: 4`.
  ABOUTME: Ownership first (each team, its Namespace, its code), then the call, then Temporal's part.

  The one Deck file allowed to name another SDK language (scripts/verify-content.sh
  excludes it): the two teams are tagged with different languages to show that
  Nexus callers and handlers need not share one.

  Click 0: two teams, two Namespaces, a wall. 1: shipping publishes a contract.
  2: Temporal bridges them with an Endpoint. 3: orders calls, shipping's
  Workflow does the work, the result comes back (looping). 4: what Temporal
  provides in the middle lights up, one chip at a time.
-->
<script setup lang="ts">
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'
import TemporalIcon from './TemporalIcon.vue'

const SAY = [
  'Two teams, each in its own Namespace. Neither can reach into the other',
  'Shipping publishes a contract: what you can ask for, not how it is done',
  'Temporal connects them through an Endpoint',
  'Orders calls it like a method. Shipping’s own Workflow does the work',
  'Everything in the middle is Temporal’s job, not yours',
]

const PROVIDES = [
  { icon: 'connection', text: 'Routing' },
  { icon: 'temporal-retry', text: 'Retries' }  /* Retry Policy */,
  { icon: 'stopwatch', text: 'Timeouts' },
  { icon: 'lock', text: 'Access control' },
  { icon: 'temporal-persistence', text: 'Durable results' },
  { icon: 'link', text: 'Linked in the UI' },
]

const { $clicks } = useSlideContext()
const step = computed(() => Math.min($clicks.value, SAY.length - 1))

function chipX(i: number) { return 352 + (i % 2) * 142 }
function chipY(i: number) { return 176 + Math.floor(i / 2) * 36 }
</script>

<template>
  <figure class="nexus">
    <svg viewBox="0 0 980 300" role="img" aria-label="The orders team calls the shipping team through Temporal Nexus; Temporal provides routing, retries, timeouts, access control, durable results and UI links">
      <!-- Orders team -->
      <rect x="10" y="10" width="300" height="280" rx="14" class="team orders" />
      <TemporalIcon svg name="user-group" :x="30" :y="24" :size="18" class="ic team-ic orders-ic" />
      <text x="56" y="38" class="team-label">Orders team</text>
      <text x="30" y="58" class="ns-label">orders Namespace</text>
      <g class="lang java">
        <rect x="212" y="22" width="84" height="26" rx="13" />
        <TemporalIcon svg name="java-color" :x="224" :y="27" :size="16" />
        <text x="246" y="40">Java</text>
      </g>
      <g class="pill wf">
        <rect x="55" y="97" width="210" height="36" rx="18" />
        <TemporalIcon svg primitive="Workflow" :x="100" :y="107" :size="16" class="ic wf-ic" />
        <text x="124" y="120">OrderWorkflow</text>
      </g>
      <g class="pill result" :class="{ on: step >= 3 }">
        <rect x="55" y="150" width="210" height="30" rx="15" />
        <TemporalIcon svg name="check-circle" :x="104" :y="157" :size="16" class="ic wf-ic" />
        <text x="128" y="170">order shipped</text>
      </g>
      <text x="160" y="272" text-anchor="middle" class="owner">you write this</text>

      <!-- Shipping team -->
      <rect x="670" y="10" width="300" height="280" rx="14" class="team shipping" />
      <TemporalIcon svg name="user-group" :x="690" :y="24" :size="18" class="ic team-ic shipping-ic" />
      <text x="716" y="38" class="team-label">Shipping team</text>
      <text x="690" y="58" class="ns-label">shipping Namespace</text>
      <g class="lang python">
        <rect x="862" y="22" width="94" height="26" rx="13" />
        <TemporalIcon svg name="python-color" :x="873" :y="27" :size="16" />
        <text x="895" y="40">Python</text>
      </g>
      <g class="pill handler">
        <rect x="715" y="97" width="210" height="36" rx="18" />
        <TemporalIcon svg primitive="Nexus Service" :x="752" :y="107" :size="16" class="ic nexus-ic" />
        <text x="776" y="120">ShippingService</text>
      </g>
      <line x1="820" y1="133" x2="820" y2="170" class="spawn" :class="{ on: step >= 3 }" />
      <g class="pill wf shipment" :class="{ on: step >= 3 }">
        <rect x="715" y="170" width="210" height="36" rx="18" />
        <TemporalIcon svg primitive="Workflow" :x="747" :y="180" :size="16" class="ic wf-ic" />
        <text x="771" y="193">ShipmentWorkflow</text>
        <rect x="735" y="214" width="170" height="7" rx="3.5" class="bar-bg" />
        <rect x="735" y="214" height="7" rx="3.5" class="bar" :class="{ running: step >= 3 }" />
      </g>
      <text x="820" y="272" text-anchor="middle" class="owner">they write this</text>

      <!-- The wall, gone once Temporal bridges the teams. -->
      <g class="wall" :class="{ gone: step >= 2 }">
        <line x1="490" y1="70" x2="490" y2="280" />
        <TemporalIcon svg name="xmark-circle-solid" :x="477" :y="162" :size="26" class="ic wall-ic" />
      </g>

      <!-- The contract, published by shipping, shared by both. -->
      <g class="contract" :class="{ on: step >= 1 }">
        <rect x="390" y="8" width="200" height="50" rx="8" />
        <TemporalIcon svg name="book" :x="433" :y="16" :size="14" class="ic contract-ic" />
        <text x="453" y="27" class="contract-label">THE CONTRACT</text>
        <text x="490" y="48" text-anchor="middle">ShippingService.ship()</text>
      </g>

      <!-- Temporal's part. -->
      <g class="temporal" :class="{ on: step >= 2 }">
        <rect x="335" y="66" width="310" height="224" rx="14" class="band" />
        <line x1="265" y1="115" x2="715" y2="115" class="track" />
        <rect x="395" y="96" width="190" height="38" rx="10" class="endpoint" />
        <TemporalIcon svg primitive="Nexus Endpoint" :x="420" :y="106" :size="18" class="ic nexus-ic" />
        <text x="446" y="120" class="endpoint-text">Nexus Endpoint</text>
        <text x="490" y="282" text-anchor="middle" class="owner temporal-owner">Temporal provides this</text>
      </g>
      <g
        v-for="(chip, i) in PROVIDES"
        :key="chip.text"
        class="chip"
        :class="{ on: step >= 4 }"
        :style="{ transitionDelay: step >= 4 ? `${i * 0.25}s` : '0s' }"
      >
        <rect :x="chipX(i)" :y="chipY(i) - 13" width="134" height="27" rx="13.5" />
        <TemporalIcon svg :name="chip.icon" :x="chipX(i) + 12" :y="chipY(i) - 7" :size="14" class="ic chip-ic" />
        <text :x="chipX(i) + 32" :y="chipY(i) + 5">{{ chip.text }}</text>
      </g>

      <!-- The call and its result, looping from click 3. -->
      <g v-if="step >= 3" class="packet req"><rect x="-48" y="-12" width="96" height="24" rx="12" /><text text-anchor="middle" y="4">ship(o-1)</text></g>
      <g v-if="step >= 3" class="packet res"><rect x="-40" y="-12" width="80" height="24" rx="12" /><text text-anchor="middle" y="4">done</text></g>
    </svg>

    <figcaption>{{ SAY[step] }}</figcaption>
  </figure>
</template>

<style scoped>
.nexus { margin: 0.2rem 0 0; display: flex; flex-direction: column; gap: 0.6rem; }
svg { width: 100%; height: auto; overflow: visible; }
text { font-size: 14px; fill: var(--temporal-text-strong); }

.team { stroke-width: 1.5; }
.team.orders { fill: color-mix(in srgb, var(--temporal-cyan) 7%, transparent); stroke: var(--temporal-cyan); }
.team.shipping { fill: color-mix(in srgb, var(--temporal-lavender) 7%, transparent); stroke: var(--temporal-lavender); }
.team-label { font-size: 16px; font-weight: 700; }
.ns-label { font-size: 11px; fill: var(--temporal-text-muted); letter-spacing: 0.06em; text-transform: uppercase; }
/* Each team picks its own SDK: the contract is all they share. */
.lang rect { fill: var(--temporal-bg-elev); stroke-width: 1.2; }
.lang.java rect { stroke: var(--temporal-cyan); }
.lang.python rect { stroke: var(--temporal-lavender); }
.lang text { font-size: 12.5px; font-weight: 600; }
.owner { font-size: 12px; fill: var(--temporal-text-muted); font-style: italic; }
.temporal-owner { fill: var(--temporal-magenta); font-style: normal; font-weight: 600; letter-spacing: 0.04em; }

.pill rect:first-child { stroke-width: 1.5; fill: var(--temporal-bg-elev); }
.pill.wf rect:first-child { stroke: var(--temporal-green); }
.pill.handler rect { stroke: var(--temporal-lavender); }
.pill.result rect { fill: color-mix(in srgb, var(--temporal-green) 14%, var(--temporal-bg-elev)); stroke: var(--temporal-green); }
.pill.result, .pill.shipment, .spawn { opacity: 0; transition: opacity 0.4s ease; }
.pill.result.on { opacity: 1; transition-delay: 2.6s; }
.pill.shipment.on, .spawn.on { opacity: 1; transition-delay: 0.9s; }
.spawn { stroke: var(--temporal-lavender); stroke-width: 1.5; stroke-dasharray: 4 4; }
.bar-bg { fill: var(--temporal-border); }
.bar { fill: var(--temporal-yellow); width: 0; }
.bar.running { animation: work 4s ease-in-out infinite; }
@keyframes work {
  0%, 22% { width: 0; fill: var(--temporal-yellow); }
  55% { width: 170px; fill: var(--temporal-yellow); }
  60%, 100% { width: 170px; fill: var(--temporal-green); }
}

.wall line { stroke: var(--temporal-red); stroke-width: 3; stroke-dasharray: 8 6; }
.ic { color: var(--temporal-text-strong); }
.team-ic.orders-ic { color: var(--temporal-cyan); }
.team-ic.shipping-ic { color: var(--temporal-lavender); }
.wf-ic { color: var(--temporal-green); }
.nexus-ic, .chip-ic { color: var(--temporal-magenta); }
.wall-ic { color: var(--temporal-red); }
.contract-ic { color: var(--temporal-yellow); }
.wall { transition: opacity 0.4s ease; }
.wall.gone { opacity: 0; }

/* The contract slides in from the shipping side. */
.contract { opacity: 0; transform: translateX(300px); transition: opacity 0.5s ease, transform 0.7s cubic-bezier(0.34, 1.3, 0.64, 1); }
.contract.on { opacity: 1; transform: translateX(0); }
.contract rect { fill: color-mix(in srgb, var(--temporal-yellow) 14%, var(--temporal-bg-elev)); stroke: var(--temporal-yellow); stroke-width: 1.5; }
.contract-label { font-family: inherit !important; font-size: 10.5px !important; font-weight: 700; letter-spacing: 0.1em; fill: var(--temporal-yellow) !important; }
.contract text { font-family: var(--slidev-code-font-family, ui-monospace, monospace); font-size: 13px; }

.temporal { opacity: 0; transition: opacity 0.5s ease; }
.temporal.on { opacity: 1; }
.band { fill: color-mix(in srgb, var(--temporal-magenta) 6%, transparent); stroke: var(--temporal-magenta); stroke-width: 1.5; stroke-dasharray: 6 4; }
.track { stroke: var(--temporal-magenta); stroke-width: 1.5; stroke-dasharray: 3 5; opacity: 0.7; }
.endpoint { fill: color-mix(in srgb, var(--temporal-magenta) 18%, var(--temporal-bg-elev)); stroke: var(--temporal-magenta); stroke-width: 1.5; }
.endpoint-text { font-weight: 600; }

.chip { opacity: 0; transform: translateY(8px); transition: opacity 0.35s ease, transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1); }
.chip.on { opacity: 1; transform: translateY(0); }
.chip rect { fill: var(--temporal-bg-elev); stroke: var(--temporal-magenta); stroke-width: 1.2; }
.chip text { font-size: 12.5px; }

.packet text { font-size: 12px; font-family: var(--slidev-code-font-family, ui-monospace, monospace); fill: var(--temporal-bg); font-weight: 600; }
.packet.req rect { fill: var(--temporal-yellow); }
.packet.res rect { fill: var(--temporal-green); }
.packet { opacity: 0; }
.packet.req { animation: go 4s ease-in-out infinite; }
.packet.res { animation: back 4s ease-in-out infinite; }
@keyframes go {
  0% { opacity: 0; transform: translate(330px, 80px); }
  5% { opacity: 1; }
  20% { opacity: 1; transform: translate(650px, 80px); }
  24%, 100% { opacity: 0; transform: translate(650px, 80px); }
}
@keyframes back {
  0%, 60% { opacity: 0; transform: translate(650px, 80px); }
  65% { opacity: 1; }
  82% { opacity: 1; transform: translate(330px, 80px); }
  86%, 100% { opacity: 0; transform: translate(330px, 80px); }
}

figcaption { font-size: 1.15rem; color: var(--temporal-text-strong); min-height: 1.6em; text-align: center; }
</style>
