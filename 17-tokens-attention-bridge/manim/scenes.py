"""D5-1（deck 17）的 manim 場景。白底、列＝query、不用 LaTeX。
算圖（每段一個 mp4，投影片每點一下播一段）：
    python manim/render.py            # 全部場景 → public/m17/
    python manim/render.py ScoreGrid  # 只算一個
示意的數字都標「示意」；M2 讀 manim/data/probe.json（lab C1 同樣的句子，講師本機 CPU 實跑），
M7 讀 materials/outputs/C4.txt。
"""
import json
import re
from pathlib import Path

import numpy as np
from manim import *

HERE = Path(__file__).resolve().parent
INK, MUTED, LINE, FAINT = "#172033", "#4b5563", "#d7dee8", "#f5f7fa"
Q, Q_TEXT, Q_SOFT = "#d9a400", "#8a6700", "#fff6d6"
K, K_TEXT, K_SOFT = "#14919b", "#0e6f77", "#e0f4f5"
V, V_TEXT, V_SOFT = "#d64550", "#b02a35", "#fde8ea"
BLUE, BLUE_SOFT = "#2457c5", "#eaf1ff"        # 手機品牌
WARM, WARM_SOFT = "#b85c20", "#fff2e3"        # 水果
TEAL = "#16847a"                              # 更新後的 E′
DELTA = "#7b8494"                             # ΔE（灰色箭頭，像 3b1b）
MASK, MASK_SOFT = "#b02a35", "#fde8ea"
FONT = "Noto Sans TC"
config.background_color = WHITE


def T(s, size=30, color=INK, **kw):
    # 小字直接算會字距不均，先放大再縮小
    return Text(s, font=FONT, font_size=size * 4, color=color, **kw).scale(0.25)


def sub(base, low, size=30, color=INK):
    # 字型沒有下標字元，用小字往下擺
    b = T(base, size, color)
    lo = T(low, size * 0.65, color).next_to(b, RIGHT, buff=0.02).align_to(b, DOWN).shift(DOWN * 0.06)
    return VGroup(b, lo)


def sup(base, high, size=30, color=INK):
    b = T(base, size, color)
    h = T(high, size * 0.6, color).next_to(b, RIGHT, buff=0.02).align_to(b, UP).shift(UP * 0.08)
    return VGroup(b, h)


def formula_line(size=28, color=INK, tail=""):
    """softmax(Q Kᵀ ÷ √d) V；字型沒有 ᵀ，用上標拼"""
    parts = [T("softmax(Q", size, color), sup("K", "T", size, color), T("÷ √d) V" + tail, size, color)]
    return VGroup(*parts).arrange(RIGHT, buff=0.1)


def vec(letter, low, size=30, color=INK):
    """向量記號：字母＋下標＋上面一支小箭頭"""
    t = sub(letter, low, size, color) if low else T(letter, size, color)
    a = Arrow(LEFT * 0.17, RIGHT * 0.17, buff=0, stroke_width=2.5, color=color,
              max_tip_length_to_length_ratio=0.4).next_to(t[0] if low else t, UP, buff=0.03)
    return VGroup(t, a)


def arrow(start, end, color=INK, width=5, tip=0.25):
    return Arrow(np.array([*start, 0])[:3] if len(start) == 2 else start,
                 np.array([*end, 0])[:3] if len(end) == 2 else end,
                 buff=0, stroke_width=width, color=color, max_tip_length_to_length_ratio=tip)


def p(x, y):
    return np.array([x, y, 0.0])


def word_box(s, size=30, color=INK, stroke=LINE):
    t = T(s, size, color)
    return VGroup(SurroundingRectangle(t, color=stroke, buff=0.12, corner_radius=0.08, stroke_width=2), t)


def bubble(s, size=24, color=Q_TEXT, fill=Q_SOFT):
    t = T(s, size, color)
    box = SurroundingRectangle(t, color=color, fill_color=fill, fill_opacity=1, buff=0.15,
                               corner_radius=0.15, stroke_width=2)
    return VGroup(box, t)


def bar(x, y, h, color, top, bottom, w=0.42):
    box = Rectangle(width=w, height=h, stroke_color=color, stroke_width=3,
                    fill_color=color, fill_opacity=0.12).move_to(p(x, y))
    return VGroup(box, T(top, 26, color).next_to(box, UP, buff=0.12),
                  T(bottom, 22, MUTED).next_to(box, DOWN, buff=0.12))


def region(center, w, h, color, soft, label, label_dir=UP):
    e = Ellipse(width=w, height=h, stroke_color=color, stroke_width=2, stroke_opacity=0.6,
                fill_color=soft, fill_opacity=1).move_to(center)
    return VGroup(e, T(label, 26, color).next_to(e, label_dir, buff=0.08))


def plane(center, w, h):
    c = np.array(center)
    box = Rectangle(width=w, height=h, stroke_color=LINE, stroke_width=2, fill_color=FAINT,
                    fill_opacity=1).move_to(c)
    return VGroup(box, Line(c + LEFT * w / 2, c + RIGHT * w / 2, color=LINE, stroke_width=1.5),
                  Line(c + DOWN * h / 2, c + UP * h / 2, color=LINE, stroke_width=1.5))


class Lesson(Scene):
    """所有場景共用：底下的說明字、右上角的小註"""
    cap = None

    def say(self, text, size=30):
        new = T(text, size).to_edge(DOWN, buff=0.25)
        if self.cap is None:
            self.play(FadeIn(new), run_time=0.4)
        else:
            self.play(FadeOut(self.cap), FadeIn(new), run_time=0.4)
        self.cap = new

    def note(self, text):
        n = T(text, 20, MUTED).to_corner(UR, buff=0.25)
        self.add(n)
        return n


