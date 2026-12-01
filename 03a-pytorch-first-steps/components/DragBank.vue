<script setup lang="ts">
import { computed } from 'vue'
import { valuesInGroup } from './answerStore'
import { picked } from './dragState'

// A row of cards students drag into <DropIn> boxes of the same group (ids "group.item").
// <DragBank group="ae" :options="['還原成原大小', '每片板子一個分數']" />
// Click a card, then click a box, does the same without dragging. A placed card leaves the bank;
// the × on its box sends it back.
const props = defineProps<{ group: string, options: string[] }>()

const left = computed(() => {
  const used = valuesInGroup(props.group)
  return props.options.filter(o => !used.includes(o))
})

function start(e: DragEvent, value: string) {
  e.dataTransfer?.setData('text/plain', value)
  e.dataTransfer?.setData('application/x-dragbank', props.group)
  picked.value = { group: props.group, value }
}

function pick(e: Event, value: string) {
  const same = picked.value?.group === props.group && picked.value.value === value
  picked.value = same ? null : { group: props.group, value }
  // A focused button turns off Slidev's arrow keys.
  ;(e.target as HTMLElement).blur()
}
</script>

<template>
  <div class="drag-bank">
    <span class="drag-bank-label">拖到格子裡（或先點卡片，再點格子）：</span>
    <button
      v-for="o in left"
      :key="o"
      type="button"
      class="drag-card"
      :class="{ 'drag-card--picked': picked?.group === group && picked.value === o }"
      draggable="true"
      @dragstart="start($event, o)"
      @dragend="picked = null"
      @click="pick($event, o)"
    >
      {{ o }}
    </button>
    <span v-if="!left.length" class="drag-bank-done">全部放好了；按格子右邊的 × 可以拿回來</span>
  </div>
</template>

<style scoped>
.drag-bank {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  min-height: 34px;
  margin: 4px 0;
  font-size: 15px;
  color: var(--muted-text);
}
.drag-card {
  padding: 3px 12px;
  font: inherit;
  font-size: 16px;
  color: var(--text);
  background: #fff;
  border: 1.5px solid var(--primary);
  border-radius: 999px;
  cursor: grab;
  box-shadow: 0 1px 2px rgba(23, 32, 51, 0.15);
}
.drag-card--picked {
  background: var(--soft-blue);
  outline: 2px solid var(--primary);
}
.drag-bank-done {
  font-style: italic;
}
</style>
