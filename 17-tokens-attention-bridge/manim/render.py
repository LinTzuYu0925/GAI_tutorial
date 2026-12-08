"""算圖：每個場景的每一段 → public/m17/<場景>_<段>.mp4，和這一段最後一格的 .png（匯出 PNG／PDF 用）。
python manim/render.py [場景名稱 ...]   （預設全部；環境：conda ml-helper，ManimCE 0.22.1）"""
import json, shutil, subprocess, sys
from pathlib import Path
import av

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "public" / "m17"
MEDIA = HERE / "media"
SCENES = ["EmbedSpace", "SameVector", "ProbeLayers", "DeltaE", "OneAtATime", "Query", "Key",
          "ScoreGrid", "ValueSum", "GridGrows", "SelfCross", "TwoCrossAdd"]


def last_frame(mp4, png):
    last = None
    with av.open(str(mp4)) as c:
        for fr in c.decode(video=0):
            last = fr
    last.to_image().save(png)


def render(name):
    subprocess.run([sys.executable, "-m", "manim", "-qh", "--save_sections", "--media_dir", str(MEDIA),
                    str(HERE / "scenes.py"), name], check=True, capture_output=True)
    secs = sorted((MEDIA / "videos" / "scenes" / "1080p60" / "sections").glob(f"{name}_[0-9]*.mp4"))
    for old in OUT.glob(f"{name}_*"):
        old.unlink()
    for i, mp4 in enumerate(secs):
        shutil.copy(mp4, OUT / f"{name}_{i}.mp4")
        last_frame(mp4, OUT / f"{name}_{i}.png")
    return len(secs)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    counts_file = OUT / "sections.json"
    counts = json.loads(counts_file.read_text()) if counts_file.exists() else {}
    for name in sys.argv[1:] or SCENES:
        counts[name] = render(name)
        print(f"{name}: {counts[name]} 段", flush=True)
    counts_file.write_text(json.dumps(counts, indent=1))