# ───────────────────────── M0 第 9 頁：意思的空間（3D，像 3b1b 的 E(mole)） ─────────────────────────
class EmbedSpace(ThreeDScene):
    """示意：真的嵌入空間有 896 維；方向是手擺的，只保留 B1 實測的關係（退貨、換貨、退款彼此較近）"""
    L = 3.0
    NEAR = {"退貨": (1.0, 0.25, 0.3), "換貨": (1.0, 0.25, 0.75), "退款": (1.0, -0.55, 0.2)}
    FAR = {"耳機": (-0.5, 1.0, 0.55), "手錶": (-1.0, 0.1, 0.35), "發票": (-0.2, -1.0, 0.3)}
    # 標籤往上／下挪，免得兩個字疊在一起
    NUDGE = {"退貨": (0, 0, -0.35), "換貨": (0, 0, 0.3), "退款": (0, 0, -0.3)}

    def tip(self, d):
        d = np.array(d, dtype=float)
        return d / np.linalg.norm(d) * self.L

    def word_arrow(self, word, d, color, size=46):
        end = self.tip(d)
        a = Arrow3D(ORIGIN, end, color=color, thickness=0.045, height=0.32, base_radius=0.11)
        lab = T(word, size, color).move_to(end * 1.2 + np.array(self.NUDGE.get(word, (0, 0, 0))))
        return a, lab

    def angle_arc(self, d1, d2, r, color):
        u, v = self.tip(d1) / self.L, self.tip(d2) / self.L
        pts = []
        for t in np.linspace(0, 1, 20):
            w = (1 - t) * u + t * v
            pts.append(w / np.linalg.norm(w) * r)
        arc = VMobject(stroke_color=color, stroke_width=5)
        arc.set_points_smoothly(pts)
        return arc

    def caption(self, text, old=None):
        new = T(text, 40).to_edge(DOWN, buff=0.3)
        self.add_fixed_in_frame_mobjects(new)
        anims = [FadeIn(new)] + ([FadeOut(old)] if old else [])
        self.play(*anims, run_time=0.4)
        return new

    def construct(self):
        self.set_camera_orientation(phi=70 * DEGREES, theta=-35 * DEGREES, zoom=1.25)
        floor = VGroup(*[Line([i, -4, 0], [i, 4, 0], color=LINE, stroke_width=1.5) for i in range(-4, 5)],
                       *[Line([-4, i, 0], [4, i, 0], color=LINE, stroke_width=1.5) for i in range(-4, 5)])
        axes = VGroup(Line([-4, 0, 0], [4, 0, 0], color=MUTED, stroke_width=2.5),
                      Line([0, -4, 0], [0, 4, 0], color=MUTED, stroke_width=2.5),
                      Line([0, 0, 0], [0, 0, 3.6], color=MUTED, stroke_width=2.5))
        title = T("意思的空間（嵌入空間）", 44).to_corner(UL, buff=0.35)
        tag = T("示意：真的有 896 維，這裡只畫 3 維", 30, MUTED).next_to(title, DOWN, aligned_edge=LEFT, buff=0.12)
        self.add_fixed_in_frame_mobjects(title, tag)

        self.next_section("near")
        self.play(FadeIn(floor), FadeIn(axes), FadeIn(title), FadeIn(tag), run_time=0.6)
        near = []
        for w, d in self.NEAR.items():
            a, lab = self.word_arrow(w, d, BLUE)
            self.add_fixed_orientation_mobjects(lab)
            self.play(Create(a), FadeIn(lab), run_time=0.7)
            near.append((a, lab))
        arc = self.angle_arc(self.NEAR["退貨"], self.NEAR["換貨"], 2.0, Q)
        self.play(Create(arc), run_time=0.5)
        cap = self.caption("退貨、換貨：箭頭方向很接近 → 意思接近")
        self.wait(0.6)

        self.next_section("far")
        for w, d in self.FAR.items():
            a, lab = self.word_arrow(w, d, MUTED)
            self.add_fixed_orientation_mobjects(lab)
            self.play(Create(a), FadeIn(lab), run_time=0.5)
        self.caption("耳機、手錶、發票：指向別的方向", cap)
        self.begin_ambient_camera_rotation(rate=-0.1)
        self.wait(3)
        self.stop_ambient_camera_rotation()
        self.wait(0.3)


# ───────────────────────── M1 第 13 頁：查表不管上下文 ─────────────────────────
class SameVector(Lesson):
    SENTS = [("我用了三年的手機，品牌是", "蘋果"), ("早餐吃了一顆", "蘋果"), ("果園寄來的一箱", "蘋果")]

    def column(self, x, y):
        # 同一串數字（顏色深淺＝數字大小，三條完全一樣）
        rng = np.random.default_rng(3)
        vals = rng.uniform(0.15, 1, 6)
        cells = VGroup(*[Square(0.28, stroke_color=INK, stroke_width=1.5, fill_color=INK, fill_opacity=v)
                         for v in vals]).arrange(DOWN, buff=0).move_to(p(x, y))
        return cells

    def construct(self):
        self.note("示意：顏色深淺代表數字")
        rows = VGroup()
        cols = VGroup()
        links = VGroup()
        for i, (pre, w) in enumerate(self.SENTS):
            y = 2.3 - i * 1.95
            a = T(pre, 30)
            b = T(w, 30)
            line = VGroup(a, b).arrange(RIGHT, buff=0.05)
            line.move_to(p(-3.7, y), aligned_edge=ORIGIN).to_edge(LEFT, buff=0.5)
            box = SurroundingRectangle(b, color=Q, stroke_width=4, buff=0.08)
            col = self.column(0.9, y)
            rows.add(VGroup(line, box))
            cols.add(col)
            links.add(arrow(box.get_right() + RIGHT * 0.1, col.get_left() + LEFT * 0.1, MUTED, 4))

        self.next_section("lookup")
        self.play(LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.3))
        self.play(LaggedStart(*[AnimationGroup(GrowArrow(l), FadeIn(c)) for l, c in zip(links, cols)],
                              lag_ratio=0.3))
        self.say("查表：三句話的「蘋果」拿到一模一樣的數字")
        self.wait(0.5)

        self.next_section("map")
        pl = plane(p(4.4, 0.2), 4.8, 5.2)
        brand = region(p(5.5, 1.5), 2.1, 1.4, BLUE, BLUE_SOFT, "手機品牌")
        fruit = region(p(5.5, -1.3), 2.1, 1.4, WARM, WARM_SOFT, "水果", DOWN)
        dot = Dot(p(3.6, 0.1), radius=0.13, color=INK)
        lab = T("「果」", 26).next_to(dot, LEFT, buff=0.12)
        self.play(FadeIn(pl, brand, fruit))
        self.play(*[c.animate.set_opacity(0.35) for c in cols],
                  *[TransformFromCopy(c, dot) for c in cols], FadeIn(lab))
        self.say("在「意思的地圖」上是同一個點：哪一個意思都不是")
        self.wait(1)


