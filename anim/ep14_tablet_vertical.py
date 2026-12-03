"""EP.14 竖屏版《一道方程，两条路》— 一稿多版。

同一段配音、同一份时间轴，只重排版面：左右两栏改成上下两段。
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
EVENTS = ROOT / "build" / "ep14v_events.json"

config.frame_width = 4.5
config.frame_height = 8.0


class Ep14TabletVertical(TimedScene):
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

    def write_marker(self, mob, color, rt):
        tip = Circle(radius=0.075, color=color, stroke_width=0, fill_color=color,
                     fill_opacity=0.9)
        tip.move_to(mob.get_left() + 0.05 * RIGHT)
        self.add(tip)
        self.log("pen")
        self.play(Write(mob), tip.animate.move_to(mob.get_right()), run_time=rt,
                  rate_func=linear)
        self.play(FadeOut(tip), run_time=0.1)

    def title(self, s, y, size, color):
        return Text(s, font="KaiTi", font_size=size, color=color).move_to([0, y, 0])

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
            eq = MathTex(r"x^{2}-5x+6=0", font_size=46, color=self.INK).move_to([0, 3.05, 0])
            self.write_marker(eq, self.INK, 1.3)

    def b2(self):
        with self.beat("b02"):
            t = self.title("解法一 · 因式分解", 2.30, 30, self.BLUE)
            self.play(FadeIn(t), run_time=0.4)
            a1 = MathTex(r"2+3=5,\quad 2\times 3=6", font_size=34, color=self.BLUE)
            a1.move_to([0, 1.65, 0])
            self.write_marker(a1, self.BLUE, 1.4)

    def b3(self):
        with self.beat("b03"):
            a2 = MathTex(r"(x-2)(x-3)=0", font_size=34, color=self.BLUE).move_to([0, 1.05, 0])
            self.write_marker(a2, self.BLUE, 1.2)
            a3 = MathTex(r"x=2\ \text{or}\ 3", font_size=32, color=self.BLUE).move_to([0, 0.50, 0])
            self.write_marker(a3, self.BLUE, 0.9)

    def b4(self):
        with self.beat("b04"):
            t = self.title("解法二 · 判别式", -0.25, 30, self.ORANGE)
            self.play(FadeIn(t), run_time=0.4)
            b1 = MathTex(r"\Delta=25-24=1", font_size=34, color=self.ORANGE).move_to([0, -0.85, 0])
            self.write_marker(b1, self.ORANGE, 1.2)
            b2 = MathTex(r"x=\frac{5\pm 1}{2}", font_size=36, color=self.ORANGE).move_to([0, -1.60, 0])
            self.write_marker(b2, self.ORANGE, 1.0)

    def b5(self):
        with self.beat("b05"):
            ans = MathTex(r"x=2\quad\text{or}\quad x=3", font_size=38, color=self.GREEN)
            ans.move_to([0, -2.35, 0])
            self.write_marker(ans, self.GREEN, 1.3)
            under = Line([-1.55, -2.70, 0], [1.55, -2.70, 0], color=self.GREEN, stroke_width=5)
            self.play(Create(under), run_time=0.4)
            self.wait(0.8)
