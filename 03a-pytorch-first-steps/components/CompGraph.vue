<script setup lang="ts">
// Computation graph of the deck's running example: y = w·x + b, loss = (y − t)².
// mode="forward"  : values written left to right (what forward records)
// mode="blank"    : backward arrows with "?" (students compute by hand)
// mode="backward" : backward arrows with the gradients (chain rule, node by node)
// Colors follow slide-diagram §5: trainable leaf = blue (model), data = orange (input), op = gray, gradient = teal.
const props = withDefaults(defineProps<{ mode?: 'forward' | 'blank' | 'backward'; fns?: boolean; h?: number }>(), {
  mode: 'forward',
  fns: true,
  h: 230,
})
const back = props.mode !== 'forward'
const uid = Math.random().toString(36).slice(2, 8)
const g = (v: string) => (props.mode === 'backward' ? v : '?')
</script>

<template>
  <svg viewBox="0 0 900 250" class="compgraph" :style="{ maxHeight: h + 'px' }" role="img" aria-label="計算圖：y = w·x + b，loss = (y − t)²">
    <defs>
      <marker :id="`cg-fw-${uid}`" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0,0 L10,5 L0,10 z" fill="#4b5563" />
      </marker>
      <marker :id="`cg-bw-${uid}`" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0,0 L10,5 L0,10 z" fill="#16847a" />
      </marker>
    </defs>

    <!-- forward edges -->
    <g stroke="#4b5563" stroke-width="2" fill="none" :marker-end="`url(#cg-fw-${uid})`">
      <path d="M120,45 L232,88" />
      <path d="M120,135 L232,102" />
      <path d="M298,95 L402,128" />
      <path d="M120,205 L402,150" />
      <path d="M468,140 L562,140" />
      <path d="M520,215 L568,158" />
      <path d="M628,140 L712,140" />
      <path d="M778,140 L812,140" />
    </g>

    <!-- forward values on edges -->
    <g font-size="15" fill="#172033" font-weight="700">
      <text style="font-size:16px" x="335" y="100">w·x = 6</text>
      <text style="font-size:16px" x="485" y="130">y = 7</text>
      <text style="font-size:16px" x="640" y="130">−3</text>
    </g>

    <!-- leaves and data -->
    <g font-size="17" text-anchor="middle">
      <rect x="20" y="22" width="100" height="46" rx="8" fill="#eaf1ff" stroke="#2457c5" stroke-width="2" />
      <text style="font-size:17px" x="70" y="44" font-weight="700" fill="#2457c5">w = 2</text>
      <text style="font-size:13.5px" x="70" y="61" fill="#2457c5">葉節點・要訓練</text>

      <rect x="20" y="112" width="100" height="46" rx="8" fill="#fff2e3" stroke="#b85c20" stroke-width="2" />
      <text style="font-size:17px" x="70" y="134" font-weight="700" fill="#b85c20">x = 3</text>
      <text style="font-size:13.5px" x="70" y="151" fill="#b85c20">資料・不記</text>

      <rect x="20" y="182" width="100" height="46" rx="8" fill="#eaf1ff" stroke="#2457c5" stroke-width="2" />
      <text style="font-size:17px" x="70" y="204" font-weight="700" fill="#2457c5">b = 1</text>
      <text style="font-size:13.5px" x="70" y="221" fill="#2457c5">葉節點・要訓練</text>

      <rect x="470" y="195" width="60" height="40" rx="8" fill="#fff2e3" stroke="#b85c20" stroke-width="2" />
      <text style="font-size:17px" x="500" y="221" font-weight="700" fill="#b85c20">t = 10</text>
    </g>

    <!-- operation nodes -->
    <g font-size="20" text-anchor="middle" font-weight="700" fill="#172033">
      <circle cx="265" cy="95" r="32" fill="#f5f7fa" stroke="#9aa5b4" stroke-width="2" /><text style="font-size:20px" x="265" y="102">×</text>
      <circle cx="435" cy="140" r="32" fill="#f5f7fa" stroke="#9aa5b4" stroke-width="2" /><text style="font-size:20px" x="435" y="147">+</text>
      <circle cx="595" cy="140" r="32" fill="#f5f7fa" stroke="#9aa5b4" stroke-width="2" /><text style="font-size:20px" x="595" y="147">−</text>
      <circle cx="745" cy="140" r="32" fill="#f5f7fa" stroke="#9aa5b4" stroke-width="2" /><text style="font-size:20px" x="745" y="147">( )²</text>
      <rect x="815" y="118" width="78" height="44" rx="8" fill="#ffffff" stroke="#172033" stroke-width="2.5" />
      <text style="font-size:15px" x="854" y="137">loss</text>
      <text style="font-size:15px" x="854" y="155">= 9</text>
    </g>

    <!-- grad_fn names under the ops -->
    <g v-if="fns" font-size="11.5" text-anchor="middle" fill="#4b5563" font-family="Consolas, monospace">
      <text style="font-size:13px" x="265" y="142">MulBackward0</text>
      <text style="font-size:13px" x="435" y="187">AddBackward0</text>
      <text style="font-size:13px" x="595" y="187">SubBackward0</text>
      <text style="font-size:13px" x="745" y="187">PowBackward0</text>
    </g>

    <!-- backward: gradients flow right to left -->
    <g v-if="back">
      <g stroke="#16847a" stroke-width="2.2" fill="none" stroke-dasharray="6 4" :marker-end="`url(#cg-bw-${uid})`">
        <path d="M812,105 C780,70 640,70 612,100" />
        <path d="M570,108 C540,80 480,80 455,106" />
        <path d="M410,118 C370,40 330,30 298,62" />
        <path d="M238,72 C200,20 150,15 124,28" />
        <path d="M410,166 C330,250 200,250 124,222" />
      </g>
      <g font-size="14.5" font-weight="700" fill="#16847a" text-anchor="middle">
        <text style="font-size:16px" x="712" y="66">∂loss/∂(y−t) = 2·(−3) = {{ g('−6') }}</text>
        <text style="font-size:16px" x="512" y="72">∂loss/∂y = {{ g('−6') }}</text>
        <text style="font-size:16px" x="400" y="30">∂loss/∂(w·x) = {{ g('−6') }}</text>
        <text style="font-size:16px" x="180" y="12">∂loss/∂w = {{ g('−6') }}·x = {{ g('−18') }}</text>
        <text style="font-size:16px" x="275" y="214">∂loss/∂b = {{ g('−6') }}</text>
      </g>
    </g>
  </svg>
</template>

<style scoped>
.compgraph { width: 100%; height: auto; display: block; margin: 0 auto; }
text { font-family: var(--font-sans); }
</style>
