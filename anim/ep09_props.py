"""EP.09《抛 12 次，为什么不是正好一半》— 实景道具样片。

木桌、硬币、一只手：概率这件事，用眼睛数得出来。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Circle, Ellipse, FadeIn, FadeOut, Line, MathTex,
    Text, Transform, VGroup, Write, config,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import TimedScene

ROOT = Path(__file__).resolve().parents[1]
EVENTS = ROOT / "build" / "ep09_events.json"


class Ep09Props(TimedScene):
    TIMING = "build/timing_ep09.json"
    BG = "#7A5638"
    WOOD_L = "#8C6242"
    WOOD_D = "#5E402A"
    INK = "#F6EFE4"
    MUTED = "#C8B49B"
    GOLD = "#E4C46E"
    GOLD_D = "#8A6A24"
    SKIN = "#E8C9A8"
    SKIN_D = "#C9A784"
    YELLOW = "#F2C94C"

    XS = [-5.30, -4.10, -2.90, -1.70, -0.50, 0.70]
    ROW1, ROW2 = 0.95, -0.55
    R = 0.40

    def setup(self):
        super().setup()
        self.events = []

    def tear_down(self):
        super().tear_down()
        EVENTS.write_text(json.dumps({"events": self.events}, ensure_ascii=False, indent=2),
                          encoding="utf-8")

    def log(self, kind):
        self.events.append({"kind": kind, "t": round(float(self.renderer.time), 3)})

    # ---------------------------------------------------------------- table
    def table(self):
        for i, x in enumerate(np.linspace(-7.4, 7.4, 26)):
            amp = 0.04 if i % 2 == 0 else 0.07
            pts = [(x + amp * np.sin(y / 1.4 + i), y, 0) for y in np.linspace(-4.1, 4.1, 24)]
            self.add(Line(pts[0], pts[-1], color=self.WOOD_D, stroke_width=2,
                          stroke_opacity=0.18))

    def coin(self, pos, face="字"):
        disc = Circle(radius=self.R, stroke_color=self.GOLD_D, stroke_width=3,
                      fill_color=self.GOLD, fill_opacity=1)
        rim = Circle(radius=self.R * 0.80, stroke_color="#A8842F", stroke_width=1.6,
                     fill_color="#DDBB63", fill_opacity=1)
        lab = Text(face, font="KaiTi", font_size=34, color="#6B4E12")
        g = VGroup(disc, rim, lab).move_to(pos)
        shadow = Ellipse(width=self.R * 2.05, height=self.R * 1.55,
                         fill_color="#000000", fill_opacity=0.25, stroke_width=0)
        return g, shadow

    def hand(self):
        palm = Ellipse(width=1.7, height=1.0, fill_color=self.SKIN,
                       stroke_color=self.SKIN_D, stroke_width=2.5)
        fingers = VGroup(*[
            Ellipse(width=0.46, height=1.15, fill_color=self.SKIN,
                    stroke_color=self.SKIN_D, stroke_width=2.2).move_to([-0.62 + 0.42 * i, -0.75, 0])
            for i in range(4)])
        shadow = VGroup(palm.copy(), fingers.copy()).set_fill("#000000", 0.22).set_stroke(width=0)
        shadow.shift(np.array([0.14, -0.12, 0]))
        return VGroup(shadow, palm, fingers)

    def flip(self, coin, face, rt=0.26):
        self.remove(coin[2])
        self.play(coin.animate.stretch(0.10, 0), run_time=rt / 2)
        self.play(coin.animate.stretch(10, 0), run_time=rt / 2)
        coin.add(Text(face, font="KaiTi", font_size=34,
                      color="#6B4E12").move_to(coin[0].get_center()))

    # ---------------------------------------------------------------- beats
    def construct(self):
        self.wait(self.preroll)
        self.table()
        self.b1()
        self.b2()
        self.b3()
        self.b4()
        self.b5()
        self.b6()
        self.wait(self.timing["post"])

    def b1(self):
        with self.beat("b01"):
            h = self.hand()
            h.move_to([8.2, 2.2, 0])
            self.add(h)
            self.play(h.animate.move_to([5.6, 2.2, 0]), run_time=0.8)
            coins = []
            for i, x in enumerate(self.XS):
                c, sh = self.coin([x + 0.6, self.ROW1 + 0.5, 0])
                self.add(sh, c)
                c.save_state()
                self.play(c.animate.move_to([x, self.ROW1, 0]),
                          sh.animate.move_to([x, self.ROW1 - 0.06, 0]),
                          h.animate.move_to([x + 0.45, 2.2, 0]),
                          run_time=0.28)
                self.log("clink")
                coins.append(c)
            self.row1 = coins
            self.play(h.animate.move_to([8.4, 2.2, 0]), run_time=0.7)
            self.hand_mob = h
            self.play(FadeOut(h), run_time=0.2)

    def b2(self):
        with self.beat("b02"):
            faces = ["字", "字", "花", "字", "花", "字"]
            for c, f in zip(self.row1, faces):
                self.flip(c, f)
                self.log("clink")
            self.play(self.row1[2].animate.scale(1.0), run_time=0.01)
            tally = Text("正 4 · 反 2", font="KaiTi", font_size=46, color=self.INK)
            tally.move_to([4.25, 1.95, 0])
            self.play(FadeIn(tally, shift=UP * 0.06), run_time=0.5)
            self.tally = tally
            self.frac1 = MathTex(r"\frac{4}{6}", font_size=64, color=self.YELLOW)
            self.frac1.move_to([4.25, 1.05, 0])
            self.play(FadeIn(self.frac1), run_time=0.4)

    def b3(self):
        with self.beat("b03"):
            h = self.hand()
            h.move_to([8.2, -2.0, 0])
            self.add(h)
            self.play(h.animate.move_to([5.6, -2.0, 0]), run_time=0.7)
            coins = []
            for i, x in enumerate(self.XS):
                c, sh = self.coin([x + 0.6, self.ROW2 + 0.5, 0])
                self.add(sh, c)
                self.play(c.animate.move_to([x, self.ROW2, 0]),
                          sh.animate.move_to([x, self.ROW2 - 0.06, 0]),
                          h.animate.move_to([x + 0.45, -2.0, 0]), run_time=0.24)
                self.log("clink")
                coins.append(c)
            self.row2 = coins
            self.play(h.animate.move_to([8.4, -2.0, 0]), run_time=0.6)
            self.play(FadeOut(h), run_time=0.2)

            faces = ["花", "字", "字", "花", "字", "花"]
            for c, f in zip(self.row2, faces):
                self.flip(c, f)
                self.log("clink")
            new_tally = Text("正 7 · 反 5", font="KaiTi", font_size=46, color=self.INK)
            new_tally.move_to([4.25, 1.95, 0])
            self.play(Transform(self.tally, new_tally), run_time=0.4)

    def b4(self):
        with self.beat("b04"):
            track = Line([2.95, -1.55, 0], [5.55, -1.55, 0], color=self.MUTED, stroke_width=8)
            half = Line([2.95 + 2.60 * 0.5, -1.79, 0], [2.95 + 2.60 * 0.5, -1.31, 0],
                        color=self.INK, stroke_width=3)
            lab_half = MathTex(r"\frac{1}{2}", font_size=34, color=self.MUTED)
            lab_half.next_to(half, DOWN, buff=0.10)
            self.play(FadeIn(track), FadeIn(half), FadeIn(lab_half), run_time=0.5)
            fill = Line([2.95, -1.55, 0], [2.95 + 2.60 * (7 / 12), -1.55, 0],
                        color=self.YELLOW, stroke_width=8)
            self.play(Write(fill), run_time=0.8)
            self.fill = fill

    def b5(self):
        with self.beat("b05"):
            frac = MathTex(r"\frac{7}{12}", font_size=54, color=self.YELLOW)
            frac.move_to([4.25, 1.05, 0])
            self.play(FadeOut(self.frac1), FadeIn(frac), run_time=0.45)
            note = Text("频率 ≠ 概率", font="KaiTi", font_size=40, color=self.INK)
            note.move_to([4.25, -2.45, 0])
            self.play(FadeIn(note), run_time=0.5)
            self.note = note

    def b6(self):
        with self.beat("b06"):
            end = Text("次数不会正好一半，比例会靠近一半", font="KaiTi", font_size=40,
                       color=self.INK)
            end.move_to([0.0, -3.20, 0])
            self.play(FadeIn(end, shift=UP * 0.06), run_time=0.7)
            self.wait(1.0)
