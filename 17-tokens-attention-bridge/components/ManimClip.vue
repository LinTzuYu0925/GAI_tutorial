<script setup lang="ts">
// 點一下播一段 manim 影片：public/m17/<scene>_<段>.mp4（manim/render.py 產生）。
// 進到這一頁先播第 from 段，每點一下播下一段，播完停在最後一格；
// 投影片 frontmatter 要寫 clicks: to − from。
// 匯出 PNG／PDF、總覽：顯示第 to 段最後一格的 .png。
import { computed, nextTick, ref, watch } from 'vue'
import { useIsSlideActive, useNav, useSlideContext } from '@slidev/client'

const props = withDefaults(defineProps<{
  scene: string
  to: number
  from?: number
  height?: string
  alt: string
}>(), { from: 0, height: '390px' })

const { $clicks, $renderContext } = useSlideContext()
const { isPrintMode } = useNav()
const active = useIsSlideActive()
const base = import.meta.env.BASE_URL
const file = (i: number, ext: string) => `${base}m17/${props.scene}_${i}.${ext}`
const idx = computed(() => Math.min(props.from + $clicks.value, props.to))
const still = computed(() => isPrintMode.value || !['slide', 'presenter'].includes($renderContext.value))
const video = ref<HTMLVideoElement>()

watch([idx, active], async () => {
  if (!active.value || still.value)
    return
  await nextTick()
  const v = video.value
  if (!v)
    return
  v.currentTime = 0
  v.play().catch(() => {})
}, { immediate: true })
</script>

<template>
  <div class="manim-clip" :style="{ height }">
    <img v-if="still" :src="file(to, 'png')" :alt="alt">
    <video v-else ref="video" :key="idx" :src="file(idx, 'mp4')"
      :poster="idx > from ? file(idx - 1, 'png') : undefined"
      muted playsinline preload="auto" :aria-label="alt" />
  </div>
</template>

<style scoped>
.manim-clip { display: flex; justify-content: center; margin-top: 4px; }
.manim-clip img, .manim-clip video { height: 100%; width: auto; border: 1px solid var(--border); border-radius: 8px; background: #fff; }
</style>
