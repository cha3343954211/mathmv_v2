"""EP.08《1 ÷ 7 为什么永远除不完》— 纸笔演算样片。

暖纸、手写、抖动的下划线：把长除法的余数链直接摊在纸上。
"""
from __future__ import annotations

import sys
from pathlib import Path

import json

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Circle, Create, FadeIn, FadeOut, Line, MathTex,
    Rectangle, Text, VGroup, Write, config,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import TimedScene


class Ep08Paper(TimedScene):
    TIMING = "build/timing_ep08.json"
    BG = "#3B4046"      # 桌面
    SHEET = "#F8F3E7"   # 纸张
    INK = "#2B2620"
    MUTED = "#8A8073"
    RED = "#B53826"
    XS = [-5.15, -3.45, -1.75, -0.05, 1.65, 3.35, 5.05]
    Y = 0.55

    def setup(self):
        super().setup()
        self.events = []

    def tear_down(self):
        super().tear_down()
        (Path(__file__).resolve().parents[1] / "build" / "ep08_events.json").write_text(
            json.dumps({"events": self.events}, ensure_ascii=False, indent=2), encoding="utf-8")

    def log(self, kind):
        self.events.append({"kind": kind, "t": round(float(self.renderer.time), 3)})

    def construct(self):
        self.wait(self.preroll)
        self.paper()
        self.b1()
        self.b2()
        self.b3()
        self.b4()
        self.b5()
        self.wait(self.timing["post"])

    # ---------------------------------------------------------------- board
    def paper(self):
        shadow = Rectangle(width=13.5, height=7.4, stroke_width=0,
                           fill_color="#000000", fill_opacity=0.22).move_to([0.10, -0.12, 0])
        sheet = Rectangle(width=13.5, height=7.4, stroke_color="#E6DCCB", stroke_width=2,
                          fill_color=self.SHEET, fill_opacity=1).move_to([0, 0, 0])
        self.add(shadow, sheet)

    def hand(self, s, x, y, size=54, color=None):
        return Text(s, font="KaiTi", font_size=size, color=color or self.INK).move_to([x, y, 0])

    # ---------------------------------------------------------------- beats
    def b1(self):
        with self.beat("b01"):
            self.t1 = self.hand("1 ÷ 7 =", -4.55, 2.75, 66)
            self.log("pen")
            self.play(Write(self.t1), run_time=1.0)
            self.dots = MathTex(r"0.142857\ldots", font_size=62, color=self.INK)
            self.dots.next_to(self.t1, RIGHT, buff=0.22)
            self.log("pen")
            self.play(Write(self.dots), run_time=1.2)
            under = Line(self.dots.get_left() + UP * 0.05, self.dots.get_right() + UP * 0.05,
                         color=self.RED, stroke_width=4, stroke_opacity=0.85)
            self.play(Create(under), run_time=0.5)

    def b2(self):
        with self.beat("b02"):
            note = self.hand("余数 × 10 ÷ 7", -3.5, 1.65, 40, self.MUTED)
            self.play(FadeIn(note), run_time=0.6)
            self.note = note

    def b3(self):
        with self.beat("b03"):
            nums = [1, 3, 2, 6, 4, 5, 1]
            digits = ["1", "4", "2", "8", "5", "7"]
            self.nodes = VGroup()
            self.digits = VGroup()
            for i, n in enumerate(nums):
                t = self.hand(str(n), self.XS[i], self.Y, 58)
                self.nodes.add(t)
                self.log("tick")
                self.play(FadeIn(t), run_time=0.16)
                if i < len(digits):
                    x0, x1 = self.XS[i], self.XS[i + 1]
                    arr = Arrow([x0 + 0.42, self.Y, 0], [x1 - 0.42, self.Y, 0],
                                buff=0, color=self.MUTED, stroke_width=3,
                                max_tip_length_to_length_ratio=0.22)
                    d = self.hand(digits[i], (x0 + x1) / 2, self.Y + 0.62, 46, self.RED)
                    self.digits.add(d)
                    self.play(Create(arr), FadeIn(d), run_time=0.22)
            self.wait(0.5)

    def b4(self):
        with self.beat("b04"):
            ring = Circle(radius=0.42, color=self.RED, stroke_width=4).move_to(
                self.nodes[0].get_center())
            ring2 = Circle(radius=0.42, color=self.RED, stroke_width=4).move_to(
                self.nodes[-1].get_center())
            self.play(Create(ring), Create(ring2), run_time=0.8)
            lab = self.hand("余数回头 → 商重来", 0.0, -1.45, 44, self.RED)
            self.play(FadeIn(lab, shift=UP * 0.06), run_time=0.6)
            self.lab = lab

    def b5(self):
        with self.beat("b05"):
            cyc = self.hand("142857", 0.0, -2.55, 76, self.RED)
            note = self.hand("六个数字，转一圈再回来", 0.0, -3.35, 36, self.MUTED)
            self.log("pen")
            self.play(Write(cyc), run_time=1.2)
            self.play(FadeIn(note), run_time=0.6)
            self.wait(1.0)
