"""EP.05《(a+b)² 的两种读法》— 分屏对照样片。

左：符号一步步展开；右：同一件事在图上发生。
每一次落笔，右边就亮起对应的那一块。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, FadeIn, Line, MathTex, Rectangle, TransformMatchingTex,
    VGroup, Write, smooth,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import TimedScene


class Ep05Split(TimedScene):
    TIMING = "build/timing_ep05.json"
    BG = "#0E1013"
    PAPER = "#F3EEE4"
    INK_D = "#ECEFF4"
    INK_L = "#26221E"
    YELLOW = "#E8DE82"
    ORANGE = "#E08A5E"
    GREEN = "#7BDCB5"
    MUTED_D = "#8892B0"

    # 右图几何：边长 a+b
    X0, Y0 = 1.40, -1.95
    A, B = 2.55, 1.55

    def construct(self):
        self.wait(self.preroll)
        self.panels()
        self.b1()
        self.b2()
        self.b3()
        self.b4()
        self.b5()
        self.b6()
        self.wait(self.timing["post"])

    # ---------------------------------------------------------------- board
    def panels(self):
        left = Rectangle(width=7.11, height=8.0, stroke_width=0, fill_color="#14161B",
                         fill_opacity=1).move_to([-3.555, 0, 0])
        right = Rectangle(width=7.11, height=8.0, stroke_width=0, fill_color=self.PAPER,
                          fill_opacity=1).move_to([3.555, 0, 0])
        divider = Line([0, -4, 0], [0, 4, 0], color="#3A414D", stroke_width=3)
        self.add(left, right, divider)

    def tex(self, s, size=46, color=None):
        t = MathTex(s, font_size=size, color=color or self.INK_D)
        return t

    def left_line(self, tex, y):
        tex.move_to([-6.45, y, 0], aligned_edge=LEFT)
        return tex

    def region(self, x0, y0, x1, y1, color, opacity):
        return Rectangle(width=x1 - x0, height=y1 - y0, stroke_color=self.INK_L,
                         stroke_width=2.0 if opacity > 0 else 0,
                         fill_color=color, fill_opacity=opacity).move_to(
            [(x0 + x1) / 2, (y0 + y1) / 2, 0])

    def build_square(self):
        X0, Y0, A, B = self.X0, self.Y0, self.A, self.B
        outline = Rectangle(width=A + B, height=A + B, stroke_color=self.INK_L,
                            stroke_width=3.0).move_to([X0 + (A + B) / 2, Y0 + (A + B) / 2, 0])
        self.r_a2 = self.region(X0, Y0 + B, X0 + A, Y0 + B + A, self.YELLOW, 0.0)
        self.r_ab = self.region(X0 + A, Y0 + B, X0 + A + B, Y0 + B + A, self.ORANGE, 0.0)
        self.r_ba = self.region(X0, Y0, X0 + A, Y0 + B, self.ORANGE, 0.0)
        self.r_b2 = self.region(X0 + A, Y0, X0 + A + B, Y0 + B, self.GREEN, 0.0)
        self.sq = VGroup(outline, self.r_a2, self.r_ab, self.r_ba, self.r_b2)

        lab_a2 = MathTex("a^2", font_size=44, color=self.INK_L).move_to(self.r_a2.get_center())
        lab_ab1 = MathTex("ab", font_size=38, color=self.INK_L).move_to(self.r_ab.get_center())
        lab_ab2 = MathTex("ab", font_size=38, color=self.INK_L).move_to(self.r_ba.get_center())
        lab_b2 = MathTex("b^2", font_size=44, color=self.INK_L).move_to(self.r_b2.get_center())
        self.labels = VGroup(lab_a2, lab_ab1, lab_ab2, lab_b2)

        side_b1 = MathTex("a", font_size=36, color=self.INK_L).move_to(
            [X0 + A / 2, Y0 - 0.36, 0])
        side_b2 = MathTex("b", font_size=36, color=self.INK_L).move_to(
            [X0 + A + B / 2, Y0 - 0.36, 0])
        side_l1 = MathTex("b", font_size=36, color=self.INK_L).move_to(
            [X0 - 0.34, Y0 + B / 2, 0])
        side_l2 = MathTex("a", font_size=36, color=self.INK_L).move_to(
            [X0 - 0.34, Y0 + B + A / 2, 0])
        self.sides = VGroup(side_b1, side_b2, side_l1, side_l2)
        return outline

    # ---------------------------------------------------------------- beats
    def b1(self):
        with self.beat("b01"):
            outline = self.build_square()
            self.play(FadeIn(outline), FadeIn(self.sides), run_time=1.0)
            self.l1 = self.left_line(self.tex("(a+b)^2", 58), 2.62)
            self.play(Write(self.l1), run_time=1.1)

    def b2(self):
        with self.beat("b02"):
            self.l2 = self.left_line(self.tex("=(a+b)(a+b)", 50), 1.46)
            self.play(Write(self.l2), run_time=1.2)

    def b3(self):
        with self.beat("b03"):
            self.l3 = self.left_line(self.tex("=a^2+ab+ba+b^2", 48), 0.34)
            self.play(Write(self.l3), run_time=1.6)
            seq = [
                (self.r_a2, self.labels[0], self.YELLOW, 0.26),
                (self.r_ab, self.labels[1], self.ORANGE, 0.20),
                (self.r_ba, self.labels[2], self.ORANGE, 0.20),
                (self.r_b2, self.labels[3], self.GREEN, 0.26),
            ]
            for rect, lab, color, op in seq:
                self.play(rect.animate.set_fill(color, op).set_stroke(width=2),
                          FadeIn(lab), run_time=0.34)
            self.wait(0.5)

    def b4(self):
        with self.beat("b04"):
            self.play(self.r_a2.animate.set_fill(self.YELLOW, 0.46).set_stroke(width=4),
                      self.r_b2.animate.set_fill(self.GREEN, 0.46).set_stroke(width=4),
                      run_time=0.9)
            self.wait(0.5)
            self.play(self.r_a2.animate.set_fill(self.YELLOW, 0.26).set_stroke(width=2),
                      self.r_b2.animate.set_fill(self.GREEN, 0.26).set_stroke(width=2),
                      run_time=0.7)

    def b5(self):
        with self.beat("b05"):
            self.l3b = self.left_line(self.tex("=a^2+2ab+b^2", 48), 0.34)
            self.play(
                TransformMatchingTex(self.l3, self.l3b),
                self.r_ab.animate.set_fill(self.ORANGE, 0.46),
                self.r_ba.animate.set_fill(self.ORANGE, 0.46),
                run_time=1.3,
            )
            self.play(self.r_ab.animate.set_fill(self.ORANGE, 0.20),
                      self.r_ba.animate.set_fill(self.ORANGE, 0.20), run_time=0.5)
            self.play(self.r_ab.animate.set_fill(self.ORANGE, 0.40),
                      self.r_ba.animate.set_fill(self.ORANGE, 0.40), run_time=0.5)
            self.wait(0.5)

    def b6(self):
        with self.beat("b06"):
            self.play(self.l3b.animate.set_color(self.YELLOW).scale(1.06), run_time=0.8)
            frame = Rectangle(width=self.A + self.B + 0.36, height=self.A + self.B + 0.36,
                              stroke_color=self.YELLOW, stroke_width=3.5,
                              fill_opacity=0).move_to([self.X0 + (self.A + self.B) / 2,
                                                       self.Y0 + (self.A + self.B) / 2, 0])
            self.play(FadeIn(frame), run_time=0.7)
            self.wait(1.2)
