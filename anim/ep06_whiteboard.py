"""EP.06《为什么 0.999… = 1》— 白板动画样片。

白板、马克笔、一只手：书写过程本身就是讲解。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, Ellipse, FadeIn, FadeOut, Line, MathTex,
    RoundedRectangle, Text, Triangle, VGroup, Write, linear, smooth,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import TimedScene


class Ep06Whiteboard(TimedScene):
    TIMING = "build/timing_ep06.json"
    BG = "#FFFFFF"
    INK = "#1B1B1B"
    RED = "#C0392B"
    GRAY = "#9AA0A6"
    SKIN = "#EFCDA9"
    SKIN_LINE = "#C9A784"
    X0 = -5.55

    def construct(self):
        self.wait(self.preroll)
        self.board()
        self.hand = self.make_hand()
        self.hand.move_to([6.4, -4.6, 0])
        self.add(self.hand)
        self.b1()
        self.b2()
        self.b3()
        self.b4()
        self.b5()
        self.b6()
        self.wait(self.timing["post"])

    # ---------------------------------------------------------------- board
    def board(self):
        frame = RoundedRectangle(corner_radius=0.10, width=13.9, height=7.75,
                                 stroke_color="#E3E6EA", stroke_width=3)
        tray = Line([-6.6, -3.98, 0], [6.6, -3.98, 0], color="#DDE1E6", stroke_width=3)
        self.add(frame, tray)

    def make_hand(self):
        marker = RoundedRectangle(corner_radius=0.06, width=0.22, height=1.18,
                                  fill_color="#2E2E2E", stroke_color="#111111",
                                  stroke_width=1.4)
        marker.rotate(-0.26, about_point=ORIGIN).move_to([0.10, 0.62, 0])
        tip = Triangle(fill_color="#2E2E2E", stroke_width=0, start_angle=-np.pi / 2)
        tip.scale(0.11).rotate(-0.26).move_to([-0.05, 0.02, 0])

        palm = Ellipse(width=0.98, height=1.20, fill_color=self.SKIN,
                       stroke_color=self.SKIN_LINE, stroke_width=2)
        palm.move_to([0.62, 1.00, 0])
        fingers = VGroup(*[
            RoundedRectangle(corner_radius=0.09, width=0.19, height=0.46,
                             fill_color=self.SKIN, stroke_color=self.SKIN_LINE,
                             stroke_width=1.8).move_to([0.30 + 0.30 * i, 1.58, 0])
            for i in range(3)
        ])
        thumb = Ellipse(width=0.30, height=0.72, fill_color=self.SKIN,
                        stroke_color=self.SKIN_LINE, stroke_width=2)
        thumb.rotate(-0.9, about_point=ORIGIN).move_to([-0.06, 0.86, 0])
        hand = VGroup(palm, fingers, thumb)
        shadow = hand.copy().set_fill("#000000", 0.10).set_stroke(width=0).shift(
            np.array([0.10, -0.10, 0]))
        return VGroup(shadow, marker, tip, hand).rotate(-np.pi / 2, about_point=ORIGIN).scale(0.86)

    def hand_to(self, point, rt=0.55):
        self.play(self.hand.animate.move_to(point), run_time=rt, rate_func=smooth)

    def write_line(self, tex, y, rt, color=None):
        tex.move_to([self.X0, y, 0], aligned_edge=LEFT)
        tex.set_color(color or self.INK)
        start = tex.get_left() + RIGHT * 0.15 + UP * 0.12
        end = tex.get_right() + RIGHT * 0.10 + UP * 0.12
        self.hand_to(start, 0.45)
        self.play(Write(tex), self.hand.animate.move_to(end), run_time=rt, rate_func=linear)
        self.play(self.hand.animate.shift(RIGHT * 0.55 + DOWN * 0.40), run_time=0.32)
        return tex

    # ---------------------------------------------------------------- beats
    def b1(self):
        with self.beat("b01"):
            self.l1 = self.write_line(MathTex(r"x=0.999\ldots", font_size=60), 2.45, 2.2)
            self.wait(0.5)

    def b2(self):
        with self.beat("b02"):
            self.l2 = self.write_line(MathTex(r"10x=9.999\ldots", font_size=60), 1.15, 2.4)

    def b3(self):
        with self.beat("b03"):
            self.l3 = self.write_line(
                MathTex(r"10x-x=9.999\ldots-0.999\ldots", font_size=52), -0.15, 3.4)

    def b4(self):
        with self.beat("b04"):
            self.l4 = self.write_line(MathTex(r"9x=9", font_size=60), -1.35, 2.0)

    def b5(self):
        with self.beat("b05"):
            self.l5 = self.write_line(MathTex(r"x=1", font_size=76), -2.55, 1.6, color=self.RED)
            under = Line(self.l5.get_left() + DOWN * 0.16, self.l5.get_right() + DOWN * 0.16,
                         color=self.RED, stroke_width=5)
            self.play(FadeIn(under), run_time=0.4)
            self.wait(1.6)

    def b6(self):
        with self.beat("b06"):
            self.play(FadeOut(self.hand), run_time=0.5)
            cap = Text("无限循环小数，等于它收敛到的那个数", font="KaiTi", font_size=32,
                       color=self.GRAY)
            cap.move_to([2.30, -2.55, 0])
            self.play(FadeIn(cap, shift=UP * 0.06), run_time=0.8)
            self.wait(1.4)