# ───────────────────────── M2 第 14 頁：真實模型，一層一層分開 ─────────────────────────
class ProbeLayers(Lesson):
    SHOW = [0, 1, 2, 3, 4, 6, 8, 10, 12]

    def construct(self):
        data = json.loads((HERE / "data" / "probe.json").read_text(encoding="utf-8"))
        layers = [np.array(c) for c in data["layers"]]
        top = max(np.abs(layers[L]).max() for L in self.SHOW)
        S, C = 2.6 / top, p(-2.6, 0.25)                 # 2D 座標 → 畫面
        to_xy = lambda c: C + p(c[0] * S, c[1] * S)
        self.add(VGroup(T("講師本機 CPU 實跑：和 lab C1", 20, MUTED), T("同樣 8 句、Qwen2.5-0.5B；2D＝PCA 投影", 20, MUTED))
                 .arrange(DOWN, aligned_edge=LEFT, buff=0.08).move_to(p(4.3, -2.75)))
        pl = plane(C, 6.2, 6.0)
        legend = VGroup(
            T("手機品牌", 26, BLUE), *[T(s, 21, BLUE) for s in data["brand"]],
            T("水果", 26, WARM).shift(DOWN * 0.2), *[T(s, 21, WARM) for s in data["fruit"]],
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14).move_to(p(4.3, 0.3))
        legend[5].shift(DOWN * 0.15)
        for m in legend[6:]:
            m.shift(DOWN * 0.15)
        dots = VGroup(*[Dot(to_xy(layers[0][i]), radius=0.13, color=BLUE if i < 4 else WARM,
                            fill_opacity=0.85) for i in range(8)])
        layer_lab = T("第 0 層（查表）", 30).move_to(C + p(0, 3.35))

        self.next_section("layer0")
        self.play(FadeIn(pl, legend, layer_lab))
        self.play(LaggedStart(*[GrowFromCenter(d) for d in dots], lag_ratio=0.1))
        self.say("第 0 層＝查表：8 句的「果」疊在同一個點")
        self.wait(0.5)

        self.next_section("layers")
        self.say("一層一層往上：前面的字被加進來，點開始分開")
        for L in self.SHOW[1:]:
            new_lab = T(f"第 {L} 層", 30).move_to(layer_lab)
            self.play(*[d.animate.move_to(to_xy(layers[L][i])) for i, d in enumerate(dots)],
                      Transform(layer_lab, new_lab), run_time=0.7)
        self.wait(0.5)

        self.next_section("clusters")
        g_b = SurroundingRectangle(VGroup(*dots[:4]), color=BLUE, buff=0.25, corner_radius=0.3)
        g_f = SurroundingRectangle(VGroup(*dots[4:]), color=WARM, buff=0.25, corner_radius=0.3)
        self.play(Create(g_b), Create(g_f))
        self.say("第 12 層：手機的靠在一起，水果的靠在一起")
        self.wait(1)


# ───────────────────────── M3 第 15 頁：E′ ＝ E ＋ ΔE ─────────────────────────
class DeltaE(Lesson):
    def construct(self):
        self.note("示意：方向是畫的")
        sent = VGroup(T("手機", 32), T("品牌", 32), T("是", 32), T("蘋果", 32)).arrange(RIGHT, buff=0.05)
        sent.move_to(p(-3.6, 2.9))
        box = SurroundingRectangle(sent[3], color=Q, stroke_width=4, buff=0.08)
        o = p(-1.2, -1.6)
        pl = plane(p(0.9, 0.0), 6.8, 5.2)
        brand = region(p(2.7, 1.3), 2.6, 1.4, BLUE, BLUE_SOFT, "手機品牌")
        fruit = region(p(3.1, -1.4), 2.4, 1.2, WARM, WARM_SOFT, "水果", DOWN)
        tip = p(1.6, -0.1)
        e = arrow(o, tip, INK, 6)
        e_lab = vec("E", "", 32).next_to(e.get_center(), UL, buff=0.1)

        self.next_section("E")
        self.play(FadeIn(sent, box, pl, brand, fruit))
        self.play(GrowArrow(e), FadeIn(e_lab))
        self.say("查表的 E：停在兩個意思中間")
        self.wait(0.5)

        self.next_section("dE")
        tip2 = p(2.6, 1.25)
        d = arrow(tip, tip2, DELTA, 6)
        d_lab = VGroup(T("Δ", 32, DELTA), vec("E", "", 32, DELTA)).arrange(RIGHT, buff=0.02).next_to(d, RIGHT, buff=0.1)
        self.play(GrowArrow(d), FadeIn(d_lab))
        self.say("注意力算出一支箭頭 ΔE")
        self.wait(0.5)

        self.next_section("E_prime")
        e2 = arrow(o, tip2, TEAL, 7)
        e2_lab = VGroup(vec("E", "", 32, TEAL), T("′ ＝ E ＋ ΔE", 30, TEAL)).arrange(RIGHT, buff=0.02)
        e2_lab.move_to(p(-0.9, 0.55))
        chips = VGroup(*[SurroundingRectangle(sent[i], color=BLUE, stroke_width=3, buff=0.06) for i in (0, 1)])
        lines = VGroup(*[DashedLine(c.get_bottom(), d.get_center(), color=DELTA, stroke_width=2)
                         for c in chips])
        self.play(GrowArrow(e2), FadeIn(e2_lab), e.animate.set_opacity(0.3))
        self.play(FadeIn(chips), Create(lines))
        self.say("加上去：向量移進「手機品牌」；ΔE 從前面相關的字來")
        self.wait(1)


