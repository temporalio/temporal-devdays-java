<!--
  ABOUTME: Nexus in four words, one click each: the caller Workflow, the Service (the menu),
  ABOUTME: the Endpoint (the front desk), the Handler (the kitchen), then one call crossing.

  Two Namespaces side by side. Click 0 shows only the two teams; clicks 1-4 add
  Service, Endpoint, Handler and the handler's Workflow; click 5 sends a call
  across and back. Set `clicks: 5`.
-->
<script setup lang="ts">
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'

const { $clicks } = useSlideContext()
const step = computed(() => Math.min($clicks.value, 5))

const SAY = [
  'Two teams, two Namespaces. Payments needs an answer only Compliance can give',
  'Service: the menu. A Java interface both teams share. Nothing else is shared',
  'Endpoint: the front desk. A name, not an address, that routes to Compliance’s Namespace and Task Queue',
  'Handler: the kitchen. Compliance’s code that serves each call',
  'Here it starts a Workflow Compliance already owns, so the work is durable on their side',
  'One call: across the boundary, retried and waited on by Temporal, result back to the caller',
]
</script>

<template>
  <div class="nexus-map">
    <svg viewBox="0 0 900 330" role="img" aria-label="Nexus: a caller Workflow, a Service, an Endpoint and a Handler">
      <defs>
        <marker id="nm-ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
          <path d="M0 0 L10 5 L0 10z" fill="currentColor" />
        </marker>
      </defs>

      <!-- the two Namespaces -->
      <g class="ns pay">
        <rect x="10" y="30" width="300" height="240" rx="16" />
        <text x="30" y="58" class="ns-label">payments-namespace</text>
        <rect x="40" y="110" width="240" height="70" rx="12" class="node" />
        <text x="160" y="140" class="node-t">PaymentProcessing</text>
        <text x="160" y="162" class="node-s">your Workflow</text>
      </g>
      <g class="ns comp">
        <rect x="590" y="30" width="300" height="240" rx="16" />
        <text x="610" y="58" class="ns-label">compliance-namespace</text>
      </g>

      <!-- 1: the Service, the menu -->
      <g class="part svc" :class="{ on: step >= 1 }">
        <rect x="315" y="20" width="270" height="64" rx="12" />
        <text x="450" y="46" class="mono">ComplianceNexusService</text>
        <text x="450" y="68" class="node-s">Service · the menu · checkCompliance()</text>
      </g>

      <!-- 2: the Endpoint, the front desk -->
      <g class="part ep" :class="{ on: step >= 2 }">
        <rect x="355" y="118" width="190" height="56" rx="12" />
        <text x="450" y="142" class="mono">compliance-endpoint</text>
        <text x="450" y="162" class="node-s">Endpoint · the front desk</text>
        <path d="M280 146 H351" class="link" marker-end="url(#nm-ar)" />
        <path d="M545 146 H616" class="link" marker-end="url(#nm-ar)" />
      </g>

      <!-- 3: the Handler, the kitchen -->
      <g class="part hd" :class="{ on: step >= 3 }">
        <rect x="620" y="110" width="240" height="70" rx="12" class="node" />
        <text x="740" y="140" class="node-t">Handler</text>
        <text x="740" y="162" class="node-s">the kitchen</text>
      </g>

      <!-- 4: the handler starts Compliance's own Workflow -->
      <g class="part wf" :class="{ on: step >= 4 }">
        <path d="M740 180 V203" class="link" marker-end="url(#nm-ar)" />
        <rect x="620" y="206" width="240" height="50" rx="12" class="node" />
        <text x="740" y="236" class="node-t">ComplianceWorkflow</text>
      </g>

      <!-- 5: one call, across and back -->
      <g v-if="step >= 5" class="call">
        <circle r="11" class="dot">
          <animateMotion dur="3.2s" repeatCount="indefinite" path="M285 146 L740 146 L740 231 L740 146 L285 146" />
        </circle>
      </g>
    </svg>
    <p class="say">{{ SAY[step] }}</p>
  </div>
</template>

<style scoped>
.nexus-map { display: grid; gap: 0.4rem; }
svg { width: 100%; height: auto; max-height: 21rem; color: #9a9eff; }
.ns rect { fill: rgba(255, 255, 255, 0.03); stroke-width: 1.5; stroke-dasharray: 7 6; }
.ns.pay rect { stroke: #5b9cff; }
.ns.comp rect { stroke: #b28cff; }
.ns-label { font: 600 14px var(--slidev-code-font-family, monospace); }
.ns.pay .ns-label { fill: #5b9cff; }
.ns.comp .ns-label { fill: #b28cff; }
.ns rect.node { stroke-dasharray: none; }
.node { fill: #18181b; stroke: #3f3f46; stroke-width: 1.5; }
.node-t { font-size: 17px; font-weight: 600; fill: #f4f4f5; text-anchor: middle; }
.node-s { font-size: 12.5px; fill: #a1a1aa; text-anchor: middle; }
.mono { font: 600 14px var(--slidev-code-font-family, monospace); fill: #c4c7ff; text-anchor: middle; }
.part { opacity: 0; transition: opacity 0.45s ease, transform 0.45s ease; transform: translateY(6px); }
.part.on { opacity: 1; transform: none; }
.svc rect, .ep rect { fill: rgba(68, 76, 231, 0.18); stroke: #6e74ff; stroke-width: 2; }
.link { stroke: currentColor; stroke-width: 2; fill: none; }
.dot { fill: #5ee6a8; }
.say { margin: 0; text-align: center; font-size: 1.05rem; opacity: 0.9; min-height: 1.6em; }
</style>
