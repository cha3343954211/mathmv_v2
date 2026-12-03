"""EP.12《配方：补一个，还一个》— 玻璃板 Lightboard 样片。

黑场、发光字、讲师的剪影：字是写在玻璃上的，人是站在玻璃后的。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Arc, Ellipse, FadeIn, FadeOut, Line, MathTex, Polygon,
    RoundedRectangle, Text, VGroup, Write, config, smooth,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import TimedScene

ROOT = Path(__file__).resolve().parents[1]
EVENTS = ROOT / "build" / "ep12_events.json"


class Ep12Lightboard(TimedScene):
    TIMING = "build/timing_ep12.json"
    BG = "#05070A"
    GLOW = "#DFF3FF"
    CYAN = "#7FD4FF"
    YELLOW = "#FFD479"
    SIL = "#2A3846"
    RIM = "#6E97B8"

    def setup(self):
        super().setup()
        self.events = []

    def tear_down(self):
        super().tear_down()
        EVENTS.write_text(json.dumps({"events": self.events}, ensure_ascii=False, indent=2),
                          encoding="utf-8")

    def log(self, kind):
        self.events.append({"kind": kind, "t": round(float(self.renderer.time), 3)})

    # ------------------------------------------------------------ board
    def glass(self):
        edge = Line([-7.2, -3.35, 0], [7.2, -3.35, 0], color="#2A4459", stroke_width=3,
                    stroke_opacity=0.9)
        sheen = Line([-7.2, -3.30, 0], [7.2, -3.30, 0], color="#4C7C9E", stroke_width=1.2,
                     stroke_opacity=0.35)
        self.add(edge, sheen)

    def glow(self, mob, layer=(1.03, 1.075, 1.13), op=(0.26, 0.12, 0.05)):
        copies = VGroup(*[mob.copy().scale(s).set_opacity(o) for s, o in zip(layer, op)])
        return VGroup(copies, mob)

    def line(self, tex, y, size=54, color=None, x=1.15):
        m = MathTex(tex, font_size=size, color=color or self.GLOW)
        m.move_to([x, y, 0])
        return self.glow(m)

    def person(self, x, scale=1.0):
        head = Ellipse(width=0.60, height=0.72, fill_color=self.SIL, stroke_width=0)
        neck = RoundedRectangle(corner_radius=0.05, width=0.26, height=0.30,
                                fill_color=self.SIL, stroke_width=0)
        body = Polygon([-0.62, -1.85, 0], [-0.46, 0.40, 0], [0.46, 0.40, 0], [0.62, -1.85, 0],
                       fill_color=self.SIL, stroke_width=0)
        head.move_to([0, 1.45, 0])
        neck.move_to([0, 0.95, 0])
        core = VGroup(body, neck, head).scale(scale)
        core.set_fill(self.SIL, 0.92)
        halo = VGroup(*[core.copy().scale(1 + 0.055 * k).set_fill(self.SIL, 0.055)
                        for k in range(1, 7)])
        arm = Line([0.42, 0.10, 0], [0.98, 0.90, 0], color=self.SIL, stroke_width=18)
        rim_head = Arc(radius=0.37, start_angle=1.9, angle=1.5, arc_center=[0, 1.45, 0],
                       color=self.RIM, stroke_width=2.4, stroke_opacity=0.8)
        rim_body = Line([-0.60, -1.80, 0], [-0.46, 0.40, 0], color=self.RIM, stroke_width=2.6,
                        stroke_opacity=0.75)
        g = VGroup(halo, core, arm, rim_head, rim_body)
        return g.scale(scale).move_to([x, -1.55, 0])

    # ------------------------------------------------------------ beats
    def construct(self):
        self.wait(self.preroll)
        self.glass()
        self.teacher = self.person(-5.75, 1.12)
        self.add(self.teacher)
        self.b1()
        self.b2()
        self.b3()
        self.b4()
        self.wait(self.timing["post"])

    def b1(self):
        with self.beat("b01"):
            self.l1 = self.line(r"x^2+6x+5", 2.35, 58)
            self.play(self.teacher.animate.shift(RIGHT * 1.4), run_time=0.8)
            self.log("pen")
            self.play(Write(self.l1), run_time=1.4)
            self.play(self.teacher.animate.shift(LEFT * 1.4), run_time=0.8)

    def b2(self):
        with self.beat("b02"):
            self.l2 = self.line(r"=x^2+6x+9-9+5", 1.15, 54)
            self.play(self.teacher.animate.shift(RIGHT * 1.5), run_time=0.7)
            self.log("pen")
            self.play(Write(self.l2), run_time=1.6)
            self.play(self.teacher.animate.shift(LEFT * 1.5), run_time=0.7)

    def b3(self):
        with self.beat("b03"):
            self.l3 = self.line(r"=(x+3)^2-4", -0.05, 58, self.YELLOW)
            self.play(self.teacher.animate.shift(RIGHT * 1.5), run_time=0.7)
            self.log("pen")
            self.play(Write(self.l3), run_time=1.5)
            self.play(self.teacher.animate.shift(LEFT * 1.5), run_time=0.7)

    def b4(self):
        with self.beat("b04"):
            word = Text("顶点", font="KaiTi", font_size=40, color=self.CYAN)
            coord = MathTex(r"(-3,\,-4)", font_size=48, color=self.CYAN)
            self.vertex = self.glow(VGroup(word, coord).arrange(RIGHT, buff=0.18)
                                    .move_to([1.15, -1.45, 0]))
            self.play(Write(self.vertex), run_time=1.4)
            note = Text("补一个，还一个", font="KaiTi", font_size=34, color="#7FA6BF")
            note.move_to([1.15, -2.55, 0])
            self.play(FadeIn(note), run_time=0.7)
            self.play(self.teacher.animate.shift(RIGHT * 0.6), run_time=0.8)
            self.wait(1.2)