# ───────────────────────── M3b 第 16 頁：一次一支箭頭 ─────────────────────────
class OneAtATime(Lesson):
    def construct(self):
        self.note("示意：方向是畫的")
        words = VGroup(*[word_box(w, 30) for w in ["左下角", "裂了", "的", "螢幕"]]).arrange(RIGHT, buff=0.25)
        words.move_to(p(-3.3, 2.95))
        o = p(-4.3, -2.2)
        pl = plane(p(0.6, -0.1), 9.6, 4.6)
        t1, t2, t3 = p(-0.9, -0.6), p(1.8, 0.4), p(3.8, 1.6)
        e = arrow(o, t1, INK, 6)
        l1 = T("螢幕", 28).next_to(t1, RIGHT, buff=0.15).shift(DOWN * 0.35)

        self.next_section("screen")
        self.play(FadeIn(words, pl))
        self.play(words[3][0].animate.set_stroke(Q, 4), GrowArrow(e), FadeIn(l1))
        self.say("「螢幕」查表的 E")
        self.wait(0.4)

        self.next_section("cracked")
        d1 = arrow(t1, t2, DELTA, 6)
        l2 = T("裂了的螢幕", 28).next_to(t2, RIGHT, buff=0.15).shift(DOWN * 0.35)
        link1 = DashedLine(words[1].get_bottom(), d1.get_center(), color=DELTA, stroke_width=2)
        self.play(Create(link1), GrowArrow(d1), FadeIn(l2), l1.animate.set_opacity(0.35))
        self.say("「裂了」加一支箭頭")
        self.wait(0.4)

        self.next_section("corner")
        d2 = arrow(t2, t3, DELTA, 6)
        l3 = T("左下角裂了的螢幕", 28, TEAL).next_to(t3, UP, buff=0.15)
        link2 = DashedLine(words[0].get_bottom(), d2.get_center(), color=DELTA, stroke_width=2)
        self.play(d1.animate.set_opacity(0.35), link1.animate.set_opacity(0.35), l2.animate.set_opacity(0.35))
        self.play(Create(link2), GrowArrow(d2), FadeIn(l3))
        self.say("「左下角」再加一支：意思一次精確一點")
        self.wait(1)


# ───────────────────────── 第 18–21 頁共用：四個字的例子 ─────────────────────────
WORDS = ["藍色", "無線", "耳機", "壞了"]
SCORES = np.array([[3.0, 0.4, 0.6, 0.2],     # 示意：編的分數
                   [0.5, 3.0, 0.8, 0.3],
                   [3.2, 3.6, 1.2, 2.4],
                   [0.4, 0.6, 3.4, 1.4]])
D = 4
HID, HEAD = 896, 64                           # Qwen2.5-0.5B：隱藏維度、每個頭的維度


def masked_weights():
    n = len(WORDS)
    m = np.where(np.tril(np.ones((n, n))) > 0, SCORES / np.sqrt(D), -np.inf)
    return np.exp(m) / np.exp(m).sum(axis=1, keepdims=True)


def chain_column(x, top_y, word, letter, wname, color, i, size=28):
    """字 ↓ E ↓ W ↓ q（像 3b1b 那樣直的一條）"""
    w = word_box(word, size).move_to(p(x, top_y))
    a1 = arrow(w.get_bottom() + DOWN * 0.08, w.get_bottom() + DOWN * 0.5, INK, 3)
    e = vec("E", str(i + 1), size).next_to(a1, DOWN, buff=0.08)
    a2 = arrow(e.get_bottom() + DOWN * 0.08, e.get_bottom() + DOWN * 0.75, color, 4)
    wl = sub("W", wname, 22, color).next_to(a2, RIGHT, buff=0.06)
    out = vec(letter, str(i + 1), size, color).next_to(a2, DOWN, buff=0.08)
    return VGroup(w, a1, e, a2, wl, out)


# ───────────────────────── M4 第 18 頁：Query ─────────────────────────
class Query(Lesson):
    def construct(self):
        self.note("示意：例子是編的")
        words = VGroup(*[word_box(w, 32) for w in WORDS]).arrange(RIGHT, buff=0.5).move_to(p(-2.5, 2.2))
        ask = bubble("前面有形容我的字嗎？", 28).next_to(words[2], UP, buff=0.25).shift(RIGHT * 1.2)
        tail = Line(ask.get_bottom() + LEFT * 0.9, words[2].get_top() + UP * 0.05, color=Q_TEXT, stroke_width=2)

        self.next_section("ask")
        self.play(FadeIn(words))
        self.play(words[2][0].animate.set_stroke(Q, 4), FadeIn(ask), Create(tail))
        self.say("「耳機」想問一個問題")
        self.wait(0.4)

        self.next_section("W_Q")
        e = bar(-3.5, -0.75, 2.4, INK, "嵌入 E", f"{HID} 個數字")
        q = bar(1.5, -0.75, 0.8, Q_TEXT, "query q", f"{HEAD} 個數字")
        a0 = arrow(words[2].get_bottom() + DOWN * 0.1, e[1].get_top() + UP * 0.1 + RIGHT * 0.2, INK, 3)
        aq = arrow(p(-3.1, -0.75), p(1.1, -0.75), Q, 6)
        wq = VGroup(T("×", 28, Q_TEXT), sub("W", "Q", 30, Q_TEXT)).arrange(RIGHT, buff=0.1).next_to(aq, UP, buff=0.1)
        lin = VGroup(T(f"W_Q ＝ nn.Linear({HID}, {HEAD})", 24, Q_TEXT), T("裡面的數字是訓練出來的", 24, Q_TEXT))
        lin.arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to(p(4.4, -0.75))
        self.play(GrowArrow(a0), FadeIn(e))
        self.play(GrowArrow(aq), FadeIn(wq), FadeIn(q))
        self.play(FadeIn(lin))
        self.say(f"把這個問題寫成數字：q ＝ W_Q × E（{HID} → {HEAD}）")
        self.wait(0.6)

        self.next_section("every_word")
        cols = VGroup(*[chain_column(x, 1.75, w, "q", "Q", Q_TEXT, i)
                        for i, (w, x) in enumerate(zip(WORDS, [-4.5, -2.2, 0.1, 2.4]))])
        self.play(FadeOut(e, q, a0, aq, wq, lin, ask, tail))
        self.play(ReplacementTransform(words, VGroup(*[c[0] for c in cols])))
        self.play(LaggedStart(*[FadeIn(c[1:]) for c in cols], lag_ratio=0.2))
        same = T("同一個 W_Q", 28, Q_TEXT).move_to(p(4.9, 0.3))
        self.play(FadeIn(same))
        self.say("每個字都乘同一個 W_Q，各得一個 query")
        self.wait(1)


