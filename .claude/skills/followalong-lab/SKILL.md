---
name: followalong-lab
description: Build or convert a 生成式AI原理 lab so students follow the slides cell by cell (cell ids S1…C5, CellRef bars, copyable agent-prompt bars for write cells, code-locked slides, recorded-output boxes). Use when creating a follow-along deck from the template, converting an existing deck's lab, or rebuilding a lab notebook that already has recorded outputs.
---

# Follow-along Lab Skill

A follow-along lab is a lab where the slide and the notebook cell are the same unit: the slide says which cell to run, write or read, and the student finds that cell by its id. Deck 04 (`04-colab-hub-gradio/`) is the worked example; `reference.md` in this folder has its cell table, slide map and output mapping.

Related: `demo-and-practice` §3c (lab page sequence and follow-along blocks), `slide-order-sync` step 5 (cell check), `slide-review` (rubric). This skill says how to build the pattern; those say what makes it good.

## 0. Before anything: keep recorded outputs
A notebook solution may hold real Colab T4 outputs. Rebuilding it before they were committed destroyed deck 04's outputs once (recovered from git). Git is the store:
1. After a Colab run, **commit the `-solution.ipynb` first**. `py2nb.py` refuses to overwrite a solution whose outputs are not committed; `--force` skips the check only when you mean to throw them away.
2. Extract the outputs for the slides: `python -X utf8 scripts/nb_outputs.py extract <solution.ipynb> <deck>/materials/outputs` (`<id>.txt`, `<id>.png`, `index.json`). These files are what slides cite, not a backup.
3. On rebuild, `py2nb.py` carries outputs over by cell id **only when the code is unchanged** (comments and blank lines ignored). Read its `outputs kept:` and `outputs dropped:` lines.
4. A slide's `.expect` box quotes a file in `materials/outputs/`. A cell with no record says 「待 T4 實跑確認」. Never invent output.
5. To recover an older run: `git show <commit>:<path-to-solution.ipynb> > old.ipynb`, then `nb_outputs.py extract` and, if the new notebook has different cells, `inject … --map OLD:NEW`.

## 1. Pattern
| Piece | What it does | Where |
|---|---|---|
| Cell id | `# %% A3` in the source; student sees `# ▶ A3` on the first line | `scripts/py2nb.py`, `materials/src/<lab>.py` |
| Kinds | `run` 跑（執行）, `todo` 寫（students write it）, `read` 看（read along） | `components/CellRef.vue` |
| Cell bar | `<CellRef id="A3" kind="todo">…</CellRef>`; the badge already says the verb, so the text must not repeat 跑／寫／看 | slides |
| Prompt bar | `<CellRef … kind="todo" prompt>…</CellRef>`: the text is an instruction for an AI agent and gets a copy button. Use it for every 寫 cell; write the text by the `student-agent-prompt` skill. | slides |
| Code-locked page | frontmatter `codeCopy: false` and `class: code-locked`: no copy button, no text selection on code blocks | slide frontmatter, `style.css` |
| Expected-output box | `<div class="expect">…</div>` quoting a file in `materials/outputs/` | slides |
| Answer page | `hostOnly: true` (frontmatter); students never see it | slides |
| Paper table | `FillIn` table for a by-hand step before the code cell; `FillClear` after it | slides |

The student never copies solution code from a slide. A 寫 cell is done by handing the prompt to an agent (or typing it), and the student reads the result line by line. The solution notebook is the fallback when there is no agent quota.

