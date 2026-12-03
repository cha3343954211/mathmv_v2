"""EP.15《无限旅馆》— 电影科普样片（CG 版）。

2.39:1 遮幅、暖冷对撞的调色、大字、极慢的推进：
没有实拍素材，就把"电影感"全部压在光、字和节奏上。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, FadeIn, FadeOut, Line, Rectangle,
    ReplacementTransform, Text, VGroup, config,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import TimedScene

ROOT = Path(__file__).resolve().parents[1]
EVENTS = ROOT / "build" / "ep15_events.json"


class Ep15Cinematic(TimedScene):
    TIMING = "build/timing_ep15.json"
    AMBER = "#F2B25C"
    AMBER_DIM = "#6E5230"
    INK = "#F4EFE7"
    BAND = 1.62

    # 走廊：x 位置、门高、门底 y
    XS = [-5.75, -4.15, -2.95, -2.00, -1.25, -0.68, -0.26]
    HS = [2.30, 1.52, 1.02, 0.70, 0.48, 0.33, 0.22]
    BY = [-1.62, -1.38, -1.20, -1.06, -0.96, -0.90, -0.86]

    def setup(self):
        super().setup()
        self.events = []

    def tear_down(self):
        super().tear_down()
        EVENTS.write_text(json.dumps({"events": self.events}, ensure_ascii=False, indent=2),
                          encoding="utf-8")

    def log(self, kind):
        self.events.append({"kind": kind, "t": round(float(self.renderer.time), 3)})

    # ------------------------------------------------------------ look
    def backdrop(self):
        cols = ["#05080D", "#070B12", "#0A1018", "#0C141D", "#0E1822", "#101C26",
                "#121F29", "#14222C", "#12202A", "#101C25", "#0C161E", "#0A1219",
                "#080E14", "#06090E"]
        n = len(cols)
        for i, c in enumerate(cols):
            y0 = 4 - i * (8 / n)
            r = Rectangle(width=16, height=8 / n + 0.02, stroke_width=0,
                          fill_color=c, fill_opacity=1).move_to([0, y0 - 4 / n, 0])
            self.add(r)

    def bars(self):
        top = Rectangle(width=16, height=4 - self.BAND, stroke_width=0,
                        fill_color="#000000", fill_opacity=1).move_to(
            [0, (4 + self.BAND) / 2, 0])
        bot = Rectangle(width=16, height=4 - self.BAND, stroke_width=0,
                        fill_color="#000000", fill_opacity=1).move_to(
            [0, -(4 + self.BAND) / 2, 0])
        self.bar_g = VGroup(top, bot)
        self.add(self.bar_g)

    def front(self):
        self.bring_to_front(self.bar_g)

    def door(self, i, label, big=1.0):
        x, h = self.XS[i], self.HS[i] * big
        base = self.BY[i]
        w = h * 0.62
        col = self.AMBER if i < 4 else self.AMBER_DIM
        frame = Rectangle(width=w, height=h, stroke_color=col,
                          stroke_width=max(1.0, 3.4 * (1 - i / 8)),
                          fill_color=col, fill_opacity=0.10 + 0.18 * (1 - i / 8))
        frame.move_to([x, base + h / 2, 0])
        num = Text(label, font="KaiTi", font_size=max(11, int(34 - 4 * i)), color=col)
        num.next_to(frame, UP, buff=0.10 + 0.03 * i)
        return VGroup(frame, num)

    def corridor(self, labels):
        floor = Line([-6.8, -1.70, 0], [-0.05, -0.84, 0], color="#2C5771",
                     stroke_width=2.6, stroke_opacity=0.95)
        roof = Line([-6.6, 0.85, 0], [-0.05, -0.62, 0], color="#17303D",
                    stroke_width=1.6, stroke_opacity=0.55)
        g = VGroup(floor, roof)
        for i, lab in enumerate(labels):
            g.add(self.door(i, lab))
        return g

    # ------------------------------------------------------------ beats
    def construct(self):
        self.backdrop()
        self.bars()
        self.wait(self.preroll - 0.2)

        self.doors = self.corridor(["1", "2", "3", "4", "5", "6", "7"])
        self.b1()
        self.b2()
        self.b3()
        self.b4()
        self.b5()
        self.wait(self.timing["post"])

    def b1(self):
        with self.beat("b01"):
            self.log("whoosh")
            self.play(FadeIn(self.doors, shift=RIGHT * 0.10), run_time=2.2)
            self.title = Text("无限旅馆", font="KaiTi", font_size=56, color=self.INK)
            self.title.move_to([-3.15, 1.30, 0])
            self.play(FadeIn(self.title, shift=UP * 0.08), run_time=1.2)
            self.front()

    def b2(self):
        with self.beat("b02"):
            self.full = Text("客满", font="KaiTi", font_size=40, color=self.AMBER)
            self.full.move_to([-2.35, 0.55, 0])
            self.play(FadeIn(self.full), run_time=0.8)
            self.front()

    def b3(self):
        with self.beat("b03"):
            self.play(FadeOut(self.title), FadeOut(self.full), run_time=0.8)
            self.ask = Text("还能再住一位？", font="KaiTi", font_size=48, color=self.INK)
            self.ask.move_to([-2.55, 0.72, 0])
            self.play(FadeIn(self.ask, shift=UP * 0.08), run_time=1.0)
            self.front()

    def b4(self):
        with self.beat("b04"):
            self.play(FadeOut(self.ask), run_time=0.6)
            shifted = self.corridor(["2", "3", "4", "5", "6", "7", "8"])
            self.log("slide")
            self.play(*[ReplacementTransform(a, b)
                        for a, b in zip(self.doors, shifted)], run_time=2.4)
            self.doors = shifted
            newdoor = self.door(0, "1")
            newdoor.next_to(self.doors[0], LEFT, buff=-0.1)
            self.play(FadeIn(newdoor), run_time=1.0)
            self.front()
            self.newdoor = newdoor

    def b5(self):
        with self.beat("b05"):
            tail = VGroup()
            for k in range(6):
                d = self.door(6, str(9 + k))
                d.scale(0.62).move_to([-0.26 + 0.42 + 0.20 * k, -0.72 + 0.03 * k, 0])
                tail.add(d)
            self.log("whoosh")
            self.play(FadeIn(tail), run_time=1.6)
            line = Text("无限，不是很大，是没有尽头。", font="KaiTi", font_size=42,
                        color=self.INK)
            line.move_to([-0.6, -0.30, 0])
            self.play(FadeOut(self.doors), FadeOut(tail), FadeOut(self.newdoor),
                      FadeIn(line, shift=UP * 0.06), run_time=1.4)
            self.play(FadeOut(line), run_time=0.8)
            end = Text("∞", font="KaiTi", font_size=118, color=self.AMBER)
            end.move_to([-1.2, 0.15, 0])
            self.play(FadeIn(end), run_time=1.0)
            self.front()
            self.wait(1.2)