# ───────────────────────── M4b 第 19 頁：Key ─────────────────────────
class Key(Lesson):
    # 2D 示意：q·k 剛好等於第 20 頁「耳機」那一列的分數 3.2、3.6、1.2、2.4
    QV = np.array([2.0, 1.0])
    KV = {"藍色": np.array([1.2, 0.8]), "無線": np.array([1.4, 0.8]),
          "耳機": np.array([0.9, -0.6]), "壞了": np.array([0.2, 2.0])}

    def construct(self):
        self.note("示意：64 維畫成 2 維")
        cols = VGroup(*[chain_column(x, 2.85, w, "k", "K", K_TEXT, i, 26)
                        for i, (w, x) in enumerate(zip(WORDS, [-6.0, -4.5, -3.0, -1.5]))])
        ans = VGroup(*[bubble("我是形容詞", 22, K_TEXT, K_SOFT).next_to(cols[i][5], DOWN, buff=0.3)
                       for i in (0, 1)])
        ans[1].shift(DOWN * 0.75)

        self.next_section("keys")
        self.play(LaggedStart(*[FadeIn(c) for c in cols], lag_ratio=0.2))
        self.play(FadeIn(ans))
        self.say("每個字也用 W_K 算一個 key：我能回答什麼")
        self.wait(0.4)

        self.next_section("space")
        O, S = p(2.2, -1.6), 1.5
        pl = plane(p(3.6, -0.2), 5.6, 5.0)
        title = T("query／key 空間", 26, MUTED).next_to(pl, UP, buff=0.08)
        q = arrow(O, O + S * p(*self.QV), Q, 7)
        ql = vec("q", "3", 28, Q_TEXT).next_to(q.get_end(), RIGHT, buff=0.1)
        ks = VGroup()
        for i, w in enumerate(WORDS):
            k = arrow(O, O + S * p(*self.KV[w]), K, 5)
            side = {"藍色": UL, "無線": UR, "耳機": DOWN, "壞了": UP}[w]
            lab = T(w, 22, K_TEXT).next_to(k.get_end(), side, buff=0.08)
            ks.add(VGroup(k, lab))
        self.play(FadeIn(pl, title), GrowArrow(q), FadeIn(ql))
        self.play(LaggedStart(*[FadeIn(k) for k in ks], lag_ratio=0.2))
        self.say("「耳機」的 q 和「藍色」「無線」的 k 方向接近")
        self.wait(0.4)

        self.next_section("dot")
        vals = VGroup(*[T(f"「耳機」的 q · 「{w}」的 k ＝ {float(self.QV @ self.KV[w]):.1f}", 24,
                          K_TEXT if w in ("藍色", "無線") else MUTED) for w in WORDS])
        vals.arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(p(-3.8, -1.7))
        self.play(FadeOut(ans), LaggedStart(*[FadeIn(v) for v in vals], lag_ratio=0.2))
        self.say("內積（D4-2 的 cosine 再乘上長度）：越對得上，數字越大")
        self.wait(1)


# ───────────────────────── M5 第 20–21 頁：分數方格 ─────────────────────────
class ScoreGrid(Lesson):
    CELL = 0.95
    X0, Y0 = -1.9, 0.5          # 左上第一格的中心

    def pos(self, r, c):
        return np.array([self.X0 + c * self.CELL, self.Y0 - r * self.CELL, 0])

    def dot(self, r, c, value, top):
        # 圓面積跟數值成正比
        return Dot(self.pos(r, c), radius=0.39 * np.sqrt(value / top), color="#6b7280")

    def square(self, r, c, **kw):
        return Square(self.CELL, **kw).move_to(self.pos(r, c))

    def column(self, texts, title, color):
        x = 4.3
        head = T(title, 24, color).move_to([x, 1.45, 0])
        items = VGroup(*[T(f"{w}　{t}", 28, color).move_to([x, 0.7 - i * 0.65, 0])
                         for i, (w, t) in enumerate(zip(WORDS, texts))])
        return head, items

    def step(self, start, end, name=None, color=INK, side=UP):
        a = Arrow(start, end, buff=0, stroke_width=3.5, color=color, max_tip_length_to_length_ratio=0.3)
        if not name:
            return VGroup(a)
        return VGroup(a, sub("W", name, 21, color).next_to(a, side, buff=0.05))

    def row_head(self, r, word):
        y = self.pos(r, 0)[1]
        at = lambda x: np.array([x, y, 0])
        return VGroup(T(word, 26).move_to(at(-6.35)),
                      self.step(at(-5.9), at(-5.4)),
                      vec("E", str(r + 1), 26).move_to(at(-5.0)),
                      self.step(at(-4.6), at(-3.55), "Q", Q_TEXT),
                      vec("q", str(r + 1), 26, Q_TEXT).move_to(at(-3.1)))

    def col_head(self, c, word):
        x = self.pos(0, c)[0]
        at = lambda y: np.array([x, y, 0])
        return VGroup(T(word, 26).move_to(at(3.55)),
                      self.step(at(3.28), at(2.98)),
                      vec("E", str(c + 1), 26).move_to(at(2.66)),
                      self.step(at(2.38), at(1.68), "K", K_TEXT, RIGHT),
                      vec("k", str(c + 1), 26, K_TEXT).move_to(at(1.35)))

    def construct(self):
        n = len(WORDS)
        grid = VGroup(*[self.square(r, c, stroke_color=LINE, stroke_width=2)
                        for r in range(n) for c in range(n)])
        rows = VGroup(*[self.row_head(r, w) for r, w in enumerate(WORDS)])
        cols = VGroup(*[self.col_head(c, w) for c, w in enumerate(WORDS)])
        row_title = T("每一列：誰在問（query）", 22, Q_TEXT).move_to([-4.9, 1.35, 0])
        col_title = T("每一欄：誰在回答（key）", 22, K_TEXT).move_to([-4.9, 2.66, 0])
        self.note("示意：分數是編的")

        # 1：空方格
        self.next_section("grid")
        self.play(FadeIn(grid, row_title, col_title))
        self.play(LaggedStart(*[FadeIn(h) for h in rows], lag_ratio=0.2))
        self.play(LaggedStart(*[FadeIn(h) for h in cols], lag_ratio=0.2))
        self.say("每一格：這一列的 q 和這一欄的 k 做內積")
        self.wait(0.3)

        # 2：耳機那一列
        self.next_section("row")
        band = Rectangle(width=n * self.CELL, height=self.CELL, stroke_color=Q, stroke_width=5,
                         fill_color=Q_SOFT, fill_opacity=1).move_to((self.pos(2, 0) + self.pos(2, n - 1)) / 2)
        top = SCORES.max()
        row_dots = VGroup(*[self.dot(2, c, SCORES[2, c], top) for c in range(n)])
        self.play(FadeIn(band))
        self.bring_to_front(grid)
        self.play(LaggedStart(*[GrowFromCenter(d) for d in row_dots], lag_ratio=0.4), run_time=1.6)
        self.say("先看「耳機」這一列：點越大，越對得上")
        self.wait(0.3)

        # 3：整張
        self.next_section("all")
        others = VGroup(*[self.dot(r, c, SCORES[r, c], top)
                          for r in range(n) for c in range(n) if r != 2])
        self.play(LaggedStart(*[GrowFromCenter(d) for d in others], lag_ratio=0.08), run_time=1.5)
        self.say("每個字都問一次，就填滿整張方格")
        self.wait(0.3)

        # 4：一列 ÷√d → softmax
        self.next_section("softmax")
        raw = SCORES[2]
        scaled = raw / np.sqrt(D)
        weight = np.exp(scaled) / np.exp(scaled).sum()
        self.play(others.animate.set_opacity(0.15))
        h1, c1 = self.column([f"{v:.1f}" for v in raw], "分數", INK)
        self.play(FadeIn(h1, c1))
        h2, c2 = self.column([f"{v:.1f}" for v in scaled], f"÷ √d（d＝{D}）", INK)
        self.play(Transform(h1, h2), Transform(c1, c2))
        h3, c3 = self.column([f"{v:.2f}" for v in weight], "softmax：加起來＝1", Q_TEXT)
        self.play(Transform(h1, h3), Transform(c1, c3),
                  *[Transform(d, self.dot(2, c, weight[c], 1.0)) for c, d in enumerate(row_dots)])
        self.say("一列分數 → 一列「看多少」")
        self.wait(0.5)

        # 5：遮罩
        self.next_section("mask")
        reds = VGroup(*[self.square(r, c, stroke_color=MASK, stroke_width=3, fill_color=MASK_SOFT, fill_opacity=1)
                        for r in range(n) for c in range(r + 1, n)])
        infs = VGroup(*[T("−∞", 30, MASK).move_to(self.pos(r, c))
                        for r in range(n) for c in range(r + 1, n)])
        self.play(FadeOut(h1, c1))
        self.play(FadeIn(reds))
        self.play(FadeIn(infs))
        self.say("只能往前看：後面的字，分數設成 −∞")
        self.wait(0.5)

        # 6：遮罩後再 softmax
        self.next_section("masked_softmax")
        w = masked_weights()
        zeros = VGroup(*[T("0", 30, MASK).move_to(m) for m in infs])
        new = [self.dot(r, c, w[r, c], 1.0) for r in range(n) for c in range(r + 1)]
        self.play(Transform(infs, zeros), FadeOut(row_dots, others), *[GrowFromCenter(d) for d in new])
        h4, c4 = self.column([f"{v:.2f}" for v in w[2]], "「耳機」這一列", Q_TEXT)
        self.play(FadeIn(h4, c4))
        self.say("softmax 之後，−∞ 變成 0；每一列還是加起來＝1")
        self.wait(1)


