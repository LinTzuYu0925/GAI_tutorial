<script setup lang="ts">
import { computed } from 'vue'
import { getAnswer, setAnswer } from './answerStore'

// A box inside <PromptBox> where the student pastes a long text (a README section, an error message).
// PromptBox copies what was pasted, on its own lines, in place of this box.
const props = defineProps<{
  id: string
  hint: string
}>()

const text = computed({
  get: () => getAnswer(props.id),
  set: value => setAnswer(props.id, value),
})

// Slidev ignores its arrow keys while a textarea has focus; Esc gives focus back.
function release(e: Event) {
  (e.target as HTMLElement).blur()
}
</script>

<template>
  <textarea
    v-model="text"
    class="prompt-paste"
    rows="2"
    autocomplete="off"
    spellcheck="false"
    :placeholder="hint"
    :aria-label="hint"
    @keydown.esc="release"
  />
</template>

<style scoped>
.prompt-paste {
  display: block;
  width: 100%;
  margin: 4px 0;
  padding: 3px 8px;
  font: inherit;
  font-size: 13px;
  line-height: 1.35;
  color: var(--text);
  background: #fff;
  border: 1px dashed var(--primary);
  border-radius: 4px;
  outline: none;
  resize: vertical;
}
.prompt-paste::placeholder {
  color: var(--muted-text);
  font-style: italic;
  opacity: 1;
}
.prompt-paste:focus {
  border-style: solid;
}
</style>
