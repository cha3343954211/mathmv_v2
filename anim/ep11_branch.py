"""EP.11《同一个问题，三条路》— 互动分支样片。

先给你一个路口，再走一条路，最后回到路口。
观众看到的是"选择"这件事本身的语法。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Circle, Create, FadeIn, FadeOut, LaggedStart, Line, MathTex,
    Polygon, RoundedRectangle, Text, Transform, VGroup, Write, config, smooth,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import TimedScene

ROOT = Path(__file__).resolve().parents[1]
EVENTS = ROOT / "build" / "ep11_events.json"


class Ep11Branch(TimedScene):
    TIMING = "build/timing_ep11.json"
    BG = "#12141A"
    CARD = "#1B1F28"
    CARD_HI = "#243040"
    INK = "#EDEFF4"
    MUTED = "#7C8798"
    CYAN = "#56CCF2"
    YELLOW = "#F2C94C"
    GREEN = "#6FCF97"

    def setup(self):
        super().setup()
        self.events = []

    def tear_down(self):
        super().tear_down()
        EVENTS.write_text(json.dumps({"events": self.events}, ensure_ascii=False, indent=2),
                          encoding="utf-8")

    def log(self, kind):
        self.events.append({"kind": kind, "t": round(float(self.renderer.time), 3)})

    def text(self, s, pos, size=32, color=None):
        return Text(s, font="KaiTi", font_size=size, color=color or self.INK).move_to(
            [pos[0], pos[1], 0])

    def card(self, x, idx, title, sub):
        body = RoundedRectangle(corner_radius=0.18, width=3.0, height=1.75,
                                stroke_color="#2E3745", stroke_width=2,
                                fill_color=self.CARD, fill_opacity=1).move_to([x, -0.35, 0])
        num = Text(idx, font="KaiTi", font_size=30, color=self.MUTED).move_to([x - 1.15, 0.15, 0])
        name = self.text(title, [x + 0.15, 0.12], 40)
        desc = self.text(sub, [x + 0.15, -0.55], 24, self.MUTED)
        return VGroup(body, num, name, desc)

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
            q = MathTex(r"1+2+\cdots+n=?", font_size=64, color=self.INK).move_to([0, 2.55, 0])
            self.play(Write(q), run_time=1.0)
            self.q = q
            self.cards = VGroup(
                self.card(-3.75, "A", "代数", "首尾配对"),
                self.card(0.0, "B", "图形", "两个三角拼矩形"),
                self.card(3.75, "C", "递推", "多一层台阶"),
            )
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in self.cards],
                                  lag_ratio=0.18), run_time=1.1)

    def b2(self):
        with self.beat("b02"):
            cursor = Polygon([0, 0, 0], [-0.30, -0.16, 0], [-0.12, -0.20, 0], [-0.05, -0.42, 0],
                             fill_color=self.INK, fill_opacity=1, stroke_width=0)
            cursor.move_to([1.4, -1.6, 0])
            self.add(cursor)
            self.play(cursor.animate.move_to([3.85, -0.25, 0]), run_time=1.1, rate_func=smooth)
            self.log("tick")
            ripple = Circle(radius=0.10, color=self.CYAN, stroke_width=3).move_to([3.85, -0.25, 0])
            self.play(FadeIn(ripple), ripple.animate.scale(3.2).set_opacity(0), run_time=0.45)
            self.play(self.cards[2][0].animate.set_fill(self.CARD_HI, 1).set_stroke(self.CYAN, 3),
                      run_time=0.45)
            self.play(self.cards[0].animate.set_opacity(0.35),
                      self.cards[1].animate.set_opacity(0.35), run_time=0.4)
            self.play(FadeOut(cursor), run_time=0.2)

    def b3(self):
        with self.beat("b03"):
            self.play(FadeOut(self.cards), FadeOut(self.q), run_time=0.5)
            self.rows = VGroup()
            total = 0
            size = 0.55
            base_y = -2.55
            for k in range(1, 7):
                row = VGroup(*[
                    RoundedRectangle(corner_radius=0.05, width=size * 0.92, height=size * 0.92,
                                     stroke_color="#3A4658", stroke_width=1.6,
                                     fill_color=self.CYAN if k == 6 else "#2A3444",
                                     fill_opacity=0.85)
                    .move_to([-2.55 + (j + 0.5) * size, base_y + (k - 0.5) * size, 0])
                    for j in range(k)
                ])
                total += k
                self.rows.add(row)
                if k == 1:
                    num = MathTex(f"1", font_size=34, color=self.YELLOW).move_to([1.6, -0.2, 0])
                else:
                    num = MathTex(f"{total}", font_size=40, color=self.YELLOW).move_to([1.6, 0.35, 0])
                self.play(FadeIn(row), run_time=0.28)
                if k == 1:
                    self.play(FadeIn(num), run_time=0.2)
                    self.num = num
                else:
                    self.play(Transform(self.num, num), run_time=0.2)
                self.log("tick")
            self.wait(0.2)

    def b4(self):
        with self.beat("b04"):
            formula = MathTex(r"S(n)=\frac{n(n+1)}{2}", font_size=58, color=self.INK)
            formula.move_to([2.95, 2.30, 0])
            self.play(Write(formula), run_time=1.2)
            check = MathTex(r"=\frac{6\cdot 7}{2}=21", font_size=44, color=self.YELLOW)
            check.move_to([2.95, 1.15, 0])
            self.play(Write(check), run_time=0.9)
            self.play(self.rows[5].animate.set_fill(self.YELLOW, 0.85), run_time=0.4)

    def b5(self):
        with self.beat("b05"):
            leftovers = [m for m in self.mobjects if isinstance(m, MathTex)]
            self.play(FadeOut(self.rows), FadeOut(self.num),
                      *[FadeOut(m) for m in leftovers], run_time=0.5)
            q = MathTex(r"1+2+\cdots+n=?", font_size=64, color=self.INK).move_to([0, 2.55, 0])
            self.play(FadeIn(q), run_time=0.4)
            cards = VGroup(
                self.card(-3.75, "A", "代数", "首尾配对"),
                self.card(0.0, "B", "图形", "两个三角拼矩形"),
                self.card(3.75, "C", "递推", "多一层台阶"),
            )
            self.play(FadeIn(cards), run_time=0.6)
            self.play(cards[2][0].animate.set_fill(self.CARD_HI, 1).set_stroke(self.GREEN, 3),
                      cards[0].animate.set_opacity(0.55),
                      cards[1].animate.set_opacity(0.55), run_time=0.5)
            check = VGroup(
                Line([4.72, 0.28, 0], [4.88, 0.06, 0], color=self.GREEN, stroke_width=5),
                Line([4.88, 0.06, 0], [5.20, 0.52, 0], color=self.GREEN, stroke_width=5),
            )
            self.play(Create(check), run_time=0.35)
            hint = self.text("另外两条路，通向同一个答案", [0, -2.55, 0], 36, self.MUTED)
            self.play(FadeIn(hint), run_time=0.6)
            self.wait(0.8)
