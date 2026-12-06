<script setup lang="ts">
import { computed } from 'vue'
import { getAnswer } from './answerStore'

// Classifier-free guidance on a 2-D plane, interactive (deck 13 slide 20). The given ε_uncond and ε_cond
// are drawn from x_t; every ε the student types into a FillIn with id `${group}.w${w}` (e.g. "(6, 5)")
// is drawn as a new arrow, with ✓ when it equals ε_uncond + w (ε_cond − ε_uncond). Arrows show where x_t
// is pushed (−ε direction); the numbers are illustrative (示意). The grid is 0–8 × 0–6: keep vectors inside.
// <CfgPlane /> uses deck 13's numbers; another deck passes its own, e.g.
// <CfgPlane group="cfg2" :uncond="[1, 2]" :cond="[2, 2]" :rows="[0, 2, 3]" :target="[4, 2]" />
// uncondLabel renames the starting vector, e.g. "ε_neg" for a negative prompt (deck 14).
const props = withDefaults(defineProps<{
  uncond?: number[], cond?: number[], rows?: number[], group?: string, target?: number[], targetLabel?: string, uncondLabel?: string
}>(), { uncond: () => [2, 1], cond: () => [3, 2], rows: () => [0, 1, 4], group: 'cfg', target: () => [6, 5], targetLabel: '跑鞋的圖', uncondLabel: 'ε_uncond' })
const UNCOND = props.uncond
const COND = props.cond
const ROWS = props.rows

const S = 36 // pixels per unit
const O = [40, 262] // where x_t sits
const px = (v: number[]) => [O[0] + v[0] * S, O[1] - v[1] * S]

function parse(s: string): number[] | null {
  const m = s.replace(/[，、]/g, ',').match(/-?\d+(\.\d+)?/g)
  return m && m.length >= 2 ? [Number(m[0]), Number(m[1])] : null
}

const answers = computed(() => ROWS.map((w) => {
  const v = parse(getAnswer(`${props.group}.w${w}`))
  const want = [UNCOND[0] + w * (COND[0] - UNCOND[0]), UNCOND[1] + w * (COND[1] - UNCOND[1])]
  const ok = !!v && Math.abs(v[0] - want[0]) < 1e-6 && Math.abs(v[1] - want[1]) < 1e-6
  return { w, v, ok }
}))

const grid = Array.from({ length: 9 }, (_, i) => i)
const shoe = px(props.target)
</script>

<template>
  <svg viewBox="0 0 360 290" style="width:100%" role="img" :aria-label="`二維平面：x_t 在左下角，灰色箭頭是 ${uncondLabel}（${UNCOND.join(', ')}），藍色箭頭是 ε_cond（${COND.join(', ')}），藍色區域是${targetLabel}；學員填的每一個 ε 都會畫成一支橘色箭頭`">
    <defs>
      <marker id="cp-g" markerUnits="userSpaceOnUse" markerWidth="11" markerHeight="11" refX="9" refY="5.5" orient="auto"><path d="M0,0 L11,5.5 L0,11 z" fill="var(--muted-text)" /></marker>
      <marker id="cp-b" markerUnits="userSpaceOnUse" markerWidth="11" markerHeight="11" refX="9" refY="5.5" orient="auto"><path d="M0,0 L11,5.5 L0,11 z" fill="var(--primary)" /></marker>
      <marker id="cp-w" markerUnits="userSpaceOnUse" markerWidth="11" markerHeight="11" refX="9" refY="5.5" orient="auto"><path d="M0,0 L11,5.5 L0,11 z" fill="var(--warm-accent)" /></marker>
    </defs>
    <g style="font-size:12px">
      <!-- grid -->
      <line v-for="i in grid" :key="`v${i}`" :x1="O[0] + i * S" :y1="O[1]" :x2="O[0] + i * S" :y2="O[1] - 6.6 * S" stroke="#ececec" />
      <line v-for="i in grid.slice(0, 7)" :key="`h${i}`" :x1="O[0]" :y1="O[1] - i * S" :x2="O[0] + 8.6 * S" :y2="O[1] - i * S" stroke="#ececec" />
      <text v-for="i in grid" :key="`tx${i}`" :x="O[0] + i * S" :y="O[1] + 16" text-anchor="middle" fill="var(--muted-text)">{{ i }}</text>
      <text v-for="i in grid.slice(1, 7)" :key="`ty${i}`" :x="O[0] - 10" :y="O[1] - i * S + 4" text-anchor="end" fill="var(--muted-text)">{{ i }}</text>
      <!-- target area -->
      <ellipse :cx="shoe[0]" :cy="shoe[1]" rx="52" ry="34" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="2" opacity="0.9" />
      <text :x="shoe[0]" :y="shoe[1] - 38" text-anchor="middle" fill="var(--primary)" style="font-size:13px;font-weight:700">{{ targetLabel }}</text>
      <!-- given vectors -->
      <line :x1="O[0]" :y1="O[1]" :x2="px(UNCOND)[0]" :y2="px(UNCOND)[1]" stroke="var(--muted-text)" stroke-width="3" marker-end="url(#cp-g)" />
      <text :x="px(UNCOND)[0] + 12" :y="px(UNCOND)[1] + 22" fill="var(--muted-text)" style="font-weight:700">{{ uncondLabel }}</text>
      <line :x1="O[0]" :y1="O[1]" :x2="px(COND)[0]" :y2="px(COND)[1]" stroke="var(--primary)" stroke-width="3" marker-end="url(#cp-b)" />
      <text :x="px(COND)[0] - 44" :y="px(COND)[1] - 8" fill="var(--primary)" style="font-weight:700">ε_cond</text>
      <!-- student's answers -->
      <template v-for="a in answers" :key="a.w">
        <template v-if="a.v">
          <line :x1="O[0]" :y1="O[1]" :x2="px(a.v)[0]" :y2="px(a.v)[1]" stroke="var(--warm-accent)" stroke-width="2.5" stroke-dasharray="6 3" marker-end="url(#cp-w)" />
          <text :x="px(a.v)[0] + 8" :y="px(a.v)[1] + 4" fill="var(--warm-accent)" style="font-size:13px;font-weight:700">w＝{{ a.w }}{{ a.ok ? ' ✓' : '' }}</text>
        </template>
      </template>
      <!-- x_t -->
      <circle :cx="O[0]" :cy="O[1]" r="6" fill="var(--text)" />
      <text :x="O[0] - 8" :y="O[1] - 10" text-anchor="end" fill="var(--text)" style="font-weight:700">x_t</text>
    </g>
  </svg>
</template>
