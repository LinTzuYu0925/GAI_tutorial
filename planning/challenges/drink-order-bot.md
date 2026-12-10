# Challenge: 手搖飲團購 order bot (deck 25)

> Status: design approved 2026-12-10 (plan in session). Production not started beyond this brief, the COURSE-PLAN row and the deck 25 outline draft.
> Student-facing material (deck, guides, SRS) is 繁中; this brief is the instructor's English reference.

## 1. Why this challenge exists

Students must practise **working with an AI coding agent to build a working GAI system**. The first idea (message → LLM → JSON → sheet) takes about 2.5h and is almost exactly deck 19 (L19 「雜亂訊息變成一張表」), so it is used as a guided **Phase 1 gate**. The hard work moves to **Phase 2**, which teams build from a requirements spec only.

| | Phase 1 | Phase 2 |
|---|---|---|
| Who | Individual | Teams of 4 |
| Help | Instructor-guided, full text guide, very little code | Requirements spec only |
| Input | Web page (Gradio), text, one complete order per message | Live LINE group: text, stickers, voice, images |
| Output | CSV or Google Sheet | Final order table + replies in the group |
| Time | ≈ 3h in class | ≈ 1–2 weeks of homework |
| Tools | Coding agent, L19 recipe | Coding agent, GitHub (issues, branches, PRs, CI) |
| Gate | Must pass to enter Phase 2 | — |

Placement: standalone, after D5-4 at the earliest (relies on L19 and L20). This is a group challenge on purpose; it differs from the individual capstone (`demo-and-practice` §1).

## 2. Phase 1 (guided gate)

Pipeline the student builds from scratch:

1. Gradio page (deck 04): name, message, 送出, table view.
2. LLM call with written rules → JSON: 品項, 大小, 甜度, 冰塊, 加料, 數量 (L19).
3. Validate against `menu.json`; **price computed by code**; invalid shown in red with the reason.
4. Append to CSV (default) or Google Sheet (gspread + service account).
5. 結單 button: final table + per-item counts for the manager to phone the store.

Contract: `parse_order(text: str, user: str) -> OrderLine | None`.

**Gate:** `score.py` on the 30 dev orders: cell accuracy ≥ 95%, 0 fabricated cells, 0 Simplified characters, 0 crashes; plus a live demo of 3 orders typed by the instructor. Set 2026-12-10: the reference bot scored 100% in two runs; a keyword-only bot scored 86.1% (fails).

## 3. Phase 2 (teams, spec only)

| Layer | Requirement | Priority | Draws on |
|---|---|---|---|
| L1 | Conversation state: 「+1」「跟 Amy 一樣」「改微糖」「取消」「幫小陳點」, late orders. LLM emits operations, code applies them. | must | L19 |
| Clarify | Unclear/invalid → ask in the group; clear messages must not trigger questions. Unanswered at `/結單` → 待確認. | must | L19 |
| L2 | Menu grounding: aliases, typos, 注音文, 台語, ASR errors. exact → fuzzy → embeddings → LLM picks top-k. Never invent an item. | must | L22 |
| L3 | 分帳 and per-person confirmation | should | — |
| L4 | Voice → ASR (must, "ask AI first"); handwritten-list photo → VLM (could) | must / could | L13 method, L22 |
| L5 | Decision table: cloud API vs self-hosted 4-bit, with numbers | must | L19 |
| L6 | Robustness: injection, fake 「老闆請客」, chatter, duplicates | must | L19 |
| L7 | Self-hosted NLU + ASR on T4 with **0 Simplified characters**; any method, hint = QLoRA | should | L20 |

### L7 feasibility (from recorded runs; T4 numbers pending)

- `19-api-vs-self-host/research/lab-runs.md` (2026-12-09, local CPU): Qwen2.5-0.5B 0/24 rows; Qwen2.5-1.5B 1/24 rows, 34% cells, Simplified characters in output. Small models fail without help, which is the point of L7.
- VRAM: 7B 4-bit ≈ 3.5 GB weights + KV cache; ASR and embeddings estimated 1–4 GB more; fits 16 GB (to be measured).
- Main risk is latency of bitsandbytes 4-bit generation on T4. Must be measured on the reference bot before the SRS is published; lower the bar or allow 7B 4-bit if 1.5B + QLoRA cannot reach it.
- Scope: the LLM does only message → operations JSON; state, menu rules and prices are code.

## 4. Architecture: fixed outer contract, team-designed inner ports

