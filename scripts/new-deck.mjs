// Create a new deck from templates/deck.
//   npm run new-deck -- 03-vae "VAE 標題" "單元 03"
//   npm run new-deck -- 04-topic "標題" "單元 04" --followalong   (follow-along lab, see followalong-lab skill)
// Copies the template (CLAUDE.md: decks never import from each other, so each deck gets its own copy),
// then fills __DECK__, __TITLE__, __UNIT__ and, for --followalong, __LAB__ (lab04-topic).
// --followalong overlays templates/deck-followalong/ on top of the base copy; only the files that differ live there.
// Run `npm install` at the root afterwards so the workspace picks the deck up.
import { cpSync, existsSync, readdirSync, readFileSync, renameSync, statSync, writeFileSync } from 'node:fs'
import { join, dirname, basename } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const args = process.argv.slice(2)
const followalong = args.includes('--followalong')
const [deck, title = '標題', unit = '單元'] = args.filter((a) => a !== '--followalong')
if (!deck || !/^\d\d[a-z]?-[a-z0-9-]+$/.test(deck)) {
  console.error('usage: npm run new-deck -- NN-kebab-topic ["標題"] ["單元 NN"] [--followalong]')
  process.exit(1)
}
const dest = join(root, deck)
if (existsSync(dest)) { console.error(`${deck} already exists`); process.exit(1) }

cpSync(join(root, 'templates', 'deck'), dest, { recursive: true })
if (followalong) cpSync(join(root, 'templates', 'deck-followalong'), dest, { recursive: true, force: true })

// lab name: 04-colab-hub-gradio -> lab04-colab-hub-gradio
const lab = 'lab' + deck.replace(/^(\d\d[a-z]?)-/, '$1-')
const walk = (d) => readdirSync(d).flatMap((f) => (statSync(join(d, f)).isDirectory() ? walk(join(d, f)) : [join(d, f)]))
const fill = (t) => t.replaceAll('__DECK__', deck).replaceAll('__TITLE__', title).replaceAll('__UNIT__', unit).replaceAll('__LAB__', lab)
for (const f of walk(dest).filter((f) => /\.(md|json|mjs|py)$/.test(f))) {
  const t = readFileSync(f, 'utf8')
  const u = fill(t)
  if (u !== t) writeFileSync(f, u)
}
// rename files whose name carries a placeholder (materials/src/__LAB__.py -> materials/src/lab04-….py)
for (const f of walk(dest).filter((f) => basename(f).includes('__LAB__'))) {
  renameSync(f, join(dirname(f), fill(basename(f))))
}
console.log(`${deck}/ created${followalong ? ` (follow-along lab: materials/src/${lab}.py)` : ''}. Next: npm install (root), then cd ${deck} && npm run dev`)
