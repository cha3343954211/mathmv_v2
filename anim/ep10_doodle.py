"""EP.10《偶数和自然数，哪个多》— 速写涂鸦样片。

一张纸、一支笔、语速很快：涂鸦在纸上乱窜，但每一步都算数。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Arc, ArcBetweenPoints, Create, Ellipse, FadeIn, Line,
    MathTex, Text, VGroup, Write, config,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import TimedScene

ROOT = Path(__file__).resolve().parents[1]
EVENTS = ROOT / "build" / "ep10_events.json"
RNG = np.random.default_rng(7)


class Ep10Doodle(TimedScene):
    TIMING = "build/timing_ep10.json"
    BG = "#FBF6EA"
    INK = "#2B2620"
    MUTED = "#8A8073"
    RED = "#C0392B"

    def setup(self):
        super().setup()
        self.events = []

    def tear_down(self):
        super().tear_down()
        EVENTS.write_text(json.dumps({"events": self.events}, ensure_ascii=False, indent=2),
                          encoding="utf-8")

    def log(self, kind):
        self.events.append({"kind": kind, "t": round(float(self.renderer.time), 3)})

    # ------------------------------------------------------------ doodle
    @staticmethod
    def p3(x):
        x = np.array(x, dtype=float)
        return np.array([x[0], x[1], 0.0])

    def wobbly(self, p0, p1, color=None, width=3.2, seg=7, jitter=0.035):
        p0, p1 = self.p3(p0), self.p3(p1)
        pts = [p0 + (p1 - p0) * t + np.array([RNG.normal(0, jitter), RNG.normal(0, jitter), 0])
               for t in np.linspace(0, 1, seg)]
        return VGroup(*[Line(pts[i], pts[i + 1], color=color or self.INK, stroke_width=width)
                        for i in range(len(pts) - 1)])

    def hand_digit(self, s, pos, size=54, color=None, tilt=0.0):
        t = Text(s, font="KaiTi", font_size=size, color=color or self.INK)
        t.move_to([pos[0], pos[1], 0]).rotate(tilt)
        return t

    def arrow(self, a, b, color=None, bend=0.16):
        a, b = self.p3(a), self.p3(b)
        col = color or self.INK
        mid = (a + b) / 2 + np.array([0, bend, 0])
        pts = []
        for t in np.linspace(0, 1, 8):
            q = (1 - t) ** 2 * a + 2 * (1 - t) * t * mid + t ** 2 * b
            pts.append(q + np.array([RNG.normal(0, 0.018), RNG.normal(0, 0.018), 0]))
        body = VGroup(*[Line(pts[i], pts[i + 1], color=col, stroke_width=3.0)
                        for i in range(len(pts) - 1)])
        ang = np.arctan2(pts[-1][1] - pts[-2][1], pts[-1][0] - pts[-2][0])
        head = VGroup(*[
            Line(pts[-1], pts[-1] + 0.19 * np.array([np.cos(ang + d), np.sin(ang + d), 0]),
                 color=col, stroke_width=3.0)
            for d in (2.55, -2.55)
        ])
        return VGroup(body, head)

    def squiggle(self, pos, size=0.5, color=None):
        pts = [np.array([pos[0] + i * size / 4, pos[1] + 0.12 * np.sin(i * 2.2), 0])
               for i in range(5)]
        return VGroup(*[Line(pts[i], pts[i + 1], color=color or self.MUTED, stroke_width=2)
                        for i in range(len(pts) - 1)])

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
            t = self.hand_digit("偶数", [-5.55, 3.10], 64, tilt=0.03)
            t2 = self.hand_digit("自然数", [-1.35, 3.10], 64, tilt=-0.02)
            vs = self.hand_digit("vs", [-3.62, 3.15], 40, self.MUTED)
            self.log("pen")
            self.play(Write(t), Write(vs), Write(t2), run_time=1.1)
            q = self.hand_digit("哪个多？", [3.35, 3.15], 52, self.RED)
            self.play(Write(q), run_time=0.7)
            self.play(FadeIn(self.squiggle([-6.45, 2.45], 1.0)), run_time=0.25)
            star = VGroup(*[Line([4.2 + 0.18 * np.cos(a), 1.9 + 0.18 * np.sin(a), 0],
                                 [4.2 + 0.34 * np.cos(a), 1.9 + 0.34 * np.sin(a), 0],
                                 color=self.MUTED, stroke_width=2.4)
                            for a in np.linspace(0, 2 * np.pi, 5)[:-1]])
            self.play(FadeIn(star), run_time=0.2)

    def b2(self):
        with self.beat("b02"):
            half = self.hand_digit("只占一半", [-5.05, 2.05], 44, self.MUTED, tilt=-0.03)
            self.play(Write(half), run_time=0.6)
            bar_l = self.wobbly([-6.3, 1.6], [-2.2, 1.6], width=4)
            bar_r = self.wobbly([-1.9, 1.6], [2.2, 1.6], width=4, color=self.MUTED)
            self.play(Create(bar_l), Create(bar_r), run_time=0.5)
            note = self.hand_digit("看着少一半", [4.45, 2.25], 38, self.MUTED)
            self.play(Write(note), run_time=0.5)

    def b3(self):
        with self.beat("b03"):
            ys = [0.75, 0.05, -0.65, -1.35, -2.05, -2.75]
            self.left = VGroup(*[self.hand_digit(str(i + 1), [-5.6, ys[i]], 48) for i in range(6)])
            self.right = VGroup(*[self.hand_digit(str(2 * (i + 1)), [-0.6, ys[i]], 48) for i in range(6)])
            self.log("pen")
            for i in range(6):
                self.play(FadeIn(self.left[i]), FadeIn(self.right[i]), run_time=0.13)
                if i < 3:
                    self.play(Create(self.arrow([-5.1, ys[i]], [-1.1, ys[i]])), run_time=0.18)
                    self.log("pen")
            self.wait(0.3)

    def b4(self):
        with self.beat("b04"):
            for y in (-1.35, -2.05, -2.75):
                self.play(Create(self.arrow([-5.1, y], [-1.1, y])), run_time=0.18)
                self.log("pen")
            def dots_at(x):
                return VGroup(*[Line([x, -3.05 - 0.16 * k, 0], [x + 0.02, -3.05 - 0.16 * k, 0],
                                     color=self.MUTED, stroke_width=7) for k in range(3)])
            self.play(FadeIn(dots_at(-0.58)), FadeIn(dots_at(-5.58)), run_time=0.3)
            note = self.hand_digit("每个都有搭档", [3.95, -0.95], 40, self.MUTED)
            self.play(Write(note), run_time=0.6)
            cross = VGroup(
                Line([3.45, 2.50, 0], [5.50, 1.98, 0], color=self.RED, stroke_width=3.2),
                Line([3.45, 1.98, 0], [5.50, 2.50, 0], color=self.RED, stroke_width=3.2),
            )
            self.play(Create(cross), run_time=0.4)
            self.log("pen")

    def b5(self):
        with self.beat("b05"):
            ring = Ellipse(width=6.2, height=4.5, color=self.RED, stroke_width=3.4,
                           fill_opacity=0).move_to([-3.1, -1.05, 0]).rotate(-0.05)
            self.play(Create(ring), run_time=0.7)
            end = self.hand_digit("一样多", [3.7, -2.15], 62, self.RED)
            self.play(Write(end), run_time=0.7)
            sub = self.hand_digit("一一对应", [3.7, -3.0], 38, self.MUTED)
            self.play(Write(sub), run_time=0.5)
            under = VGroup(*[Line([2.55 + 0.9 * i, -2.42 - 0.03 * (i % 2), 0],
                                  [3.10 + 0.9 * i, -2.46 + 0.03 * (i % 2), 0],
                                  color=self.RED, stroke_width=3.0) for i in range(3)])
            self.play(Create(under), run_time=0.35)
            self.wait(0.8)
