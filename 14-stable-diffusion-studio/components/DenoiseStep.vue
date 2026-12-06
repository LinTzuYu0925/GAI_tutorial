<script setup lang="ts">
// One denoising step, copied from deck 13 (slide 13, itself from deck 11) and changed for Stable Diffusion
// (deck 14 slide 14): the noise predictor is the U-Net again, and it also gets the text (77 × 768 from
// CLIP's text encoder). The lab's scheduler is DPM-Solver (deterministic: no new noise z), so that branch
// stays faded. The pictures are L11's (示意): SD really works on 4 × 64 × 64 latents (slide 15).
const props = defineProps<{ scheduler?: boolean }>()
const base = import.meta.env.BASE_URL
const img = (f: string) => base + f
const H = props.scheduler ? 340 : 272
</script>

<template>
  <svg :viewBox="`0 0 600 ${H}`" style="width:100%" role="img"
       aria-label="去噪的一步：x_t 和 t、提示詞的文字向量送進 U-Net 猜出雜訊；雜訊乘上 c1 從 x_t 扣掉，再除以 c2，得到稍微乾淨的圖；DPM-Solver 不加新的雜訊 z，得到 x_{t-1}；scheduler 算出 c1 c2 c3">
    <defs>
      <marker id="ds-arr" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto">
        <path d="M0,0 L9,4.5 L0,9 z" fill="var(--muted-text)" />
      </marker>
    </defs>
    <g style="font-size:15px" fill="var(--text)">
      <!-- top row: x_t → − → 稍微乾淨 → ＋ → x_{t-1} -->
      <image :href="img('lab11-run-rev-t100.png')" x="10" y="20" width="90" height="90" style="image-rendering:pixelated" />
      <text x="55" y="128" text-anchor="middle">x_t</text>
      <line x1="104" y1="65" x2="176" y2="65" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#ds-arr)" />
      <circle cx="200" cy="65" r="19" fill="var(--surface)" stroke="var(--muted-text)" stroke-width="2" />
      <text x="200" y="72" text-anchor="middle" style="font-size:24px;font-weight:700">−</text>
      <line x1="221" y1="65" x2="264" y2="65" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#ds-arr)" />
      <text x="243" y="54" text-anchor="middle" :fill="scheduler ? 'var(--secondary)' : 'var(--text)'" style="font-weight:700">÷ c₂</text>
      <image :href="img('lab11-run-rev-t50.png')" x="270" y="20" width="90" height="90" opacity="0.85" style="image-rendering:pixelated" />
      <text x="315" y="128" text-anchor="middle">稍微乾淨</text>
      <line x1="364" y1="65" x2="399" y2="65" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#ds-arr)" />
      <circle cx="422" cy="65" r="19" fill="var(--soft-amber)" stroke="var(--warm-accent)" stroke-width="2" opacity="0.45" />
      <text x="422" y="72" text-anchor="middle" style="font-size:24px;font-weight:700" fill="var(--warm-accent)" opacity="0.45">＋</text>
      <line x1="443" y1="65" x2="474" y2="65" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#ds-arr)" />
      <image :href="img('lab11-run-rev-t50.png')" x="480" y="20" width="90" height="90" style="image-rendering:pixelated" />
      <text x="525" y="128" text-anchor="middle">x<tspan dy="4" style="font-size:11px">t−1</tspan></text>

      <!-- x_t → U-Net → 猜出的雜訊 -->
      <line x1="55" y1="136" x2="55" y2="176" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#ds-arr)" />
      <text x="64" y="162" style="font-size:13px" fill="var(--muted-text)">（還有 t、文字）</text>
      <rect x="6" y="180" width="134" height="64" rx="10" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="2" />
      <text x="73" y="207" text-anchor="middle" style="font-weight:700">U-Net</text>
      <text x="73" y="230" text-anchor="middle" style="font-size:13px" fill="var(--muted-text)">Noise Predicter</text>
      <line x1="140" y1="212" x2="170" y2="212" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#ds-arr)" />
      <image :href="img('noise-eps.png')" x="175" y="187" width="50" height="50" style="image-rendering:pixelated" />
      <text x="200" y="258" text-anchor="middle" style="font-size:13px">猜出的雜訊</text>
      <line x1="200" y1="183" x2="200" y2="88" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#ds-arr)" />
      <text x="208" y="142" :fill="scheduler ? 'var(--secondary)' : 'var(--text)'" style="font-weight:700">× c₁</text>

      <!-- 新的雜訊 z → ＋ : DPM-Solver does not add it -->
      <g opacity="0.4">
        <image :href="img('noise-z.png')" x="397" y="187" width="50" height="50" style="image-rendering:pixelated" />
        <line x1="422" y1="183" x2="422" y2="88" stroke="var(--muted-text)" stroke-width="2" stroke-dasharray="4 4" marker-end="url(#ds-arr)" />
      </g>
      <text x="410" y="258" text-anchor="middle" style="font-size:13px">z：DPM-Solver 不加</text>
      <text x="430" y="142" :fill="scheduler ? 'var(--secondary)' : 'var(--text)'" style="font-weight:700">× c₃ ＝ 0</text>

      <!-- scheduler: where c1, c2, c3 come from -->
      <template v-if="scheduler">
        <rect x="236" y="290" width="190" height="44" rx="10" fill="var(--soft-teal)" stroke="var(--secondary)" stroke-width="2" />
        <text x="331" y="318" text-anchor="middle" style="font-weight:700" fill="var(--secondary)">scheduler：算出 c₁ c₂ c₃</text>
        <path d="M262,290 C258,240 240,200 234,154" fill="none" stroke="var(--secondary)" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#ds-arr)" />
        <path d="M300,290 C268,240 258,140 251,62" fill="none" stroke="var(--secondary)" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#ds-arr)" />
        <path d="M426,312 C484,312 486,176 466,150" fill="none" stroke="var(--secondary)" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#ds-arr)" />
      </template>
    </g>
  </svg>
</template>
