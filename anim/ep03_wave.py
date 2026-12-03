"""EP.03《把圆周运动展开成波》— 动画直觉流样片。

深色底、无真人、连续变换：一个点绕圆，把它的高度向右排开，就是正弦。
全片只有一个机制：投影 + 展开。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, PI, Axes, Circle, Create, DashedLine, Dot,
    FadeIn, FadeOut, Line, MathTex, ParametricFunction, Text, VGroup, ValueTracker,
    linear, smooth,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import TimedScene


class Ep03Wave(TimedScene):
    TIMING = "build/timing_ep03.json"
    C = np.array([-4.15, 0.0, 0.0])
    R0 = 1.72
    X0 = -1.85          # 波形起点
    S = 0.676           # 每弧度对应的横轴长度

    def construct(self):
        self.R = self.R0
        self.th = ValueTracker(0.0)

        self.wait(self.preroll)
        self.setup_board()
        self.act_rotate()
        self.act_unroll()
        self.act_faster()
        self.act_bigger()
        self.act_close()
        self.wait(self.timing["post"])

    # ---------------------------------------------------------------- board
    def setup_board(self):
        self.circle = Circle(radius=self.R0, arc_center=self.C, color="#A9B8CE",
                             stroke_width=3.0, stroke_opacity=1.0)
        cross_h = Line(self.C + LEFT * (self.R0 + 0.35), self.C + RIGHT * (self.R0 + 0.35),
                       color=self.MUTED, stroke_width=1.2, stroke_opacity=0.45)
        cross_v = Line(self.C + DOWN * (self.R0 + 0.35), self.C + UP * (self.R0 + 0.35),
                       color=self.MUTED, stroke_width=1.2, stroke_opacity=0.45)
        self.cross = VGroup(cross_h, cross_v)

        self.radius = Line(self.C, self.C + RIGHT * self.R0, color=self.MUTED,
                           stroke_width=2.0, stroke_opacity=0.8)
        self.radius.add_updater(lambda m: m.put_start_and_end_on(
            self.C, self.C + self.R * np.array([np.cos(self.th.get_value()),
                                                np.sin(self.th.get_value()), 0])))

        self.dot = Dot(radius=0.085, color=self.BLUE)
        self.dot.add_updater(lambda m: m.move_to(
            self.C + self.R * np.array([np.cos(self.th.get_value()),
                                        np.sin(self.th.get_value()), 0])))

        self.axis = Line(np.array([self.X0 - 0.25, 0, 0]), np.array([6.30, 0, 0]),
                         color=self.MUTED, stroke_width=1.6, stroke_opacity=0.55)
        self.t_lab = MathTex("t", font_size=30, color=self.MUTED)
        self.t_lab.next_to(self.axis.get_end(), RIGHT, buff=0.12)

    def wave_curve(self, span_rad=4 * PI, amp=None, color=None):
        amp = self.R if amp is None else amp
        return ParametricFunction(
            lambda t: np.array([self.X0 + t * self.S, amp * np.sin(t), 0]),
            t_range=[0, span_rad, 0.01],
            color=color or self.ORANGE, stroke_width=4.2,
        )

    # ---------------------------------------------------------------- acts
    def act_rotate(self):
        with self.beat("b01"):
            self.play(Create(self.circle), FadeIn(self.cross),
                      FadeIn(self.axis), FadeIn(self.t_lab), run_time=1.2)
            self.add(self.radius, self.dot)
            self.play(self.th.animate.set_value(5 * PI), run_time=2.7, rate_func=linear)

    def act_unroll(self):
        with self.beat("b02"):
            self.wave = self.wave_curve()
            self.tip = Dot(radius=0.085, color=self.YELLOW)
            self.tip.add_updater(lambda m: m.move_to(
                np.array([self.X0 + (self.th.get_value() - 5 * PI) * self.S,
                          self.R * np.sin(self.th.get_value()), 0])))
            self.add(self.tip)
            guide = DashedLine(self.C, self.C + RIGHT * 0.01, color=self.YELLOW, stroke_width=1.4,
                               dash_length=0.09, stroke_opacity=0.45)
            guide.add_updater(lambda m: m.put_start_and_end_on(
                self.C + self.R * np.array([np.cos(self.th.get_value()),
                                            np.sin(self.th.get_value()), 0]),
                np.array([self.X0 + (self.th.get_value() - 5 * PI) * self.S,
                          self.R * np.sin(self.th.get_value()), 0])))
            self.add(guide)
            self.play(self.th.animate.set_value(9 * PI), Create(self.wave),
                      run_time=4.2, rate_func=linear)
            self.remove(self.tip, guide)

        with self.beat("b03"):
            self.wait(0.4)

    def act_faster(self):
        with self.beat("b04"):
            self.play(
                self.wave.animate.stretch(0.56, 0, about_point=np.array([self.X0, 0, 0])),
                run_time=1.8, rate_func=smooth,
            )
            self.wait(0.3)

    def act_bigger(self):
        with self.beat("b05"):
            f = 1.28
            self.play(
                self.wave.animate.stretch(f, 1, about_point=ORIGIN),
                self.circle.animate.scale(f, about_point=self.C),
                run_time=1.6, rate_func=smooth,
            )
            self.R = self.R0 * f
            self.wait(0.5)

    def act_close(self):
        with self.beat("b06"):
            probe = Dot(radius=0.10, color=self.YELLOW)
            probe.add_updater(lambda m: m.move_to(
                self.C + self.R * np.array([np.cos(self.th.get_value()),
                                            np.sin(self.th.get_value()), 0])))
            self.add(probe)
            self.play(self.th.animate.set_value(self.th.get_value() + 2 * PI),
                      run_time=2.2, rate_func=linear)
            probe.clear_updaters()

            line = Text("同一个运动，两种读法。", font="KaiTi", font_size=34, color=self.INK)
            line.move_to([2.4, -2.6, 0])
            self.play(FadeIn(line, shift=UP * 0.08), run_time=0.8)
            self.wait(1.2)