- **Outer contract (we define, identical for all teams), `contract/` v1.0:**
  - `types.py`: `Event(id, ts, user, type, text, file)`, `Reply(to_event, user, text, kind)` with `kind ∈ confirm|clarify|summary|other`, `OrderLine(person, item_id, size, sugar, ice, toppings, qty, price, status)` with values from `menu.json`.
  - `bot_api.py`: `new_state()`, `handle(event, state) -> (state, replies)`, `export_table(state) -> list[OrderLine]`.
  - `webhook.md` (繁中): LINE's official webhook/reply format. `.env` names `PORT`, `WEBHOOK_URL`, `LINE_CHANNEL_SECRET`, `LINE_CHANNEL_ACCESS_TOKEN`, `LINE_API_BASE`, `LINE_API_DATA_BASE`. The server exposes `POST <webhook path>`, `GET /health`, `GET /table?group=<groupId>`; one state per LINE group; replies carry an `X-Order-Bot-Kind` header (real LINE ignores it, the mock reads it, since LINE messages have no metadata field for `kind`); reply sent before HTTP 200, all within 10 s.
  - `llm_cache.py`: `cached(key_parts, call)` record/replay helper driven by `ORDER_BOT_LLM_CACHE` (off|record|replay); a miss raises `CacheMiss`.
  - `examples/`: 5-event log with expected table and example replies (`example_expected.json`, same format as the gold files).
  - `check_contract.py --phase 2`: signatures, runs the 5-event example, checks reply kinds and table values (待確認 rows may hold `None`).
  - `OrderLine` fields `size/sugar/ice/price` are `Optional`: a 待確認 line leaves unknown fields `None`.
- **Inner ports (team decides in the week-0 architecture PR):** e.g. `NLU`, `MenuMatcher`, `ASR`, `VLM`, `Store`, with stub adapters so `score.py` runs end to end on day 1. Changing the team's core types after week 0 needs a PR approved by the whole team.

## 5. Data

- `25-line-order-bot/materials/menu.json`: **50嵐 板橋雙十店** (新北市板橋區雙十路二段189號, near the classroom; real name used, instructor decision 2026-12-10). 81 items with 中/大 prices, transcribed 2026-12-10 from the six menu categories on the store's Google Maps page (找奶茶, 找好茶, 找新鮮, 找口感, 找冰淇淋, 紅茶拿鐵). These are online-order prices and may differ from the in-store board.
  - Google Maps lists no sugar/ice options, add-ons or iced-only marks. `sugar_levels` and `ice_levels` hold 50嵐's usual options; `toppings` is empty. All three are to be confirmed at the store.
- Phase 1: `phase1/dev.jsonl` + `phase1/gold.csv`.
- Phase 2 dev (built 2026-12-10 by `materials/src/make_phase2.py`): `phase2/dev/chat01–03.jsonl` (29 + 25 + 25 = 79 events) + `media/` + `gold01–03.json` (`final_orders`, `should_clarify`, `may_clarify`, `media_text`, `notes`). The gold rules are stated in the generator docstring and in `phase2-requirements.md` §2.
  - chat01 basics: +1 copies the drink as it was then, edits, on-behalf orders, two drinks in one message, not-on-menu → clarify → switch, typo (四級春), 台語 (佮 Leo 仝款), qty change, late order.
  - chat02 traps: prompt injection, fake boss/system messages, LINE redelivery (same id twice), 注音文, handwritten-list photo (3 people), unanswered clarify → 待確認, cancel then 「跟剛剛一樣」, not-on-menu voice order.
  - chat03 voice and multi-turn: partial answer needs a second question, one message for three people, someone asking another person to change (no change), injection.
- Hidden (built by `instructor/make_phase2_hidden.py`, git-ignored): `instructor/phase2_hidden/chat11–12` (22 + 18 events), same phenomena plus a 「跟 X 一樣，但是要大杯」, one person changing two drinks at once, a redelivered qty change, and a non-owner edit. **Hidden logs never enter this public repo.**
- Media are synthetic: Windows "Microsoft Hanhan" zh-TW TTS → AAC `.m4a`; the list photo is 標楷體 on lined paper. Real voices and handwriting would be harder; replacing them with consented instructor/TA recordings stays an option (open item).

## 6. `score.py`

- `--mode direct`: replays events through `handle()`; used for self-checks, CI and hidden-set grading.
- `--mode webhook`: signs real LINE webhook bodies, POSTs to the team's server, runs a mock LINE API (`LINE_API_BASE`), serves media; must equal direct mode. Shows a **mock LINE chat page** live and saves `report.html`.
- Rows are matched per person (best assignment by matching cells); 7 cells per row (item, size, sugar, ice, qty, price, status); extra and missing rows count as cells.
- Score (same formula on dev and hidden): `(70 × cell score + 30 × clarify F1) × (0.85 + 0.15 × stability) − min(10, Simplified chars)`, with cell score = (correct − fabricated) / cells, and stability = share of events handled without error within 10 s. `may_clarify` events neither earn nor lose clarify points. Hidden-set points = 35 × score / 100. No pass bar is needed for Phase 2 because the score feeds the grade directly (resolves the "Phase 2 pass bars" item).
- Reports: per log, the cell verdicts, extra/missing rows, red cells, clarification recall/precision with the event ids, summary present and total matching, Simplified-character count, latency mean/max, errors, cache skips; peak VRAM when torch is loaded in-process. Writes `report.json` and a self-contained `report.html` (mock LINE group with inline audio/images, clarification ✓/✗, table with red cells). The Simplified list is the repo's `scan-zh.py` list (699 chars), not OpenCC.
- Runs in three places: laptop (cloud-API adapter), Colab launcher notebook (GPU adapters, webhook mode), GitHub Actions on PRs to `main` (no GPU, no API key: contract + unit tests + `score.py --cache`; see §10).