# ───────────────────────── M6 第 22 頁：Value → ΔE ─────────────────────────
class ValueSum(Lesson):
    VV = {"藍色": np.array([0.2, 1.9]), "無線": np.array([1.8, 0.9]),
          "耳機": np.array([1.2, -0.6]), "壞了": np.array([-1.4, -1.0])}   # 示意：每個字的 value（2D）

    def construct(self):
        self.note("示意：權重沿用上一頁；value 的方向是畫的")
        w = masked_weights()[2]
        cols = VGroup(*[chain_column(x, 2.85, word, "v", "V", V_TEXT, i, 26)
                        for i, (word, x) in enumerate(zip(WORDS, [-6.0, -4.5, -3.0, -1.5]))])
        ws = VGroup(*[T(f"× {w[i]:.2f}", 26, Q_TEXT).next_to(cols[i][5], DOWN, buff=0.25)
                      for i in range(4)])

        self.next_section("values")
        self.play(LaggedStart(*[FadeIn(c) for c in cols], lag_ratio=0.2))
        self.say("每個字再用 W_V 算一個 value：如果被看到，要加進什麼")
        self.wait(0.4)

        self.next_section("sum")
        O, S = p(1.0, -2.2), 2.6
        pl = plane(p(3.6, -0.2), 6.6, 5.0)
        self.play(FadeIn(ws), FadeIn(pl))
        start = O
        pieces = VGroup()
        for i, word in enumerate(WORDS):
            if w[i] < 1e-6:
                continue
            end = start + S * w[i] * p(*self.VV[word])
            a = arrow(start, end, V, 5, 0.4)
            lab = T(f"{w[i]:.2f} × v{i + 1}", 22, V_TEXT).next_to(a.get_center(), [LEFT, UP, RIGHT][len(pieces)], buff=0.15)
            pieces.add(VGroup(a, lab))
            start = end
        self.play(LaggedStart(*[GrowArrow(pc[0]) for pc in pieces], *[FadeIn(pc[1]) for pc in pieces], lag_ratio=0.3))
        d = arrow(O, start, DELTA, 7)
        dl = T("ΔE", 30, DELTA).next_to(d.get_center(), DR, buff=0.1)
        zero = T("壞了：權重 0，不加", 22, MUTED).move_to(p(-3.8, -2.2))
        self.play(GrowArrow(d), FadeIn(dl), FadeIn(zero))
        self.say("照權重縮放，頭接尾加起來 ＝ ΔE")
        self.wait(0.4)

        self.next_section("add")
        reg = region(p(5.6, 1.25), 2.0, 1.1, TEAL, "#e7f5f2", "藍色無線耳機")
        e = arrow(O, O + p(1.8, 0.6), INK, 6)
        el = T("E（耳機）", 24).next_to(e.get_end(), DOWN, buff=0.15)
        self.play(FadeOut(pieces), FadeIn(reg), GrowArrow(e), FadeIn(el))
        shift = e.get_end() - d.get_start()
        self.play(VGroup(d, dl).animate.shift(shift))
        e2 = arrow(e.get_start(), d.get_end(), TEAL, 7)
        e2l = T("E′ ＝ E ＋ ΔE", 26, TEAL).move_to(e2.get_center() + p(-1.2, 0.55))
        self.play(GrowArrow(e2), FadeIn(e2l))
        self.say("回到第 15 頁：E′ ＝ E ＋ ΔE")
        self.wait(1)


