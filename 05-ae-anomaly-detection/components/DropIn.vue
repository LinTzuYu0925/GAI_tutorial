<script setup lang="ts">
import { computed, ref } from 'vue'
import { clearValueInGroup, getAnswer, setAnswer } from './answerStore'
import { picked } from './dragState'

// A box that takes a card from the <DragBank> of its group (the part of the id before the dot).
const props = defineProps<{ id: string, hint?: string }>()

const group = computed(() => props.id.split('.')[0])
const value = computed(() => getAnswer(props.id))
const over = ref(false)

function place(v: string) {
  clearValueInGroup(group.value, v, props.id) // a card sits in one box only
  setAnswer(props.id, v)
  picked.value = null
}

function drop(e: DragEvent) {
  over.value = false
  if (e.dataTransfer?.getData('application/x-dragbank') !== group.value && picked.value?.group !== group.value)
    return
  const v = e.dataTransfer?.getData('text/plain') || picked.value?.value
  if (v)
    place(v)
}

function click() {
  if (picked.value?.group === group.value)
    place(picked.value.value)
}

function clear(e: Event) {
  setAnswer(props.id, '')
  ;(e.target as HTMLElement).blur()
}
</script>

<template>
  <div
    class="drop-in"
    :class="{ 'drop-in--over': over, 'drop-in--filled': value, 'drop-in--ready': !value && picked?.group === group }"
    @dragover.prevent="over = true"
    @dragleave="over = false"
    @drop.prevent="drop"
    @click="click"
  >
    <span v-if="value" class="drop-in-value">{{ value }}</span>
    <span v-else class="drop-in-hint">{{ hint || '拖一張卡片到這裡' }}</span>
    <button v-if="value" type="button" class="drop-in-x" aria-label="拿回來" @click.stop="clear">×</button>
  </div>
</template>

<style scoped>
.drop-in {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  min-height: 28px;
  padding: 0 6px;
  font-size: 16px;
  background: var(--soft-blue);
  border: 1.5px dashed var(--primary);
  border-radius: 4px;
  cursor: pointer;
}
.drop-in--filled {
  background: #fff;
  border-style: solid;
}
.drop-in--over,
.drop-in--ready {
  background: #fff;
  border-color: var(--warm-accent);
}
.drop-in-hint {
  color: var(--muted-text);
  font-style: italic;
  font-size: 14px;
}
.drop-in-x {
  padding: 0 6px;
  font: inherit;
  color: var(--muted-text);
  background: none;
  border: none;
  cursor: pointer;
}
</style>