## 2. Workflow
1. **Start from the current state.** Read `slides.md`, the lab source and `outputs/` before editing. Files have been rolled back mid-session before; check what is actually there.
2. **Cell inventory.** Write a table: id, kind (run/todo/read), what it does, owning slide. Keep at most four TODO cells. Ids are `S1` (setup), then `A…`, `B…`, `C…` (and `D…` for a fourth part, as in deck 02) for parts. Order cells as the slides will teach them.
3. **Lab source.** Start from `templates/deck-followalong/materials/src/__LAB__.py` (or `new-deck --followalong`). Each code cell has `# %% ID`; write TODO blocks as `# >>> TODO: hint` … `# <<< TODO`, with a valid placeholder body so the solution compiles. Then `python -X utf8 scripts/py2nb.py <deck>/materials/src/<lab>.py` and read the `outputs` lines.
4. **Slides.** Each slide names its cells in notebook order, with cell bars, prompt bars on every 寫 cell, `codeCopy: false` on code pages, `.expect` boxes from `materials/outputs/`. Speaker notes carry ★/○/△ minutes and 「學員跟做 N 分」. Do not repeat the verb in cell-bar text.
5. **Alignment and order.** `node scripts/check-cells.mjs <deck> --write` (fails on: unknown id, out-of-order first reference, TODO without a `todo` bar, cell never referenced); `node scripts/outline-rows.mjs <deck> --write`; `node .claude/skills/slide-order-sync/check-order.cjs .` (run from the deck folder).
6. **Chinese text.** `python -X utf8 scripts/scan-zh.py <deck>`. Watch for 「代碼」 (use 程式碼), 「程序」, 「數據」, 「信息」.
7. **Build and render.** `npm run build`; `node scripts/make-print.mjs` **before** every export (the print file drops hostOnly pages); one export command for all pages (`npx slidev export slides.print.md --format png --output dist/png`), since each export clears `dist/png`. Check every page for overflow; fix by splitting the slide, not by shrinking text.
8. **CPU logic test (optional).** If torch is installed, run the logic cells in order with stubs for data and models; do not install packages without asking. Say what the stubs replace.
9. **Sync documents.** `outline.md` (slide table, cell map, lab row) and `teaching-plan.md` (time table with 「跟做」 minutes, page references) must match `slides.md`. Page numbers shift whenever a slide is added or removed.
10. **Report honestly.** List what was run and what was not (T4 run, PDF export, CPU test). Cells without recorded output stay 「待 T4 實跑」.

## 3. Pitfalls (from deck 04)
- Rebuilding a solution with uncommitted outputs wiped them. Commit the run first (section 0).
- A recorded output can come from older code. `nb_outputs.py inject` warns when code differs; do not put a message string from old code on a slide when the new code prints something else.
- `slides.print.md` is stale until `make-print.mjs` runs again; export from a stale file shows removed or old slides.
- Overlapping `--range` exports overwrite each other; export the whole deck once.
- Markdown inside an HTML `<div>` needs blank lines around it, or it renders as raw text.
- Removing a slide shifts every later page number, including those in `outline.md` and `teaching-plan.md`.
- (deck 13) `py2nb.py` ignores full-line comments when matching outputs, but **an inline comment change counts as a code change and drops that cell's output**. Edit the `# >>> TODO:` line or a full-line comment instead, and check the kept/dropped list after every rebuild. Dropped text outputs can be restored from `materials/outputs/*.txt`.
- (deck 13) Don't describe what a message or library does without the recorded output: a slide said the error 「會把整張清單印出來」, but the cell printed only the first line. Read `materials/outputs/` before writing the claim.
- (deck 13) Keep `slides.md` and `outline.md` in LF. Mixed CRLF/LF made `check-order` miscount slides; when a script writes them, use `newline='\n'`.
- Extra run time (model download, training) pushes a session over budget. Mark unmeasured times 「待實跑」 instead of guessing.

## 4. Definition of done
- The solution notebook with its run is committed; `py2nb.py` compiles; the outputs lines show what was kept and dropped.
- `check-cells.mjs` PASS; `check-order.cjs` shows no mismatch and non-decreasing eyebrows; `scan-zh.py` clean; `npm run build` passes.
- Every page checked in the PNG render for overflow.
- Every `.expect` box traces to a file in `materials/outputs/`, or says 「待 T4 實跑確認」.
- `outline.md` and `teaching-plan.md` match the slides.
- The final message lists what was run, what was not, and what needs a T4 run.