# ───────────────────────── M7 第 27 頁：方格是 n × n ─────────────────────────
class GridGrows(Lesson):
    def construct(self):
        txt = (HERE.parent / "materials" / "outputs" / "C4.txt").read_text(encoding="utf-8")
        rows = re.findall(r"n＝([\d,]+) → 一張方格 ([\d,]+) 格，是一張客服單的 ([\d,]+) 倍", txt)
        heads = re.search(r"(\d+) 層 × 每層 (\d+) 個頭 ＝ 每次要算 (\d+) 張", txt).groups()
        (n0, c0, _), (n1, c1, r1), (n2, c2, r2) = rows
        self.note("數字：lab C4（講師本機實跑）")
        side = 5.4
        C = p(-1.6, 0.2)

        self.next_section("ticket")
        n = int(n0)
        g = VGroup(*[Line(C + p(-2, -2 + 4 * i / n), C + p(2, -2 + 4 * i / n), stroke_width=1, color=LINE)
                     for i in range(n + 1)],
                   *[Line(C + p(-2 + 4 * i / n, -2), C + p(-2 + 4 * i / n, 2), stroke_width=1, color=LINE)
                     for i in range(n + 1)])
        sq = Square(4, stroke_color=Q, stroke_width=4).move_to(C)
        l0 = VGroup(T("一張客服單", 30), T(f"{n0} × {n0} ＝ {c0} 格", 30)).arrange(DOWN, buff=0.15).move_to(p(4.4, 1.0))
        self.play(Create(g), Create(sq), run_time=1.2)
        self.play(FadeIn(l0))
        self.say("方格是 n × n：每個 token 和每個 token 都比一次")
        self.wait(0.4)

        self.next_section("1000")
        big = Square(side, stroke_color=INK, stroke_width=3, fill_color=FAINT, fill_opacity=1).move_to(C)
        small = VGroup(g, sq)
        tiny_side = side * int(n0) / int(n1.replace(",", ""))
        corner = C + p(-side / 2, side / 2)
        l1 = VGroup(T(f"{n1} 個 token", 30), T(f"{c1} 格", 30)).arrange(DOWN, buff=0.15).move_to(p(4.4, 1.0))
        l1b = T(f"（{r1} 倍）", 28, MUTED).next_to(l1, DOWN, buff=0.15)
        self.play(FadeIn(big), small.animate.scale(tiny_side / 4).move_to(corner + p(tiny_side / 2, -tiny_side / 2)),
                  FadeOut(l0), run_time=1.5)
        self.bring_to_front(small)
        dot_lab = T("一張客服單 →", 22, Q_TEXT).next_to(small, LEFT, buff=0.1)
        self.play(FadeIn(l1, l1b, dot_lab))
        self.say("token 多 43 倍，格子多 1,890 倍")
        self.wait(0.4)

        self.next_section("4000")
        quarter = side * int(n1.replace(",", "")) / int(n2.replace(",", ""))
        k1 = VGroup(big, small, dot_lab)
        big2 = Square(side, stroke_color=INK, stroke_width=3).move_to(C)
        l2 = VGroup(T(f"{n2} 個 token", 30), T(f"{c2} 格", 30)).arrange(DOWN, buff=0.15).move_to(p(4.4, 1.0))
        l2b = T(f"（{r2} 倍）", 28, MUTED).next_to(l2, DOWN, buff=0.15)
        l3 = T(f"Qwen2.5-0.5B 有 {heads[0]} 層 × {heads[1]} 個頭：每次要算 {heads[2]} 張這樣的方格", 24, MUTED)
        l3.move_to(p(0, -3.0))
        self.play(FadeOut(dot_lab), FadeOut(l1, l1b),
                  VGroup(big, small).animate.scale(quarter / side).move_to(corner + p(quarter / 2, -quarter / 2)),
                  FadeIn(big2), run_time=1.5)
        self.play(FadeIn(l2, l2b, l3))
        self.say("token 變 4 倍，格子變 16 倍：長文件又貴又慢")
        self.wait(1)


