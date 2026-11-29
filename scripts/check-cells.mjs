// Check that a follow-along deck's slides point at its lab notebook cells in the right order.
// Usage: node scripts/check-cells.mjs <deck-dir> [--write]
//
// Reads <deck>/slides.md (<CellRef id="A3" kind="todo">…</CellRef>) and <deck>/materials/src/*.py
// (cell headers "# %% A3"). Fails (exit 1) when:
//   - a CellRef names a cell that is not in the source
//   - a cell is first referenced on an earlier slide than a cell above it in the notebook
//   - a TODO cell has no kind="todo" reference
//   - a code cell is never referenced
// Prints the slide → cell map. --write fills the <!-- cell-map:start/end --> block in outline.md.
import { readFileSync, readdirSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

const dir = process.argv[2]
if (!dir) { console.error('usage: node scripts/check-cells.mjs <deck-dir> [--write]'); process.exit(1) }

// --- slides (same split as slide-order-sync/check-order.cjs) ---
const slideLines = readFileSync(join(dir, 'slides.md'), 'utf8').replace(/\r\n/g, '\n').split('\n')
const blocks = []; let cur = []; let fence = false
for (const l of slideLines) { if (/^```/.test(l)) fence = !fence; if (l === '---' && !fence) { blocks.push(cur); cur = [] } else cur.push(l) }
blocks.push(cur)
const slides = blocks.filter((b) => b.some((l) => /^# /.test(l)))
const refs = [] // { id, kind, page }
slides.forEach((b, i) => {
  const page = i + 1
  for (const m of b.join('\n').matchAll(/<CellRef\s+id="([^"]+)"(?:\s+kind="([^"]+)")?/g)) {
    refs.push({ id: m[1], kind: m[2] || 'run', page })
  }
})

// --- notebook cells (percent source) ---
const srcDir = join(dir, 'materials', 'src')
const cells = [] // { id, todo, file }
for (const f of readdirSync(srcDir).filter((f) => f.endsWith('.py'))) {
  let cell = null
  for (const line of readFileSync(join(srcDir, f), 'utf8').replace(/\r\n/g, '\n').split('\n')) {
    const h = line.match(/^# %% (\S+)\s*$/)
    if (line.startsWith('# %%')) {
      cell = h && /^[SABCD]\d+$/.test(h[1]) ? { id: h[1], todo: false, file: f } : null
      if (cell) cells.push(cell)
      continue
    }
    if (cell && line.trim().startsWith('# >>> TODO')) cell.todo = true
  }
}
const ids = cells.map((c) => c.id)
const failures = []

// 1. every reference names a real cell
for (const r of refs) if (!ids.includes(r.id)) failures.push(`CellRef id="${r.id}" (slide ${r.page}) is not a cell in materials/src/`)

// 2. first references follow notebook order
let lastPage = 0, lastId = ''
for (const c of cells) {
  const first = refs.filter((r) => r.id === c.id).map((r) => r.page)
  if (!first.length) continue
  const p = Math.min(...first)
  if (p < lastPage) failures.push(`${c.id} first appears on slide ${p}, before ${lastId} (slide ${lastPage}); slides must follow notebook order`)
  lastPage = p; lastId = c.id
}

// 3. TODO cells have a kind="todo" reference
for (const c of cells) {
  if (c.todo && !refs.some((r) => r.id === c.id && r.kind === 'todo')) failures.push(`TODO cell ${c.id} has no CellRef kind="todo"`)
}

// 4. every code cell is referenced
for (const c of cells) if (!refs.some((r) => r.id === c.id)) failures.push(`cell ${c.id} is never referenced on a slide`)

// --- map ---
const kindLabel = { run: '跑', todo: '寫', read: '看' }
const rows = cells.map((c) => {
  const rs = refs.filter((r) => r.id === c.id)
  const pages = [...new Set(rs.map((r) => r.page))].join('、') || '—'
  const kind = rs.length ? kindLabel[rs[0].kind] || rs[0].kind : '—'
  return { id: c.id, pages, kind, todo: c.todo }
})
const table = ['| 格 | 投影片 | 動作 | TODO |', '|---|---|---|---|',
  ...rows.map((r) => `| ${r.id} | ${r.pages} | ${r.kind} | ${r.todo ? '是' : ''} |`)].join('\n')
console.log(table)

if (process.argv.includes('--write')) {
  const f = join(dir, 'outline.md')
  const o = readFileSync(f, 'utf8')
  const re = /<!-- cell-map:start -->[\s\S]*?<!-- cell-map:end -->/
  if (!re.test(o)) console.error('outline.md has no cell-map markers; add them where the cell map belongs')
  else { writeFileSync(f, o.replace(re, `<!-- cell-map:start -->\n${table}\n<!-- cell-map:end -->`)); console.log('outline.md cell map updated') }
}

if (failures.length) {
  console.log('\nFAIL')
  for (const f of failures) console.log('  - ' + f)
  process.exit(1)
}
console.log(`\nPASS: ${cells.length} cells, ${refs.length} references, all aligned`)
