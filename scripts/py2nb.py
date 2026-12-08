"""Build a lab's student and solution notebooks from one percent-format source.

Usage:  python -X utf8 scripts/py2nb.py <deck>/materials/src/labNN-topic.py [--force]
Writes: <deck>/materials/labNN-topic.ipynb           (student: TODO blocks emptied)
        <deck>/materials/labNN-topic-solution.ipynb  (solution: full code)

Source format (Jupytext "percent" style, kept in git so diffs are readable):
  # %% [markdown]      markdown cell; following lines start with "# " (stripped)
  # %%                 code cell
  # %% A3              code cell with a cell id (follow-along labs, see below)
  # >>> TODO: 說明      start of a block the student fills in (solution keeps the code)
  # <<< TODO           end of that block
  # 學生版：<code>       right after a code line: the student notebook gets <code> instead of that line
                       (e.g. a shorter list the student extends); the solution keeps the original line
In the student notebook a TODO block becomes "# TODO：說明" followed by "..." so the cell still parses;
the solution keeps the same "# TODO：說明" line above the code, so the two notebooks line up.

Follow-along labs (decks that point slides at cells, e.g. deck 04):
  - If ANY code cell has an id, EVERY code cell must have one. Ids match ^(S|A|B|C|D)\\d+$ and are unique.
  - The id becomes the notebook cell id (Colab shows it) and the first line of the cell is "# ▶ A3",
    so students can find the cell a slide names. The build prints the id index.
  - Cells without ids keep the old behaviour, so other labs build exactly as before.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nb_outputs import carry_outputs, uncommitted_outputs  # noqa: E402

ID_RE = re.compile(r"^(S|A|B|C|D)\d+$")


def parse(src: str):
    """Return a list of (kind, cell_id, lines). cell_id is None unless the header has one."""
    cells, kind, cid, buf = [], None, None, []
    for line in src.splitlines():
        if line.startswith("# %%"):
            if kind:
                cells.append((kind, cid, buf))
            rest = line[4:].strip()
            if rest.startswith("[markdown]"):
                kind, cid = "markdown", None
            else:
                kind, cid = "code", (rest or None)
            buf = []
            continue
        if kind is None:
            continue  # header comments before the first cell
        if kind == "markdown":
            buf.append(line[2:] if line.startswith("# ") else line.lstrip("#"))
        else:
            buf.append(line)
    if kind:
        cells.append((kind, cid, buf))
    return cells


def check_ids(cells):
    code = [(cid, i) for i, (kind, cid, _) in enumerate(cells) if kind == "code"]
    ids = [cid for cid, _ in code if cid]
    if not ids:
        return {}
    seen = {}
    for cid, i in code:
        if not cid:
            raise SystemExit(f"code cell #{i} has no id, but other cells do; every code cell needs one")
        if not ID_RE.match(cid):
            raise SystemExit(f"cell id {cid!r} is malformed (expected S1, A3, B2, C5 …)")
        if cid in seen:
            raise SystemExit(f"cell id {cid!r} is used twice")
        seen[cid] = i
    return seen


def code_for(lines, student: bool):
    """Student version: the TODO line, then any '# 提示：' lines (the agent prompt, kept as comments), then '...'.
    Solution version: the same TODO line, then the full code. Other lines inside a TODO block are removed for students."""
    out, in_todo, todo_indent = [], False, ""
    for line in lines:
        s = line.strip()
        if s.startswith("# >>> TODO"):
            in_todo = True
            todo_indent = line[: len(line) - len(line.lstrip())]
            hint = s.split(":", 1)[1].strip() if ":" in s else ""
            out.append(f"{todo_indent}# TODO：{hint}")  # both versions, so solution and student line up
            continue
        if s.startswith("# <<< TODO"):
            in_todo = False
            if student:
                out.append(f"{todo_indent}...")
            continue
        if in_todo and student:
            if s.startswith("# 提示："):
                out.append(line)  # prompt for the agent, visible to students
            continue
        if s.startswith("# 學生版："):
            # "# 學生版：<code>" right after a line: students get <code> in place of that line
            if student and out:
                indent = line[: len(line) - len(line.lstrip())]
                out[-1] = indent + s.split("：", 1)[1]
            continue
        out.append(line)
    while out and not out[-1].strip():
        out.pop()
    while out and not out[0].strip():
        out.pop(0)
    return out


def notebook(cells, student: bool):
    nb_cells = []
    for kind, cid, lines in cells:
        body = lines if kind == "markdown" else code_for(lines, student)
        if kind == "code" and cid:
            body = [f"# ▶ {cid}"] + body  # visible label students can refer to
        while body and not body[-1].strip():
            body = body[:-1]
        text = [l + "\n" for l in body]
        if text:
            text[-1] = text[-1].rstrip("\n")
        cell = {"cell_type": kind, "metadata": {}, "source": text}
        if kind == "code":
            cell.update(execution_count=None, outputs=[])
            if cid:
                cell["id"] = cid
        nb_cells.append(cell)
    return {
        "cells": nb_cells,
        "metadata": {
            "accelerator": "GPU",
            "colab": {"provenance": [], "gpuType": "T4"},
            "kernelspec": {"display_name": "Python 3", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def main(path: str, force: bool = False):
    src = Path(path)
    cells = parse(src.read_text(encoding="utf-8"))
    index = check_ids(cells)
    out_dir = src.parent.parent
    stem = src.stem
    sol_path = out_dir / f"{stem}-solution.ipynb"
    # Recorded outputs live in git. Refuse to overwrite a solution whose outputs are not committed.
    state = uncommitted_outputs(sol_path)
    if state and not force:
        raise SystemExit(f"{sol_path.name} has outputs that are not committed. Commit it first "
                         f"(git add {sol_path.as_posix()} && git commit), or rerun with --force.")
    if state is None:
        print(f"warning: git cannot check {sol_path.name}; recorded outputs are not protected")
    for student, name in ((True, f"{stem}.ipynb"), (False, f"{stem}-solution.ipynb")):
        nb = notebook(cells, student)
        kept, dropped = carry_outputs(nb, sol_path, student)
        if kept:
            print("outputs kept: " + " ".join(kept))
        if dropped:
            print("outputs dropped: " + "; ".join(dropped))
        (out_dir / name).write_text(
            json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"
        )
    # Syntax check of the solution code (shell and magic lines removed).
    code = "\n".join(
        l for k, _, ls in cells if k == "code" for l in code_for(ls, False) if not l.lstrip().startswith(("!", "%"))
    )
    compile(code, str(src), "exec")
    if index:
        print("cell index: " + "  ".join(f"{cid}(#{i})" for cid, i in index.items()))
    print(f"{out_dir / stem}.ipynb and -solution.ipynb written ({len(cells)} cells); solution code compiles")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--force"]
    main(args[0], force="--force" in sys.argv[1:])
