<!--
  ABOUTME: The naive-vs-exhaustive comparison from 01-why-temporal-tickets.md,
  ABOUTME: built up and annotated one click at a time, ending in the scribble-out.

  The code strips, titles, handwritten labels and scribbles are cut from the
  original slides (public/images/why-tickets/naive-vs-exhaustive.jpg and
  scaffolding.jpg, which line up pixel for pixel); the arrows are redrawn so
  they can be drawn in and erased. On each click:

    0  the naive code, its title, "75% Business Logic" and its arrow
    1  erase that; draw "Not Much Scaffolding" and its red arrows
    2  the exhaustive code, its title, "29% Business Logic" and its arrows
    3  erase that; draw "Workflow Scaffolding" and its red arrows
    4  everything but the exhaustive code and its red arrows fades; each block
       of scaffolding is scribbled out, then "I HATE THIS!!!" is written in

    ---
    layout: full-image
    clicks: 4
    ---

    <NaiveVsExhaustive />

  Coordinates are pixels of the original images, 2400 x 1350.
-->
<script setup lang="ts">
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'

const COMPARE = '/images/why-tickets/naive-vs-exhaustive.jpg'
const SCRIBBLED = '/images/why-tickets/scaffolding.jpg'
const BACKGROUND = '/images/why-tickets/naive-vs-exhaustive-bg.png'

type Rect = { x: number; y: number; w: number; h: number }
// A piece of an original image, shown while `from <= clicks <= to`. A piece
// with `reveal` is drawn in by a brush instead of fading: a zigzag for a
// scribble, a straight stroke for handwriting, starting `delay` seconds after
// its click.
type Piece = Rect & {
  from: number
  to: number
  src?: string
  feather?: boolean
  reveal?: { brush: 'zigzag' | 'stroke'; delay: number; duration: number }
}
type Arrow = { from: number; to: number; color: 'red' | 'green'; d: string }

const PIECES: Piece[] = [
  { x: 98, y: 36, w: 269, h: 1278, from: 0, to: 3 },                        // naive code
  { x: 465, y: 112, w: 625, h: 100, from: 0, to: 3, feather: true },        // Naive: 268 LOC
  { x: 522, y: 648, w: 540, h: 92, from: 0, to: 0, feather: true },         // 75% Business Logic
  { x: 515, y: 742, w: 615, h: 92, from: 1, to: 3, feather: true },         // Not Much Scaffolding
  { x: 1144, y: 52, w: 232, h: 1280, from: 2, to: 4 },                      // exhaustive code
  { x: 1488, y: 112, w: 900, h: 100, from: 2, to: 3, feather: true },       // Exhaustive: 1,063 LOC
  { x: 1735, y: 358, w: 590, h: 96, from: 2, to: 2, feather: true },        // 29% Business Logic
  { x: 1718, y: 742, w: 630, h: 96, from: 3, to: 3, feather: true },        // Workflow Scaffolding
  // The scribbles, one band per block of scaffolding, top to bottom.
  { x: 1146, y: 52, w: 236, h: 164, from: 4, to: 4, src: SCRIBBLED, reveal: { brush: 'zigzag', delay: 0.4, duration: 0.45 } },
  { x: 1146, y: 344, w: 236, h: 152, from: 4, to: 4, src: SCRIBBLED, reveal: { brush: 'zigzag', delay: 0.9, duration: 0.45 } },
  { x: 1146, y: 574, w: 236, h: 318, from: 4, to: 4, src: SCRIBBLED, reveal: { brush: 'zigzag', delay: 1.4, duration: 0.6 } },
  { x: 1146, y: 1024, w: 236, h: 310, from: 4, to: 4, src: SCRIBBLED, reveal: { brush: 'zigzag', delay: 2.05, duration: 0.6 } },
  { x: 1712, y: 738, w: 512, h: 96, from: 4, to: 4, src: SCRIBBLED, reveal: { brush: 'stroke', delay: 2.8, duration: 0.7 } }, // I HATE THIS!!!
]

// Each arrow runs from its label to the code, so it draws in that direction.
const ARROWS: Arrow[] = [
  { from: 0, to: 0, color: 'green', d: 'M492,732 C455,722 430,692 384,681' },
  { from: 1, to: 3, color: 'red', d: 'M490,732 C455,600 420,350 382,172' },
  { from: 1, to: 3, color: 'red', d: 'M490,734 C455,870 420,1100 380,1224' },
  { from: 2, to: 2, color: 'green', d: 'M1712,400 C1640,390 1580,350 1530,320 C1480,290 1440,270 1392,268' },
  { from: 2, to: 2, color: 'green', d: 'M1712,400 C1640,410 1580,430 1540,460 C1490,500 1450,530 1392,546' },
  { from: 2, to: 2, color: 'green', d: 'M1712,400 C1640,420 1600,480 1580,580 C1550,720 1500,880 1392,970' },
  { from: 3, to: 4, color: 'red', d: 'M1700,780 C1590,730 1540,520 1500,330 C1480,230 1440,160 1392,134' },
  { from: 3, to: 4, color: 'red', d: 'M1700,780 C1600,750 1560,660 1520,580 C1490,510 1450,440 1392,424' },
  { from: 3, to: 4, color: 'red', d: 'M1700,780 C1620,770 1520,745 1392,745' },
  { from: 3, to: 4, color: 'red', d: 'M1700,782 C1620,820 1560,920 1520,1020 C1490,1100 1440,1160 1392,1182' },
]

