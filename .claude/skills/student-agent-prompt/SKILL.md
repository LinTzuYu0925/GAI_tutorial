---
name: student-agent-prompt
description: How to write the copyable AI-agent prompt on a 寫 (todo) cell bar in the 生成式AI原理 course, so the student can read it as a plain-language plan of the code and the agent writes exactly the intended lines. Use every time a slide gets a `<CellRef kind="todo" prompt>` bar, or an existing prompt is revised.
---

# Student Agent Prompt Skill

A 寫 cell is done by handing the slide's prompt to an AI agent. The prompt has **two readers**:

1. **The student** reads it first. It must read like the plan of the code in plain words, so the student knows what each line will do *before* the agent writes it, and can check the result.
2. **The agent** must produce exactly the intended lines: the same variable names, the same formula, nothing extra.

**Minimum code** (instructor, 2026-12-07): the prompt is not the answer key. Do not paste whole lines of code. Give the agent only what it cannot guess: the variable names, the given names to reuse, the function to call, a formula that is not derivable, and any gotcha.

**Written as the student would type it** (instructor, 2026-12-07): if the student could write the prompt themselves, phrase it the way *they* would, with only words and names they already know from the slides or earlier cells. Do not put in API details the student could not have known (`generator=torch.manual_seed(SEED)`, `output_type="np"`, `.images`); describe the intent instead and let the agent pick the call: 「用 SEED 固定圖片生成的隨機性」「輸出成 numpy 陣列」「存生成的圖片」. Names the notebook already defines (`SEED`, `STEPS`, `labels`) are fine. When the slide just taught a name (deck 13 p8 → `get_label_ids`), make it a `<PromptBlank>` the student fills instead of printing it.

Decided with the instructor on 2026-12-06 (deck 11 C2), revised 2026-12-07. Related: `followalong-lab` (the CellRef pattern), `demo-and-practice`.

## 1. Shape

```
在 C2 格的 TODO 寫「訓練的一步」：（一句話說這幾行合起來在做什麼）一步一行，存成冒號前的變數名稱。
1. t：每張圖隨機挑一個步數，0～T−1 的整數（torch.randint，放在 device 上）
2. eps：和 x0 一樣大的隨機雜訊（torch.randn_like）
3. …
規則：只改 C2 的 TODO；只用上面列出的變數名稱；不要加 import；每行上面加一行中文註解，寫這個變數的意思和 shape（B＝128）。
```

| Part | Rule |
|---|---|
| Opening line | Which cell, then in 「」 the goal of the lines as a whole, in the words the slide uses (「訓練的一步」, 「取樣的一步」); end with 「一步一行，存成冒號前的變數名稱。」 |
| Numbered steps | **One step = one variable = one line of code.** Format: `N. 變數：白話意思（關鍵名稱）`. The plain meaning comes first (for the student); in parentheses, only the function or given names the agent needs (`torch.randint`, `F.mse_loss`, `scheduler.step`, `.sample`). A formula that cannot be guessed is written once, in plain operators with the given names (`sab[t] × x0 ＋ s1mab[t] × eps`; `c₁ ＝ betas[t] / sqrt_1mab[t]`). |
| Names | Use the same names as the slide diagram and the notebook (`x0`, `x_t`, `eps`, `eps_pred`). Name every given variable the agent must reuse (`sab`, `s1mab`, `T`) instead of letting it recompute them. |
| Gotchas | Put a needed detail in parentheses on the step that needs it, e.g. 「（`.view(-1, 1, 1, 1)` 才能和整張圖相乘）」. |
| Rules line | Always: only change this cell's TODO; only the listed names; no new imports. Then the comment request: a Chinese comment per line with meaning and shape. |
| Check line (optional) | What the cell should print when it is right, and 「不對就說明錯在哪裡，不要硬改數字」. |

## 2. Rules

- **At most 6 steps.** More means the cell does too much: split the cell.
- The plain meaning must make sense without the code. Read the prompt aloud with every `→ …` part covered; if the student could not explain the step, rewrite it.
- Introduce no concept in the prompt that the slides have not taught. The prompt repeats the slide's story; it never adds to it.
- No full lines of code. A formula appears once, in the step that uses it, with the notebook's names (`sab[t] × x0 ＋ s1mab[t] × eps`), not as LaTeX.
- Check that the agent still has enough: every name it must use is in the prompt, and each step has only one reasonable line of code.
- No vague verbs (「處理」「優化」「完成」). Say what is computed and stored.
- Traditional Chinese, Taiwan vocabulary; code, variable and API names stay as they are.
- The solution notebook's TODO block must match the prompt line for line: same order, same names. If you change one, change the other. The solution keeps the same `# TODO：…` line as the student notebook (`py2nb.py` does this).

## 2b. Fill-in prompts (deck 13 A1/A2)
When the previous slide had students find the answers (pipeline name, model id, precision, method, argument), the prompt is a template with a `<PromptBlank>` for each one:

```html
<CellRef id="A1" kind="todo" prompt>在 A1 格，import <PromptBlank id="try.a1-pipe" hint="pipeline 名稱" /> pipeline。用這個 pipeline 從 Hugging Face 下載 <PromptBlank id="try.a1-model" hint="模型變數" /> 模型，精度設成 <PromptBlank id="try.a1-dtype" hint="精度" />，再搬到 <PromptBlank id="try.a1-gpu" hint="?" />PU 上，存成 pipe。<br>
規則：只改 A1 的兩個 TODO；不要加別的 import；每行上面加一行中文註解。</CellRef>
```

- A short cell can use one or two sentences instead of numbered steps; the rules line stays.
- Hints name the kind of answer (「pipeline 名稱」), never the answer itself. Put the answers in the speaker notes.
- The copy button reads the typed values (`CellRef.vue` `read()` walks the DOM, so `<input>` → its value, or 「（空白）」). In `templates/deck/` since 2026-12-07; decks made earlier keep the old `innerText` copy until their `CellRef.vue` is replaced.

## 3. Rendering

The bar's copy button copies `innerText`, so line breaks must be real: end each step with `<br>` inside `<CellRef … prompt>`. Write the step numbers as text (`1.`), not as an `<ol>` (list numbers are not copied). A long prompt needs room: give the prompt bar its own row under the diagram, and check the PNG export for overflow.

## 4. Example (deck 11, C2)

```html
<CellRef id="C2" kind="todo" prompt>在 C2 格的 TODO 寫「訓練的一步」：出一題考題，看模型猜得多準。一步一行，存成冒號前的變數名稱。<br>
1. t：每張圖隨機挑一個步數，0～T−1 的整數（torch.randint，放在 device 上）<br>
2. eps：和 x0 一樣大的隨機雜訊（torch.randn_like）<br>
3. x_t：照第 13 頁的式子把 eps 一次加進 x0：sab[t] × x0 ＋ s1mab[t] × eps（sab[t]、s1mab[t] 先 .view(-1, 1, 1, 1)，才能和整張圖相乘）<br>
4. eps_pred：把 x_t 和 t 交給 model，猜第 t 步加了什麼雜訊<br>
5. loss：eps_pred 和 eps 的 MSE（F.mse_loss）<br>
規則：只改 C2 的 TODO；只用上面的變數名稱；不要加 import；每行上面加一行中文註解，寫這個變數的意思和 shape（B＝128）。</CellRef>
```
