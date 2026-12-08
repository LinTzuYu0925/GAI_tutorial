// Build the student site into _site/ (deployed to GitHub Pages by .github/workflows/pages.yml).
//   _site/index.html            home page: one card per deck, grouped by day
//   _site/<deck>/               the built Slidev deck (slides.print.md: no hostOnly slides, no speaker notes)
//   _site/<deck>/<deck>-lab.zip the deck's materials/ minus site.config.json "deny" (keeps data/ next to the notebook)
// Only git-tracked files go into a zip, so a local build and the CI build ship the same thing.
//
// Usage: node scripts/build-site.mjs                    build every deck (wipes _site/ first)
//        node scripts/build-site.mjs 17-mini 18-mini-gpt rebuild only these decks; others keep their earlier build
//        node scripts/build-site.mjs --no-slides        zips + index only (fast check)
import { readFileSync, writeFileSync, existsSync, readdirSync, mkdirSync, rmSync, cpSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { dirname, join } from 'node:path'
import { tmpdir } from 'node:os'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const cfg = JSON.parse(readFileSync(join(root, 'site.config.json'), 'utf8'))
const out = join(root, '_site')
const slidevBin = join(root, 'node_modules/@slidev/cli/bin/slidev.mjs')
const args = process.argv.slice(2)
const noSlides = args.includes('--no-slides')
const onlyDecks = args.filter(a => !a.startsWith('--'))

const repoUrl = `https://github.com/${cfg.owner}/${cfg.repo}`
const siteBase = cfg.repo.toLowerCase().endsWith('.github.io') ? '/' : `/${cfg.repo}/`
const treeUrl = p => `${repoUrl}/tree/${cfg.branch}/${p}`
const colabUrl = p => `https://colab.research.google.com/github/${cfg.owner}/${cfg.repo}/blob/${cfg.branch}/${p}`

function globToRegExp(glob) {
  let re = ''
  for (let i = 0; i < glob.length; i++) {
    const c = glob[i]
    if (c === '*' && glob[i + 1] === '*') {
      if (glob[i + 2] === '/') { re += '(?:.*/)?'; i += 2 } else { re += '.*'; i++ }
    } else if (c === '*') re += '[^/]*'
    else if (c === '?') re += '[^/]'
    else re += c.replace(/[.+^${}()|[\]\\]/g, '\\$&')
  }
  return new RegExp(`^${re}$`)
}
const matchesAny = (path, globs = []) => globs.some(g => globToRegExp(g).test(path))
const escapeHtml = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')

const allDecks = readdirSync(root).filter(d => /^\d\d[a-z]?-/.test(d) && existsSync(join(root, d, 'slides.md'))).sort()
const unknown = onlyDecks.filter(d => !allDecks.includes(d))
if (unknown.length) { console.error(`Unknown deck(s): ${unknown.join(', ')}`); process.exit(1) }
const inDays = new Set(cfg.days.flatMap(d => d.decks))
for (const d of allDecks) if (!inDays.has(d) && !cfg.decks?.[d]?.hidden) console.warn(`! ${d} is not listed in site.config.json "days"; it gets no card.`)

if (!onlyDecks.length && !noSlides) rmSync(out, { recursive: true, force: true })
mkdirSync(out, { recursive: true })

function deckTitle(deck) {
  const m = readFileSync(join(root, deck, 'slides.md'), 'utf8').match(/^title:\s*(.+)$/m)
  return m ? m[1].trim().replace(/^['"]|['"]$/g, '') : deck
}

// git-tracked files under <deck>/materials/, as paths relative to materials/
function trackedMaterials(deck) {
  const outp = execFileSync('git', ['ls-files', '-z', '--', `${deck}/materials`], { cwd: root, encoding: 'utf8' })
  return outp.split('\0').filter(Boolean).map(p => p.slice(`${deck}/materials/`.length))
}

function zipDir(stageRoot, folder, zipPath) {
  rmSync(zipPath, { force: true })
  if (process.platform === 'win32') execFileSync('C:\\Windows\\System32\\tar.exe', ['-a', '-cf', zipPath, '-C', stageRoot, folder])
  else execFileSync('zip', ['-r', '-q', zipPath, folder], { cwd: stageRoot })
}

const stageRoot = join(tmpdir(), `gai-site-stage-${process.pid}`)
const cards = {}
for (const deck of allDecks) {
  const deckCfg = cfg.decks?.[deck] ?? {}
  if (deckCfg.hidden) continue
  const dir = join(root, deck)
  const pageDir = join(out, deck)
  const tracked = trackedMaterials(deck)
  const notebooks = tracked.filter(p => p.endsWith('.ipynb') && !p.includes('/') && !p.endsWith('-solution.ipynb')).sort()
  // "solution": true ships every -solution.ipynb; a list ships only the named ones (e.g. the lab, not the homework)
  const solutions = !deckCfg.solution ? []
    : tracked.filter(p => p.endsWith('-solution.ipynb') && !p.includes('/')
        && (!Array.isArray(deckCfg.solution) || deckCfg.solution.includes(p))).sort()
  const shipped = tracked.filter(p => !matchesAny(`${deck}/materials/${p}`, cfg.deny)).concat(solutions)

  if (!noSlides && (!onlyDecks.length || onlyDecks.includes(deck))) {
    console.log(`\n=== ${deck}: building slides`)
    let src = 'slides.md'
    if (existsSync(join(dir, 'scripts/make-print.mjs'))) {
      execFileSync(process.execPath, ['scripts/make-print.mjs'], { cwd: dir, stdio: 'inherit' })
      src = 'slides.print.md'
    } else if (/^hostOnly:\s*true/m.test(readFileSync(join(dir, 'slides.md'), 'utf8'))) {
      throw new Error(`${deck}: has hostOnly slides but no scripts/make-print.mjs`)
    }
    rmSync(pageDir, { recursive: true, force: true })
    execFileSync(process.execPath, [slidevBin, 'build', src, '--base', `${siteBase}${deck}/`,
      '--router-mode', 'hash', '--without-notes', '--out', pageDir], { cwd: dir, stdio: 'inherit' })
  }

  let zipName = null
  if (shipped.length) {
    zipName = `${deck}-lab.zip`
    const stage = join(stageRoot, deck)
    rmSync(stage, { recursive: true, force: true })
    for (const p of shipped) {
      mkdirSync(dirname(join(stage, p)), { recursive: true })
      cpSync(join(dir, 'materials', p), join(stage, p))
    }
    mkdirSync(pageDir, { recursive: true })
    zipDir(stageRoot, deck, join(pageDir, zipName))
    console.log(`${deck}: ${zipName} ← ${shipped.length > 8 ? `${shipped.slice(0, 8).join(', ')} … (+${shipped.length - 8})` : shipped.join(', ')}`)
  }
  cards[deck] = { deck, num: deck.match(/^\d\d[a-z]?/)[0], title: deckTitle(deck), notebooks, solutions, zipName,
    hasData: shipped.some(p => p.startsWith('data/') || !/\.(ipynb|py)$/.test(p)) }
}
rmSync(stageRoot, { recursive: true, force: true })

// ---------------------------------------------------------------------------
const cloneAll = `git clone --depth 1 ${repoUrl}.git`
const sparseCmd = deck => `git clone --depth 1 --filter=blob:none --sparse ${repoUrl}.git; cd ${cfg.repo}; git sparse-checkout set ${deck}/materials`
const addCmd = deck => `git sparse-checkout add ${deck}/materials`
const copyBox = (cmd, small = false) =>
  `<div class="cmd${small ? ' small' : ''}"><code>${escapeHtml(cmd)}</code><button type="button" data-copy="${escapeHtml(cmd)}">複製</button></div>`

const cardHtml = c => {
  const mat = `${c.deck}/materials`
  const colab = c.notebooks.map(nb => `<a class="btn colab" href="${colabUrl(`${mat}/${nb}`)}" target="_blank" rel="noopener">在 Colab 開啟${c.notebooks.length > 1 ? `：${escapeHtml(nb)}` : ''}</a>`).join('\n        ')
  const sol = c.solutions.map(nb => `<a class="btn" href="${colabUrl(`${mat}/${nb}`)}" target="_blank" rel="noopener">解答</a>`).join('\n        ')
  return `
    <article class="card">
      <div class="num">單元 ${c.num}</div>
      <h3>${escapeHtml(c.title)}</h3>
      <div class="actions">
        <a class="btn primary" href="${c.deck}/" target="_blank" rel="noopener">看投影片</a>
        ${colab}
        ${c.zipName ? `<a class="btn" href="${c.deck}/${c.zipName}">下載 Lab (.zip)</a>` : ''}
        ${c.zipName ? `<a class="btn" href="${treeUrl(mat)}" target="_blank" rel="noopener">GitHub 資料夾</a>` : ''}
        ${sol}
      </div>
      ${c.zipName ? `<details>
        <summary>用 git 只下載這一堂</summary>
        <p>第一次（會建立 <code>${escapeHtml(cfg.repo)}</code> 資料夾）：</p>
        ${copyBox(sparseCmd(c.deck), true)}
        <p>已經下載過其他單元：在 <code>${escapeHtml(cfg.repo)}</code> 資料夾裡執行</p>
        ${copyBox(addCmd(c.deck), true)}
      </details>` : ''}
    </article>`
}

const dayHtml = cfg.days.map(day => {
  const list = day.decks.filter(d => cards[d]).map(d => cardHtml(cards[d])).join('')
  return list ? `
  <section class="day">
    <h2>${escapeHtml(day.label)}</h2>
    <div class="grid">${list}
    </div>
  </section>` : ''
}).join('')

writeFileSync(join(out, 'index.html'), `<!doctype html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${escapeHtml(cfg.title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;700&family=JetBrains+Mono&display=swap" rel="stylesheet">
<style>
  :root {
    --bg: #ffffff; --surface: #f5f7fa; --text: #172033; --muted-text: #4b5563; --border: #d7dee8;
    --primary: #2457c5; --soft-blue: #eaf1ff; --colab: #e8710a;
    --font-sans: "Noto Sans TC", "Microsoft JhengHei", "PingFang TC", Inter, Arial, sans-serif;
    --font-mono: "JetBrains Mono", Consolas, monospace;
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--text); font-family: var(--font-sans); line-height: 1.6; }
  main { max-width: 1080px; margin: 0 auto; padding: 40px 16px 64px; }
  .eyebrow { color: var(--primary); font-weight: 700; letter-spacing: .08em; font-size: 14px; }
  h1 { font-size: 32px; margin: 4px 0 8px; }
  .lead { color: var(--muted-text); margin: 0 0 24px; }
  code { font-family: var(--font-mono); font-size: .9em; }
  .howto { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; margin-bottom: 36px; }
  .box { background: var(--soft-blue); border: 1px solid var(--border); border-radius: 12px; padding: 16px 20px; }
  .box h2 { font-size: 17px; margin: 0 0 6px; }
  .box p { margin: 6px 0; color: var(--muted-text); font-size: 15px; }
  .cmd { display: flex; gap: 8px; align-items: stretch; margin: 8px 0; }
  .cmd code { flex: 1; min-width: 0; overflow-x: auto; white-space: nowrap; background: #fff; border: 1px solid var(--border); border-radius: 8px; padding: 8px 12px; font-size: 14px; }
  .cmd.small code { font-size: 12.5px; padding: 6px 10px; }
  .day h2 { font-size: 22px; margin: 28px 0 12px; padding-bottom: 6px; border-bottom: 2px solid var(--border); }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 16px; }
  .card { border: 1px solid var(--border); border-radius: 12px; padding: 18px 20px; background: var(--bg); display: flex; flex-direction: column; }
  .num { color: var(--primary); font-weight: 700; font-size: 14px; }
  .card h3 { font-size: 19px; margin: 2px 0 14px; flex: 1; }
  .actions { display: flex; flex-wrap: wrap; gap: 8px; }
  .btn, button { font: inherit; font-size: 14px; border: 1px solid var(--border); border-radius: 8px; padding: 6px 12px; background: var(--surface); color: var(--text); text-decoration: none; cursor: pointer; white-space: nowrap; }
  .btn:hover, button:hover { border-color: var(--primary); }
  .btn.primary { background: var(--primary); border-color: var(--primary); color: #fff; }
  .btn.colab { border-color: var(--colab); color: var(--colab); background: #fff; font-weight: 700; }
  details { margin-top: 12px; font-size: 14px; color: var(--muted-text); }
  details p { margin: 6px 0 2px; }
  summary { cursor: pointer; color: var(--primary); }
</style>
</head>
<body>
<main>
  <div class="eyebrow">生成式AI原理</div>
  <h1>課程投影片與 Lab 筆記本</h1>
  <p class="lead">點「看投影片」開啟該單元（方向鍵換頁）。Lab 有三種拿法，選一種就好：</p>

  <div class="howto">
    <section class="box">
      <h2>① 在 Colab 開啟（最快）</h2>
      <p>點卡片上的「在 Colab 開啟」，登入 Google 後選「執行階段 → 變更執行階段類型 → T4 GPU」。要保留自己的修改，請按「檔案 → 在雲端硬碟中儲存複本」。</p>
      <p>Lab 需要的資料會在筆記本裡自動下載，不用另外上傳。</p>
    </section>
    <section class="box">
      <h2>② 下載 .zip</h2>
      <p>點「下載 Lab (.zip)」，解壓縮後筆記本旁邊就有 <code>data/</code> 等需要的檔案，資料夾結構不要改動。</p>
    </section>
    <section class="box">
      <h2>③ 用 git 下載全部</h2>
      <p>在終端機貼上這行，會建立 <code>${escapeHtml(cfg.repo)}</code> 資料夾，每個單元的 Lab 在 <code>單元/materials/</code>：</p>
      ${copyBox(cloneAll)}
      <p>之後要取得更新：進入該資料夾執行 <code>git pull</code>。沒有 git？<a href="${repoUrl}/archive/refs/heads/${cfg.branch}.zip">下載整個課程 (.zip)</a></p>
    </section>
  </div>
${dayHtml}
</main>
<script>
  for (const b of document.querySelectorAll('[data-copy]')) {
    b.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(b.dataset.copy); b.textContent = '已複製'; }
      catch { b.textContent = '請手動選取'; }
      setTimeout(() => { b.textContent = '複製'; }, 1500);
    });
  }
</script>
</body>
</html>
`)
writeFileSync(join(out, '.nojekyll'), '')
console.log(`\nDone: ${Object.keys(cards).length} decks → _site/  (site base ${siteBase})`)
