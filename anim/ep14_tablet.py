"""EP.14《一道方程，两条路》— 平板录屏样片。

纯白板、三支笔、没有手：讲解靠的是笔迹的颜色和节奏。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Circle, Create, FadeIn, FadeOut, Line, MathTex, Text,
    VGroup, Write, config, linear,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import TimedScene

ROOT = Path(__file__).resolve().parents[1]
EVENTS = ROOT / "build" / "ep14_events.json"


class Ep14Tablet(TimedScene):
    TIMING = "build/timing_ep14.json"
    BG = "#FFFFFF"
    INK = "#1F2430"
    MUTED = "#9AA3AF"
    BLUE = "#2D6CDF"
    ORANGE = "#E07A2F"
    GREEN = "#18A05E"

    def setup(self):
        super().setup()
        self.events = []

    def tear_down(self):
        super().tear_down()
        EVENTS.write_text(json.dumps({"events": self.events}, ensure_ascii=False, indent=2),
                          encoding="utf-8")

    def log(self, kind):
        self.events.append({"kind": kind, "t": round(float(self.renderer.time), 3)})

    def write_marker(self, mob, color, pos, rt):
        """笔尖亮点跟着写。"""
        tip = Circle(radius=0.075, color=color, stroke_width=0, fill_color=color,
                     fill_opacity=0.9)
        tip.move_to(mob.get_left() + 0.05 * RIGHT)
        self.add(tip)
        self.log("pen")
        self.play(Write(mob), tip.animate.move_to(mob.get_right()), run_time=rt,
                  rate_func=linear)
        self.play(FadeOut(tip), run_time=0.1)

    # ------------------------------------------------------------ beats
    def construct(self):
        self.wait(self.preroll)
        self.b1()
        self.b2()
        self.b3()
        self.b4()
        self.b5()
        self.wait(self.timing["post"])

    def b1(self):
        with self.beat("b01"):
            self.eq = MathTex(r"x^{2}-5x+6=0", font_size=64, color=self.INK)
            self.eq.move_to([0, 2.75, 0])
            self.write_marker(self.eq, self.INK, [-1.2, 2.75, 0], 1.3)

    def b2(self):
        with self.beat("b02"):
            title_a = Text("解法一 · 因式分解", font="KaiTi", font_size=34, color=self.BLUE)
            title_a.move_to([-3.35, 1.55, 0])
            self.play(FadeIn(title_a), run_time=0.4)
            a1 = MathTex(r"2+3=5,\quad 2\times 3=6", font_size=48, color=self.BLUE)
            a1.move_to([-3.35, 0.70, 0])
            self.write_marker(a1, self.BLUE, [-5.0, 0.70, 0], 1.4)
            self.a1 = a1

    def b3(self):
        with self.beat("b03"):
            a2 = MathTex(r"(x-2)(x-3)=0", font_size=52, color=self.BLUE)
            a2.move_to([-3.35, -0.35, 0])
            self.write_marker(a2, self.BLUE, [-5.0, -0.35, 0], 1.2)
            a3 = MathTex(r"x=2\ \text{or}\ 3", font_size=48, color=self.BLUE)
            a3.move_to([-3.35, -1.45, 0])
            self.write_marker(a3, self.BLUE, [-4.6, -1.45, 0], 0.9)
            self.a2, self.a3 = a2, a3

    def b4(self):
        with self.beat("b04"):
            title_b = Text("解法二 · 判别式", font="KaiTi", font_size=34, color=self.ORANGE)
            title_b.move_to([3.45, 1.55, 0])
            self.play(FadeIn(title_b), run_time=0.4)
            b1 = MathTex(r"\Delta=25-24=1", font_size=48, color=self.ORANGE)
            b1.move_to([3.45, 0.70, 0])
            self.write_marker(b1, self.ORANGE, [2.1, 0.70, 0], 1.2)
            b2 = MathTex(r"x=\frac{5\pm 1}{2}", font_size=52, color=self.ORANGE)
            b2.move_to([3.45, -0.45, 0])
            self.write_marker(b2, self.ORANGE, [3.45, -0.20, 0], 1.0)
            self.b1m, self.b2m = b1, b2

    def b5(self):
        with self.beat("b05"):
            ans = MathTex(r"x=2\quad\text{or}\quad x=3", font_size=58, color=self.GREEN)
            ans.move_to([0.0, -2.75, 0])
            self.write_marker(ans, self.GREEN, [-1.6, -2.75, 0], 1.3)
            under = Line([-1.55, -3.15, 0], [1.55, -3.15, 0], color=self.GREEN, stroke_width=5)
            self.play(Create(under), run_time=0.4)
            self.wait(0.8)
