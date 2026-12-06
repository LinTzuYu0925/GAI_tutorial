<script setup lang="ts">
import { ref } from 'vue'

// Points students at one cell of the lab notebook, e.g.
// <CellRef id="A3" kind="todo" prompt>寫函式 save_ckpt……</CellRef>
// The id must match the "# %% A3" header in materials/src/*.py (checked by scripts/check-cells.mjs).
// prompt: the slide text is an instruction for an AI agent. It gets a copy button.
// Without it, the bar is plain text.
withDefaults(defineProps<{ id: string, kind?: 'run' | 'todo' | 'read', prompt?: boolean }>(), { kind: 'run', prompt: false })
const labels = { run: '跑', todo: '寫', read: '看' } as const

const txt = ref<HTMLElement>()
const label = ref('複製')

async function write(text: string) {
  try {
    await navigator.clipboard.writeText(text)
    return true
  }
  catch {
    const area = document.createElement('textarea')
    area.value = text
    document.body.appendChild(area)
    area.select()
    const ok = document.execCommand('copy')
    area.remove()
    return ok
  }
}

// Text as the student sees it, with <PromptBlank> boxes replaced by what they typed.
function read(node: Node): string {
  if (node.nodeType === Node.TEXT_NODE)
    return (node.textContent ?? '').replace(/[ \t\r\n]+/g, ' ')
  if (node instanceof HTMLBRElement)
    return '\n'
  if (node instanceof HTMLInputElement)
    return node.value.trim() || '（空白）'
  return [...node.childNodes].map(read).join('')
}

async function copy(e: Event) {
  const text = (txt.value ? read(txt.value) : '').split('\n').map(l => l.trim()).join('\n').trim()
  if (await write(text)) label.value = '已複製'
  setTimeout(() => (label.value = '複製'), 1500)
  // A focused button turns off Slidev's arrow keys.
  ;(e.target as HTMLElement).blur()
}
</script>

<template>
  <div class="cellref" :class="[`cellref--${kind}`, { 'cellref--prompt': prompt }]">
    <span class="cellref-badge">▶ 筆記本 {{ id }} · {{ labels[kind] }}</span>
    <span ref="txt" class="cellref-text"><slot /></span>
    <button v-if="prompt" type="button" class="cellref-copy" @click="copy">{{ label }}</button>
  </div>
</template>