# ───────────────────────── M8 第 28 頁：self vs cross ─────────────────────────
class SelfCross(Lesson):
    CELL = 1.0

    def grid(self, rows, cols, weights, x0, y0, row_color, col_color, row_icons=False):
        n_r, n_c = len(rows), len(cols)
        pos = lambda r, c: p(x0 + c * self.CELL, y0 - r * self.CELL)
        g = VGroup(*[Square(self.CELL, stroke_color=LINE, stroke_width=2).move_to(pos(r, c))
                     for r in range(n_r) for c in range(n_c)])
        dots = VGroup(*[Dot(pos(r, c), radius=0.33 * np.sqrt(weights[r, c]), color="#6b7280")
                        for r in range(n_r) for c in range(n_c) if weights[r, c] > 1e-6])
        if row_icons:
            colors = ["#f2a3b3", "#cfe3c8", "#e9c46a", "#a8c5e6"]
            rl = VGroup(*[VGroup(Square(0.45, fill_color=colors[r], fill_opacity=1, stroke_color=INK, stroke_width=1),
                                 T(f"塊{r + 1}", 22, Q_TEXT)).arrange(RIGHT, buff=0.12)
                          .next_to(pos(r, 0), LEFT, buff=0.55) for r in range(n_r)])
        else:
            rl = VGroup(*[T(w, 26, row_color).next_to(pos(r, 0), LEFT, buff=0.55) for r, w in enumerate(rows)])
        cl = VGroup(*[T(w, 24, col_color).rotate(PI / 5).next_to(pos(0, c), UP, buff=0.55) for c, w in enumerate(cols)])
        return VGroup(g, dots, rl, cl)

    def construct(self):
        self.note("示意：權重是編的")
        ws = masked_weights()
        x0, y0 = -2.6, 1.15
        self_g = self.grid(WORDS, WORDS, ws, x0, y0, Q_TEXT, K_TEXT)
        t1 = T("self-attention：列和欄是同一句", 30).move_to(p(0, 3.4))
        side = VGroup(T("Q：這一句", 26, Q_TEXT), T("K、V：同一句", 26, K_TEXT),
                      T("遮罩：只看前面", 26, MASK)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        side.move_to(p(2.6, 0.6), aligned_edge=LEFT)

        self.next_section("self")
        self.play(FadeIn(t1), FadeIn(self_g))
        self.play(FadeIn(side))
        self.say("GPT 的每一層：一句話裡的字互相看（今天算的）")
        self.wait(0.4)

        self.next_section("cross")
        rng = np.random.default_rng(1)
        cw = rng.uniform(0.05, 1, (4, 4)) ** 3
        cw[0, 2] = cw[1, 2] = 2.5
        cw[2, 1] = cw[3, 3] = 2.5
        cw = cw / cw.sum(1, keepdims=True)
        prompt = ["a", "pink", "backpack", "park"]
        cross_g = self.grid(WORDS, prompt, cw, x0, y0, Q_TEXT, K_TEXT, row_icons=True)
        t2 = T("cross-attention：列＝圖的小塊，欄＝提示詞", 30).move_to(t1)
        side2 = VGroup(T("Q：圖的每一塊", 26, Q_TEXT), T("K、V：提示詞的字", 26, K_TEXT),
                       T("不用遮罩：提示詞", 26, MUTED), T("整句都看得到", 26, MUTED)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        side2.move_to(side, aligned_edge=LEFT)
        self.play(Transform(t1, t2), Transform(self_g, cross_g), Transform(side, side2), run_time=1.5)
        self.say("L14：圖的每一塊，去查提示詞的每一個字")
        self.wait(0.4)

        self.next_section("same_formula")
        f = VGroup(T("式子一樣：", 28), formula_line(28, INK, "，只換了 K、V 從哪裡來")).arrange(RIGHT, buff=0.1)
        f.move_to(p(0, -2.75))
        box = SurroundingRectangle(f, color=TEAL, buff=0.15, corner_radius=0.1)
        self.play(FadeIn(f), Create(box))
        self.say("同一招：每一塊各得到一支 ΔE，把文字的意思加進圖裡")
        self.wait(1)


# ───────────────────────── M9 第 29 頁：IP-Adapter ＝ 兩個 cross-attention 相加 ─────────────────────────
class TwoCrossAdd(Lesson):
    CELL = 0.62

    def small(self, cols, x0, y0, seed, col_color):
        rng = np.random.default_rng(seed)
        w = rng.uniform(0.05, 1, (4, len(cols))) ** 2
        w = w / w.sum(1, keepdims=True)
        pos = lambda r, c: p(x0 + c * self.CELL, y0 - r * self.CELL)
        g = VGroup(*[Square(self.CELL, stroke_color=LINE, stroke_width=2).move_to(pos(r, c))
                     for r in range(4) for c in range(len(cols))])
        dots = VGroup(*[Dot(pos(r, c), radius=0.26 * np.sqrt(w[r, c]), color="#6b7280")
                        for r in range(4) for c in range(len(cols))])
        cl = VGroup(*[T(s, 20, col_color).rotate(PI / 4).next_to(pos(0, c), UP, buff=0.35)
                      for c, s in enumerate(cols)])
        return VGroup(g, dots, cl)

    def construct(self):
        self.note("示意：權重是編的")
        colors = ["#f2a3b3", "#cfe3c8", "#e9c46a", "#a8c5e6"]
        rows = VGroup(*[VGroup(Square(0.38, fill_color=colors[r], fill_opacity=1, stroke_color=INK, stroke_width=1),
                               T(f"塊{r + 1}", 20, Q_TEXT)).arrange(RIGHT, buff=0.1)
                        .move_to(p(-6.1, 1.0 - r * self.CELL)) for r in range(4)])
        qlab = T("同一組 Q", 22, Q_TEXT).next_to(rows, UP, buff=0.3)
        left = self.small(["a", "pink", "backpack", "park"], -4.6, 1.0, 2, K_TEXT)
        lt = VGroup(T("SD1.5 原本的（凍結）", 24), T("K、V 來自提示詞", 24, K_TEXT)).arrange(DOWN, buff=0.1)
        lt.move_to(p(-3.67, 3.0))
        ld = T("ΔE（文字）", 28, DELTA).next_to(left[0], DOWN, buff=0.25)

        self.next_section("text")
        self.play(FadeIn(rows, qlab, lt, left))
        self.play(FadeIn(ld))
        self.say("圖的每一塊先查提示詞：L14 學過的 cross-attention")
        self.wait(0.4)

        self.next_section("photo")
        right = self.small(["照1", "照2", "照3", "照4"], 1.4, 1.0, 5, V_TEXT)
        rt = VGroup(T("IP-Adapter 多接的（訓練過）", 24), T("新的一組 key／value 矩陣，K、V 來自參考照", 24, V_TEXT))
        rt.arrange(DOWN, buff=0.1).move_to(p(2.33, 3.0))
        rd = T("ΔE（參考照）", 28, DELTA).next_to(right[0], DOWN, buff=0.25)
        links = VGroup(*[DashedLine(rows[r].get_right() + RIGHT * 0.1, p(1.4 - self.CELL / 2 - 0.05, 1.0 - r * self.CELL),
                                    color=Q, stroke_width=1.5, stroke_opacity=0.6) for r in range(4)])
        self.play(FadeIn(rt, right), Create(links))
        self.play(FadeIn(rd))
        self.say("同一個 Q，再查一次參考照（參考照先變成 4 個 token）")
        self.wait(0.4)

        self.next_section("add")
        f = VGroup(T("ΔE ＝", 32), T("ΔE（文字）", 32, DELTA), T("＋", 32), T("scale", 32, WARM),
                   T("×", 32), T("ΔE（參考照）", 32, DELTA)).arrange(RIGHT, buff=0.15).move_to(p(0, -2.45))
        box = SurroundingRectangle(f, color=TEAL, buff=0.18, corner_radius=0.1)
        self.play(FadeIn(f), Create(box))
        self.say("L15 調的 scale（0.3／0.6／0.9）就是這個倍數；scale ＝ 0 等於沒裝", 28)
        self.wait(1)