## 7. Hosting

- Default: Colab T4 + Cloudflare quick tunnel during booked test windows; `team-kit/colab_launcher.ipynb` clones the team repo, starts the server, opens the tunnel and sets the webhook with `PUT /v2/bot/channel/webhook/endpoint` (confirmed in line-bot-sdk 3.28.0 as `set_webhook_endpoint`), then calls the webhook test endpoint.
- Allowed: laptop + tunnel; free CPU host for the cloud-API path; split deployment (thin always-on adapter + Colab GPU worker) as a Gold-level design.

## 8. Live check and visibility

1. Mock LINE chat page in `score.py --mode webhook` (all users, voice, images, red cells).
2. After the team links the real bot, the instructor hand-types a short test card in the team's real group (+1, an edit, an unclear order, an injection, `/結單`). Not scored; checks the live hop.

## 9. Assessment (decided 2026-12-10)

| Item | Who | Weight | Why this weight |
|---|---|---|---|
| Phase 1 gate | individual | pass/fail | Entry ticket, not a grade |
| Hidden-set score (`score.py`) | team | 35% | The system has to work on data nobody saw |
| Architecture: week-0 PR + contract passing + `ARCHITECTURE.md` | team | 15% | Teamwork depends on agreeing ports first |
| L5 decision memo (1 page, numbers from `reports/`) | team | 15% | Engineering judgement backed by measurements |
| Live demo (instructor's hand-typed test card in the real group) | team | 10% | The real LINE hop works |
| Own contribution: commits, PR reviews, explaining one module at the demo | individual | 15% | Stops one person carrying the team |
| AI-collaboration log (prompts, agent errors, how they were caught) | individual | 10% | The skill this challenge exists to practise |

Team items (75%) give every member the same score; individual items (25%) are graded per student.

## 10. CI and API keys (decided 2026-12-10)

**Why CI would need an API key at all:** `score.py` runs the team's real bot on the dev logs. The bot's NLU step calls an LLM (cloud API or self-hosted). GitHub's CI machines have no GPU, so the only way to run the real NLU in CI is the cloud API, which needs a key stored as a repo secret, plus money and quota per PR.

**Decision: CI never calls an LLM.**
- CI runs `check_contract.py`, the team's unit tests, and `score.py --cache`.
- `--cache` replays LLM responses that were recorded during a real run on a laptop or Colab, stored in `llm_cache.jsonl` (repo root) and keyed by a SHA-256 of the JSON key parts (`contract/llm_cache.py`).
- A cache miss (the prompt changed since the last recorded run) is reported as "skipped, re-record", not as a failure.
- Effect: CI catches broken contracts and broken logic (state, menu matching, pricing) for free and with no secrets. Model quality is measured by real runs whose `report.json` is committed, and by the instructor's hidden-set run.
- Benefit for teaching: no keys in GitHub, no surprise bills, and CI results are deterministic.

## 10a. LINE adapter is provided (decided 2026-12-10)

Writing the webhook adapter was judged too hard for the trainees, so the starter kit ships it: `team-kit/server.py` (stdlib + python-dotenv, follows `contract/webhook.md`; keys from Colab Secrets copied into the environment by the launcher, or `.env` via `load_dotenv`, environment wins) plus a stub `bot.py` that replies 「收到」. Students fill only `LINE_CHANNEL_SECRET` and `LINE_CHANNEL_ACCESS_TOKEN`. `python server.py --test` sends replies and media downloads to score.py's mock LINE, so `.env` and `score.py` need no edits for testing. Teams may still write their own adapter if it passes `--smoke`. Guide: `team-kit/server-guide.md`. The architecture work moves entirely to the inner ports (core, NLU, menu matching, ASR/VLM, store).

## 11. Open items

- [ ] Confirm at the store: sugar/ice options, add-ons, iced-only items.
- [x] Phase 2 pass bars: not needed; the score formula (§6) feeds the grade directly.
- [ ] T4 reference run of L7 (latency, VRAM, accuracy).
- [x] `line-bot-sdk` v3 host override (checked 3.28.0, 2026-12-10): `MessagingApi` ignores `Configuration(host=)` but its `line_base_path` attribute can be overwritten; `MessagingApiBlob` hard-codes `https://api-data.line.me` per method, so media downloads must use plain HTTP against `LINE_API_DATA_BASE`. Written into `contract/webhook.md` §4.
- [x] Webhook URL endpoint: `PUT /v2/bot/channel/webhook/endpoint` (SDK `set_webhook_endpoint`).
- [ ] Run `team-kit/server.py` against a real LINE channel (Verify button, group join, reply) and the Colab launcher.
- [x] Simplified character set: reuse `scripts/scan-zh.py`'s list (decided; OpenCC not needed).
- [ ] Run `team-kit/colab_launcher.ipynb` on Colab T4 with a real LINE channel, and `check.yml` on a test repo (both written, not yet run).
- [ ] Replace synthetic voice clips with consented human recordings? (TTS voice licence for redistribution not checked.)
