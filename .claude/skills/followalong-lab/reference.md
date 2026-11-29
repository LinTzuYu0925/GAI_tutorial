# Worked example: deck 04 (`04-colab-hub-gradio/`)

Use this file as a pattern. Numbers refer to the deck state on 2026-11-29 (33 slides in `slides.md`, 30 printed pages; hostOnly pages 16, 22, 33).

## 1. Cell inventory (`materials/src/lab04-checkpoint-gradio.py`)
| Id | Kind | What | Slide |
|---|---|---|---|
| S1 | 跑 | environment, GPU line | 5 |
| A1 | 跑 | mount Drive, set `CKPT` | 6 |
| A2 | 跑 | `Net`, CIFAR-10, `train_one_epoch`, `evaluate` (from D1-3) | 6 |
| A3 | 寫 (todo) | `save_ckpt(epoch, model, optimizer, history)` | 6 |
| A4 | 寫 (todo) | `load_ckpt(model, optimizer)` → `(start_epoch, history)` | 7 |
| A5 | 看 | `run_training(stop_after)` uses A3 and A4 | 7 |
| A6 | 跑 | `run_training(stop_after=2)`: simulated disconnect | 8 |
| A7 | 跑 | `run_training(stop_after=None)`: prints 「從 epoch 3 接著訓練」 | 8 |
| A8 | 跑 | optional reset `os.remove(CKPT)` | 8 |
| B1 | 跑 | `list_repo_files`, license line | 10 |
| B2 | 寫 (todo) | `est_gb(n_params, nbytes)` | 15 |
| B3 | 看 | `measure(dtype)`: load, peak VRAM, delete | 18, 19 |
| B4 | 跑 | fp32 and fp16 measured against the estimate | 19 |
| C1 | 跑 | 2×8 prediction grid | 20 |
| C2 | 寫 (todo) | `predict(img)` | 21 |
| C3 | 跑 | test `predict` on a gray 800×600 image | 23 |
| C4 | 跑 | `gr.Interface(...).launch(share=True)` | 23 |
| C5 | 跑 | audit: `model.train()`, same image twice | 24 |

Only four TODO cells (A3, A4, B2, C2). Each 寫 cell has a prompt bar on its slide.

## 2. Slide patterns used
- **Map slide** (5): table of cells, opening steps (open in Colab, T4), Specify box (【目標】【限制】【驗收】), S1 bar. Deck 04 once had a table here; it was removed and the slide kept without it.
- **Code page** (6, 7): `codeCopy: false`, `class: code-locked`; the excerpt is the solution code; run bars for A1, A2; prompt bar for A3 (or A4) with the copy text as the instruction.
- **Run page** (8): run bars, and an `.expect` box quoting `materials/outputs/cell-03.txt` (accuracy lines only; the message text differs in the new code).
- **Practice page** (15): `FillIn` table (by-hand estimate), `FillClear`, then the prompt bar for B2. Answer on hostOnly page 16.
- **Result page** (20): `shot` image of the recorded grid (`public/lab04-pred-grid.png`, identical to `materials/outputs/cell-07.png`), caption says which model and that the student's run differs.
- **Write page with a paper table** (21): the paper table and the prompt bar for C2 share one page, the bar is short enough to fit. 22 is the hostOnly answer of the table; 23 is Gradio. If a prompt does not fit beside a long table, move the prompt to its own slide and renumber (`slide-order-sync`), as was done once and later rolled back.
- **Audit page** (24): table of checks with expected answers, cell bar for C5, takeaway naming the common mistake (missing `model.eval()`).

## 3. Output mapping
The slides now quote the full T4 run of 2026-11-29, stored by cell id (`materials/outputs/A6.txt`, `C1.png`…; see `materials/outputs/README.md`). The older run below was recovered from git and moved to `materials/outputs/2026-11-26/`; it shows how to map an old notebook without ids.

Recorded 2026-11-26, Tesla T4, torch 2.14.1+cu130, from commit `43f4cb2` (`git show 43f4cb2:04-colab-hub-gradio/materials/lab04-checkpoint-gradio-solution.ipynb`), old code-cell index → new id:

| Old index | New id | File | Code unchanged? |
|---|---|---|---|
| 0 | S1 | cell-00.txt | yes (comments ignored) |
| 1 | A1 | cell-01.txt | yes |
| 2 | A2 | cell-02.txt | yes |
| 3 | A6 | cell-03.txt | **no**: message text differs |
| 5 | B1 | cell-05.txt | yes |
| 6 | B4 | cell-06.txt | **no** |
| 7 | C1 | cell-07.txt, cell-07.png | yes |
| 8 | C4 | cell-08.txt | **no** (URL expires; not on slides) |

No recorded output for A3, A4, A5, A7, A8, B2, B3, C2, C3, C5: those say 「待 T4 實跑確認」.

## 4. Commands used for deck 04
```bash
python -X utf8 scripts/nb_outputs.py extract <old-solution.ipynb> 04-colab-hub-gradio/materials/outputs
python -X utf8 scripts/nb_outputs.py inject 04-colab-hub-gradio/materials/lab04-checkpoint-gradio-solution.ipynb <old-solution.ipynb> --map 0:S1 1:A1 2:A2 3:A6 5:B1 6:B4 7:C1 8:C4
python -X utf8 scripts/py2nb.py 04-colab-hub-gradio/materials/src/lab04-checkpoint-gradio.py
node scripts/check-cells.mjs 04-colab-hub-gradio --write
node scripts/outline-rows.mjs 04-colab-hub-gradio --write
node .claude/skills/slide-order-sync/check-order.cjs 04-colab-hub-gradio
python -X utf8 scripts/scan-zh.py 04-colab-hub-gradio
```
(Run `check-order.cjs` from inside the deck folder; the path above is for the repo root.)
