import { ref } from 'vue'

// The card a student clicked in a <DragBank>, waiting for a click on a <DropIn> (touch screens have no drag).
export const picked = ref<{ group: string, value: string } | null>(null)
