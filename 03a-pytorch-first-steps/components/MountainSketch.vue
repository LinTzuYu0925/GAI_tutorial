<script setup lang="ts">
// 示意圖：loss 地形上的登山者。碗壁（大局，(y − t)²）＋腳下的大石頭（細節，w·x）。
// 文字大小寫在 inline style（SVG 的 class 字級會被放大）。
withDefaults(defineProps<{ h?: number }>(), { h: 250 })
const uid = Math.random().toString(36).slice(2, 8)
</script>

<template>
  <svg viewBox="0 0 960 300" :style="{ height: h + 'px', width: 'auto', display: 'block', margin: '0 auto' }"
       role="img" aria-label="示意：登山者站在碗形山谷的陡壁上，腳下踩著一塊大石頭；谷底在右邊">
    <defs>
      <marker :id="`ms-a-${uid}`" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M0,0 L10,5 L0,10 z" fill="#2457c5" />
      </marker>
    </defs>

    <!-- 遠山 -->
    <polygon points="0,200 90,110 170,170 260,80 360,160 450,100 540,170 620,120 700,175 800,90 900,160 960,130 960,300 0,300"
             fill="#e8eef6" />
    <polyline points="250,92 260,80 272,94" fill="none" stroke="#fff" stroke-width="5" />
    <polyline points="790,102 800,90 812,104" fill="none" stroke="#fff" stroke-width="5" />

    <!-- 碗形山谷（loss 地形） -->
    <path d="M 0,60 C 150,70 300,180 480,250 C 600,290 700,290 780,250 C 860,210 920,150 960,120 L 960,300 L 0,300 Z"
          fill="#d6e6cf" stroke="#6b8f63" stroke-width="3" />
    <g stroke="#9bb893" stroke-width="2" fill="none">
      <path d="M 120,120 l 14,6" /><path d="M 360,215 l 14,6" /><path d="M 520,270 l 14,3" />
      <path d="M 700,280 l 14,-2" /><path d="M 860,220 l 12,-6" />
    </g>

    <!-- ① 大局：碗壁的坡 -->
    <line x1="300" y1="150" x2="430" y2="212" stroke="#2457c5" stroke-width="4" stroke-dasharray="10 6"
          :marker-end="`url(#ms-a-${uid})`" />
    <text x="40" y="238" fill="#2457c5" style="font-size:19px;font-weight:700">① 大局：整面碗壁很陡</text>
    <text x="40" y="262" fill="#2457c5" style="font-size:15px">(y − t)²：離答案越遠，坡越陡</text>

    <!-- 大石頭 -->
    <path d="M 182,111 C 180,76 214,52 248,56 C 284,60 304,98 292,160 Z" fill="#9aa2ac" stroke="#5d6670" stroke-width="3" />
    <path d="M 205,80 C 215,70 226,66 238,66" fill="none" stroke="#c9ced4" stroke-width="4" stroke-linecap="round" />
    <path d="M 262,92 l 10,16 l -6,14" fill="none" stroke="#5d6670" stroke-width="2" />

    <!-- 登山者（面向下坡） -->
    <g stroke="#374151" stroke-width="3" stroke-linecap="round" fill="none">
      <line x1="239" y1="38" x2="233" y2="57" /><line x1="239" y1="38" x2="246" y2="57" />
      <line x1="239" y1="38" x2="239" y2="20" />
      <line x1="239" y1="26" x2="252" y2="36" /><line x1="254" y1="30" x2="259" y2="58" stroke-width="2" />
    </g>
    <rect x="229" y="20" width="9" height="14" rx="2" fill="#b85c20" />
    <circle cx="239" cy="12" r="7" fill="#374151" />

    <!-- ② 細節：大石頭 -->
    <line x1="300" y1="50" x2="274" y2="68" stroke="#b85c20" stroke-width="2" />
    <text x="306" y="40" fill="#b85c20" style="font-size:19px;font-weight:700">② 細節：腳下有塊大石頭</text>
    <text x="306" y="63" fill="#b85c20" style="font-size:15px">w·x：w 動一點，高度變 x 倍</text>

    <!-- 谷底 -->
    <line x1="600" y1="281" x2="600" y2="236" stroke="#16847a" stroke-width="3" />
    <polygon points="600,236 628,244 600,252" fill="#16847a" />
    <text x="636" y="252" fill="#16847a" style="font-size:17px;font-weight:700">谷底（loss 最小）</text>

    <!-- ③ 相乘 -->
    <rect x="640" y="18" width="300" height="66" rx="10" fill="#fff4e8" stroke="#b85c20" stroke-width="2" />
    <text x="790" y="46" text-anchor="middle" fill="#7a3b12" style="font-size:19px;font-weight:700">③ 腳下真正的坡度 ＝ ① × ②</text>
    <text x="790" y="72" text-anchor="middle" fill="#7a3b12" style="font-size:15px">這就是 w.grad（連鎖律）</text>

    <text x="952" y="294" text-anchor="end" fill="#9ca3af" style="font-size:12px">示意</text>
  </svg>
</template>
