"""Keep recorded notebook outputs (real Colab runs) when a lab notebook is rebuilt.

Usage (from the repo root):
  python -X utf8 scripts/nb_outputs.py extract <notebook.ipynb> <outdir>
      Writes <outdir>/index.json and, for each code cell that has output, <id>.txt (text) and
      <id>.png (images). Cells without an id use cell-NN (code-cell index, 0-based).
  python -X utf8 scripts/nb_outputs.py inject <target.ipynb> <source.ipynb> --map OLD:NEW [OLD:NEW ...]
      Copies outputs from code cell OLD (index in source) to the cell whose id is NEW in target.
      Prints a warning when the code differs (comments and blank lines are ignored).

Recorded outputs are stored in git: commit the solution notebook after a Colab run.
py2nb.py uses carry_outputs() and uncommitted_outputs() from this module.
"""
import base64
import json
import subprocess
import sys
from pathlib import Path

LABEL = "# ▶ "


def code_cells(nb):
    return [c for c in nb["cells"] if c["cell_type"] == "code"]


def text_of(cell):
    """Stream, error and plain-text output. Jupyter widget views are skipped."""
    parts = []
    for o in cell.get("outputs", []):
        t = o.get("output_type")
        if t == "stream":
            parts.append("".join(o.get("text", [])))
        elif t in ("execute_result", "display_data"):
            d = o.get("data", {})
            if "text/plain" in d and "application/vnd.jupyter.widget-view+json" not in d:
                parts.append("".join(d["text/plain"]) + "\n")
        elif t == "error":
            parts.append(f'{o.get("ename", "")}: {o.get("evalue", "")}\n')
    return "".join(parts)


def png_of(cell):
    out = []
    for o in cell.get("outputs", []):
        d = o.get("data", {})
        if "image/png" in d:
            out.append(base64.b64decode("".join(d["image/png"])))
    return out


def code_only(lines):
    """Normalised code for comparing cells: no label line, no comment-only or blank lines."""
    keep = []
    for line in lines:
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        keep.append(line.rstrip())
    return "\n".join(keep)


def source_lines(cell):
    text = "".join(cell["source"])
    lines = text.split("\n")
    if lines and lines[0].startswith(LABEL):
        lines = lines[1:]
    return lines


def has_outputs(nb):
    return any(c.get("outputs") for c in code_cells(nb))


def cmd_extract(nb_path, outdir):
    nb = json.loads(Path(nb_path).read_text(encoding="utf-8"))
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    index = {}
    for i, c in enumerate(code_cells(nb)):
        if not c.get("outputs"):
            continue
        key = c.get("id") or f"cell-{i:02d}"  # A6.txt when the notebook has ids
        files = []
        txt = text_of(c)
        if txt.strip():
            (out / f"{key}.txt").write_text(txt, encoding="utf-8")
            files.append(f"{key}.txt")
        for k, png in enumerate(png_of(c)):
            name = f"{key}.png" if k == 0 else f"{key}-{k}.png"
            (out / name).write_bytes(png)
            files.append(name)
        head = source_lines(c)[0][:60] if source_lines(c) else ""
        index[key] = {"id": c.get("id"), "head": head, "files": files,
                      "execution_count": c.get("execution_count")}
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(index)} code cells with output -> {out}")


def cmd_inject(target_path, source_path, pairs):
    target = json.loads(Path(target_path).read_text(encoding="utf-8"))
    source = json.loads(Path(source_path).read_text(encoding="utf-8"))
    src_cells = code_cells(source)
    by_id = {c.get("id"): c for c in code_cells(target) if c.get("id")}
    for pair in pairs:
        old, new = pair.split(":")
        sc = src_cells[int(old)]
        tc = by_id.get(new)
        if tc is None:
            raise SystemExit(f"target has no code cell with id {new}")
        same = code_only(source_lines(sc)) == code_only(source_lines(tc))
        note = "" if same else "  (code differs: output is from the older code)"
        tc["outputs"] = sc.get("outputs", [])
        tc["execution_count"] = sc.get("execution_count")
        print(f"inject cell {old} -> {new}{note}")
    Path(target_path).write_text(json.dumps(target, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def uncommitted_outputs(path):
    """True when the notebook has outputs that git does not have yet (modified or untracked).
    Returns None when git cannot tell (not a repo, git missing)."""
    p = Path(path)
    if not p.exists() or not has_outputs(json.loads(p.read_text(encoding="utf-8"))):
        return False
    try:
        r = subprocess.run(["git", "status", "--porcelain", "--", p.name], cwd=p.parent,
                           capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return bool(r.stdout.strip())


def carry_outputs(new_nb, existing_path, student):
    """Copy outputs from an existing notebook into code cells with the same id and the same code.
    Returns (kept_ids, dropped_ids). The student notebook never gets outputs."""
    if student or not Path(existing_path).exists():
        return [], []
    old = json.loads(Path(existing_path).read_text(encoding="utf-8"))
    old_by_id = {c["id"]: c for c in code_cells(old) if c.get("id") and c.get("outputs")}
    if not old_by_id:
        return [], []
    kept, dropped = [], []
    new_by_id = {}
    for c in code_cells(new_nb):
        if c.get("id"):
            new_by_id[c["id"]] = c
    for cid, oc in old_by_id.items():
        nc = new_by_id.get(cid)
        if nc is None:
            dropped.append(f"{cid} (cell removed)")
            continue
        if code_only(source_lines(oc)) == code_only(source_lines(nc)):
            nc["outputs"] = oc.get("outputs", [])
            nc["execution_count"] = oc.get("execution_count")
            kept.append(cid)
        else:
            dropped.append(f"{cid} (code changed)")
    return kept, dropped


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "extract":
        cmd_extract(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 5 and sys.argv[1] == "inject" and sys.argv[4] == "--map":
        cmd_inject(sys.argv[2], sys.argv[3], sys.argv[5:])
    else:
        print(__doc__)
        raise SystemExit(1)
