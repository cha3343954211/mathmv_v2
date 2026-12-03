"""EP.02《圆的面积为什么是 πr²》— 切拼流样片（无口播 / 无公式推导）。

全片只做四件事：切、拼、细分、卷回。
每一次「面积不变」都由刚体变换本身担保——不写一行推导。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, PI, Circle, Create, FadeIn, FadeOut, LaggedStart,
    Line, MathTex, Rectangle, Transform, VGroup, smooth,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper_core import Paper


class Ep02CircleArea(Paper):
    R = 2.25
    CY = 0.30                      # 圆心与梳形共同的竖直中心
    C = np.array([0.0, 0.30, 0.0])

    # ------------------------------------------------------------ helpers
    def bracket(self, x0, x1, y, label_tex=r"\pi r"):
        line = Line([x0, y, 0], [x1, y, 0], color=self.INK, stroke_width=1.5)
        tl = Line([x0, y - 0.09, 0], [x0, y + 0.09, 0], color=self.INK, stroke_width=1.5)
        tr = Line([x1, y - 0.09, 0], [x1, y + 0.09, 0], color=self.INK, stroke_width=1.5)
        lab = MathTex(label_tex, font_size=30, color=self.INK)
        lab.next_to(line, DOWN, buff=0.13)
        return VGroup(line, tl, tr, lab)

    def comb(self, n, hairline: float = 0.0, opacity: float = 1.0):
        pieces, width, height = self.comb_pieces(n, 0.0, self.R, self.CY)
        if hairline:
            pieces.set_stroke(width=hairline, opacity=opacity)
        return pieces, width, height

    def counter(self, n):
        t = MathTex(f"N={n}", font_size=26, color=self.MUTED)
        t.move_to([5.35, 3.05, 0])
        return t

    # ------------------------------------------------------------ board
    def construct(self):
        self.wait(0.12)

        # —— 一、一个圆，和它的半径 ——
        disc = Circle(
            radius=self.R, arc_center=self.C, color=self.INK, stroke_width=1.9,
            fill_color="#E9DFC9", fill_opacity=0.55,
        )
        self.play(Create(disc), run_time=1.8)
        self.log("pen")

        dot = Circle(radius=0.05, arc_center=self.C, color=self.INK,
                     stroke_width=0, fill_color=self.INK, fill_opacity=1.0)
        ang = -1.05
        ray = Line(self.C, self.C + self.R * np.array([np.cos(ang), np.sin(ang), 0]),
                   color=self.INK, stroke_width=1.6)
        r_lab = MathTex("r", font_size=34, color=self.INK)
        r_lab.next_to(ray.get_center(), DOWN + RIGHT, buff=0.10)
        self.play(FadeIn(dot), Create(ray), run_time=1.0)
        self.play(FadeIn(r_lab), run_time=0.5)

        q = MathTex("?", font_size=56, color=self.ACCENT)
        q.move_to(self.C + np.array([0.70, 0.50, 0]))
        self.play(FadeIn(q, shift=UP * 0.06), run_time=0.6)
        self.wait(1.6)

        # —— 二、切：八道刀痕 ——
        n = 8
        theta = 2 * PI / n
        seams = VGroup(*[
            Line(self.C, self.C + self.R * np.array([np.cos(i * theta), np.sin(i * theta), 0]),
                 color=self.INK, stroke_width=1.2)
            for i in range(n)
        ])
        self.play(LaggedStart(*[Create(s) for s in seams], lag_ratio=0.12), run_time=1.4)
        self.log("cut", "8")

        pieces = self.circle_pieces(n, self.C, self.R)
        self.play(FadeOut(disc), FadeOut(q), FadeOut(ray), FadeOut(r_lab), FadeOut(dot),
                  run_time=0.45)
        self.play(FadeIn(pieces), FadeOut(seams), run_time=0.45)

        # 轻微炸开：它们现在是八块独立的纸
        exploded = pieces.copy()
        for i, pc in enumerate(exploded):
            a = i * theta + theta / 2
            pc.shift(np.array([np.cos(a), np.sin(a), 0]) * 0.14)
        self.play(Transform(pieces, exploded), run_time=0.8)
        self.wait(0.6)

        # —— 三、拼：梳形 ——
        comb8, w8, h8 = self.comb(8)
        self.play(Transform(pieces, comb8), run_time=3.0, rate_func=smooth)
        self.log("slide", "comb8")

        base = self.CY - h8 / 2
        br = self.bracket(-w8 / 2, w8 / 2, base - 0.58)
        hbar = Line([-w8 / 2 - 0.32, base, 0], [-w8 / 2 - 0.32, base + h8, 0],
                    color=self.INK, stroke_width=1.5)
        h_lab = MathTex("r", font_size=30, color=self.INK)
        h_lab.next_to(hbar, LEFT, buff=0.12)
        self.play(Create(br[0]), Create(br[1]), Create(br[2]), run_time=0.6)
        self.play(FadeIn(br[3]), Create(hbar), FadeIn(h_lab), run_time=0.7)

        cnt = self.counter(8)
        self.play(FadeIn(cnt), run_time=0.4)
        self.wait(2.0)          # 看一会儿：底边 ≈ πr，高 = r
        self.log("pen")

        # —— 四、细分：8 → 16 → 32 → 64 ——
        steps = ((16, 0.0, 1.0, 1.7), (32, 0.9, 0.55, 1.7), (64, 0.55, 0.32, 1.3))
        for n2, hw, op, hold in steps:
            comb_n, wn, hn = self.comb(n2, hairline=hw, opacity=op)
            new_cnt = self.counter(n2)
            new_br = self.bracket(-wn / 2, wn / 2, self.CY - hn / 2 - 0.58)
            new_hbar = Line([-wn / 2 - 0.32, self.CY - hn / 2, 0],
                            [-wn / 2 - 0.32, self.CY + hn / 2, 0],
                            color=self.INK, stroke_width=1.5)
            self.play(FadeOut(pieces, run_time=0.30), FadeIn(comb_n, run_time=0.34))
            self.log("slide", f"comb{n2}")
            self.play(Transform(cnt, new_cnt), Transform(br, new_br),
                      Transform(hbar, new_hbar), run_time=0.45)
            pieces = comb_n
            self.wait(hold)

        # —— 五、极限：波浪边被拉直 ——
        border = Rectangle(
            width=wn, height=hn, stroke_color=self.INK, stroke_width=1.8,
        ).move_to([0, self.CY, 0])
        area = MathTex(r"S=\pi r^{2}", font_size=46, color=self.ACCENT)
        area.move_to([0, -2.55, 0])
        self.play(Create(border), run_time=0.9)
        self.play(FadeIn(area, shift=UP * 0.08), run_time=0.8)
        self.log("silent_start")
        self.wait(3.2)          # 真静音：什么都不发生
        self.log("silent_end")

        # —— 六、卷回：八块的梳形重新卷成圆 ——
        back8, w8b, h8b = self.comb(8)
        self.play(FadeOut(pieces, run_time=0.30), FadeOut(border, run_time=0.30),
                  FadeOut(br, run_time=0.30), FadeOut(hbar, run_time=0.30),
                  FadeOut(h_lab, run_time=0.30), FadeOut(cnt, run_time=0.30),
                  FadeIn(back8, run_time=0.34))
        self.log("slide", "back8")
        self.play(Transform(back8, self.circle_pieces(8, self.C, self.R)),
                  run_time=2.6, rate_func=smooth)
        self.log("slide", "roll")

        line = self.cn("切碎，重排，面积从未改变。", size=28, color=self.MUTED)
        line.move_to([0, -3.05, 0])
        self.play(FadeIn(line, shift=UP * 0.06), run_time=0.8)
        self.wait(3.2)
        self.play(FadeOut(line, run_time=0.7), FadeOut(area, run_time=0.7),
                  FadeOut(back8, run_time=0.7))
