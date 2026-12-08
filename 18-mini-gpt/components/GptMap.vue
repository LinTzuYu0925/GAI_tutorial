<script setup lang="ts">
// 今天的地圖（第 7 頁那條路）的縮小版：放在 Open 每一頁的右上角，亮起現在放大的那一塊。
// at：embed | pos | attn | mlp | block | out
defineProps<{ at: string }>()
const parts = [
  { k: 'embed', t: '嵌入' },
  { k: 'pos', t: '＋位置' },
  { k: 'attn', t: '注意力' },
  { k: 'mlp', t: 'MLP' },
  { k: 'out', t: '每個 token 一個分數' },
]
</script>

<template>
  <div class="gpt-map" aria-label="今天的地圖：嵌入、加位置、注意力、MLP（疊 24 層）、每個 token 一個分數">
    <template v-for="(p, i) in parts" :key="p.k">
      <span v-if="p.k === 'attn'" class="bracket" :class="{ on: at === 'block' }">[</span>
      <span class="part" :class="{ on: at === p.k || (at === 'block' && (p.k === 'attn' || p.k === 'mlp')) }">{{ p.t }}</span>
      <span v-if="p.k === 'mlp'" class="bracket" :class="{ on: at === 'block' }">] × 24</span>
      <span v-if="i < parts.length - 1" class="sep">→</span>
    </template>
  </div>
</template>

<style scoped>
.gpt-map { position: absolute; top: 14px; right: 26px; display: flex; align-items: center; gap: 4px; font-size: 13px; color: var(--muted-text); }
.part { border: 1px solid var(--border); border-radius: 5px; padding: 0 6px; background: #fff; }
.part.on { border-color: var(--primary); background: var(--soft-blue); color: var(--primary); font-weight: 700; }
.bracket.on { color: var(--primary); font-weight: 700; }
.sep { color: #9aa3b2; }
</style>