// A filled arrowhead at the end of a path, pointing along its last segment.
function head(d: string) {
  const n = d.match(/-?\d+(\.\d+)?/g)!.map(Number)
  const [tx, ty] = n.slice(-2)
  const [cx, cy] = n.slice(-4, -2)
  const len = Math.hypot(tx - cx, ty - cy) || 1
  const ux = (tx - cx) / len, uy = (ty - cy) / len
  const L = 38, W = 18
  const bx = tx - ux * L, by = ty - uy * L
  return `${tx + ux * 8},${ty + uy * 8} ${bx - uy * W},${by + ux * W} ${bx + uy * W},${by - ux * W}`
}

// The path a reveal's brush paints, left to right across its band. A zigzag
// of wide strokes close enough together to leave no gaps, like the scribble
// it uncovers; or one stroke as tall as the band, like a pen writing.
function brush({ x, y, w, h }: Rect, kind: 'zigzag' | 'stroke') {
  if (kind === 'stroke') return { d: `M${x},${y + h / 2} H${x + w}`, width: h }
  const step = 36
  let d = `M${x},${y + h}`
  for (let i = 1, cx = x + step; cx <= x + w + step; i++, cx += step) d += ` L${cx},${i % 2 ? y : y + h}`
  return { d, width: 90 }
}

const { $clicks } = useSlideContext()
const on = (p: { from: number; to: number }) => $clicks.value >= p.from && $clicks.value <= p.to
const pieces = computed(() => PIECES.map((p, i) => ({
  ...p, i, on: on(p),
  brush: p.reveal && brush(p, p.reveal.brush),
  timing: p.reveal && { '--delay': `${p.reveal.delay}s`, '--duration': `${p.reveal.duration}s` },
})))
const arrows = computed(() => ARROWS.map((a, i) => ({ ...a, i, on: on(a), head: head(a.d) })))
</script>

<template>
  <svg class="nve" viewBox="0 0 2400 1350" role="img"
    aria-label="Naive: 268 lines, 75% business logic, not much scaffolding. Exhaustive: 1,063 lines, 29% business logic, the rest workflow scaffolding, scribbled out: I hate this">
    <defs>
      <filter id="nve-feather" x="-10%" y="-30%" width="120%" height="160%">
        <feGaussianBlur stdDeviation="6" />
      </filter>
      <template v-for="p in pieces" :key="p.i">
        <clipPath :id="`nve-clip-${p.i}`">
          <rect :x="p.x" :y="p.y" :width="p.w" :height="p.h" />
        </clipPath>
        <mask v-if="p.feather" :id="`nve-mask-${p.i}`" maskUnits="userSpaceOnUse" x="0" y="0" width="2400" height="1350">
          <rect :x="p.x + 10" :y="p.y + 10" :width="p.w - 20" :height="p.h - 20" fill="#fff" filter="url(#nve-feather)" />
        </mask>
      </template>
    </defs>

    <!-- The originals' background with everything on it taken out, sampled from
         the image itself so the cut-out pieces sit on it seamlessly: a CSS
         colour would render in a different colour profile and show as a box. -->
    <image :href="BACKGROUND" width="2400" height="1350" preserveAspectRatio="none" />

    <g v-for="p in pieces" :key="p.i" class="piece" :class="{ on: p.on, reveal: p.reveal }" :style="p.timing">
      <!-- The brush lives beside its piece so the piece's `on` reaches it. -->
      <mask v-if="p.brush" :id="`nve-brush-${p.i}`" maskUnits="userSpaceOnUse" x="0" y="0" width="2400" height="1350">
        <path :d="p.brush.d" :stroke-width="p.brush.width" pathLength="1" class="brush" />
      </mask>
      <image :href="p.src ?? COMPARE" width="2400" height="1350"
        :clip-path="p.feather ? undefined : `url(#nve-clip-${p.i})`"
        :mask="p.feather ? `url(#nve-mask-${p.i})` : p.brush ? `url(#nve-brush-${p.i})` : undefined" />
    </g>

    <g v-for="a in arrows" :key="a.i" class="arrow" :class="[a.color, { on: a.on }]">
      <path :d="a.d" pathLength="1" />
      <polygon :points="a.head" />
    </g>
  </svg>
</template>

<style scoped>
.nve {
  width: 100%;
  height: 100%;
  display: block;
}
.piece {
  opacity: 0;
  transition: opacity 0.4s ease;
}
.piece.on { opacity: 1; }

/* Revealed pieces are always there; their brush does the showing. */
.piece.reveal { opacity: 1; }
.brush {
  fill: none;
  stroke: #fff;
  stroke-linejoin: round;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  transition: stroke-dashoffset 0.2s;
}
.piece.on .brush {
  stroke-dashoffset: 0;
  transition: stroke-dashoffset var(--duration) linear var(--delay);
}

/* Drawn in like a pen stroke, label to code; erased the same way back. */
.arrow path {
  fill: none;
  stroke-width: 8;
  stroke-linecap: round;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  /* A round cap on a zero-length dash still paints a dot. */
  opacity: 0;
  transition: stroke-dashoffset 0.5s ease-in, opacity 0s 0.5s;
}
.arrow polygon {
  opacity: 0;
  transition: opacity 0.1s;
}
.arrow.on path {
  stroke-dashoffset: 0;
  opacity: 1;
  transition: stroke-dashoffset 0.6s ease-out, opacity 0s;
}
.arrow.on polygon {
  opacity: 1;
  transition: opacity 0.15s 0.55s;
}
.arrow.red path { stroke: #c13b25; }
.arrow.red polygon { fill: #c13b25; }
.arrow.green path { stroke: #8ab26d; }
.arrow.green polygon { fill: #8ab26d; }
</style>
