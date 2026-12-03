"""EP.04《a 改变了什么》— 参数剧场样片（无口播 / 屏幕记录感）。

白底、固定坐标系、一个滑块、一条随参数连续变形的曲线。
观众看到的不是"讲解"，而是"操作"。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Axes, DecimalNumber, Dot, FadeIn, FadeOut, Line, MathTex,
    RoundedRectangle, Text, VGroup, ValueTracker, always_redraw, smooth,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from manim import Scene

ROOT = Path(__file__).resolve().parents[1]
EVENTS = ROOT / "build" / "ep04_events.json"


class Ep04Parameter(Scene):
    BG = "#FDFDFB"
    INK = "#1F2937"
    MUTED = "#9AA3AF"
    BLUE = "#2D5A7B"
    ACCENT = "#B53826"

    def setup(self):
        super().setup()
        self.camera.background_color = self.BG
        self.events: list[dict] = []
        self.a = ValueTracker(1.0)

    def tear_down(self):
        super().tear_down()
        EVENTS.write_text(json.dumps({"events": self.events}, ensure_ascii=False, indent=2),
                          encoding="utf-8")

    def log(self, kind, note=""):
        self.events.append({"kind": kind, "t": round(float(self.renderer.time), 3), "note": note})

    def caption(self, s, color=None, at=(0.2, -2.45)):
        t = Text(s, font="KaiTi", font_size=32, color=color or self.INK)
        plate = RoundedRectangle(corner_radius=0.14, width=t.width + 0.55,
                                 height=t.height + 0.34, stroke_color="#E3E7EC",
                                 stroke_width=1.6, fill_color="#FFFFFF", fill_opacity=0.94)
        plate.move_to([at[0], at[1], 0])
        t.move_to(plate.get_center())
        return VGroup(plate, t)

    def construct(self):
        self.wait(0.4)

        ax = Axes(
            x_range=[-3, 3, 1], y_range=[-4, 6, 2],
            x_length=7.0, y_length=4.2,
            axis_config={"color": self.MUTED, "stroke_width": 2.0, "tip_length": 0.16,
                         "include_ticks": True, "tick_size": 0.05},
        ).move_to([0.2, 0.45, 0])
        x_lab = MathTex("x", font_size=28, color=self.MUTED)
        x_lab.next_to(ax.x_axis.get_end(), RIGHT, buff=0.10)
        y_lab = MathTex("y", font_size=28, color=self.MUTED)
        y_lab.next_to(ax.y_axis.get_end(), UP, buff=0.10)
        self.play(FadeIn(ax), FadeIn(x_lab), FadeIn(y_lab), run_time=1.0)

        curve = always_redraw(lambda: ax.plot(
            lambda x: self.a.get_value() * x * x, x_range=[-2.35, 2.35, 0.02],
            color=self.BLUE, stroke_width=4.0))
        self.add(curve)

        # 滑块
        track = Line([-3.1, -3.15, 0], [3.1, -3.15, 0], color="#D8DEE6", stroke_width=8)
        knob = always_redraw(lambda: Dot(
            radius=0.13, color=self.BLUE).move_to(
            [-3.1 + (self.a.get_value() + 1.5) / 3.0 * 6.2, -3.15, 0]))
        lo = MathTex("-1.5", font_size=24, color=self.MUTED).next_to(track.get_start(), DOWN, buff=0.12)
        hi = MathTex("1.5", font_size=24, color=self.MUTED).next_to(track.get_end(), DOWN, buff=0.12)
        self.play(FadeIn(track), FadeIn(lo), FadeIn(hi), FadeIn(knob), run_time=0.6)

        readout = VGroup(
            MathTex("a", font_size=40, color=self.INK),
            MathTex("=", font_size=40, color=self.INK),
        ).arrange(RIGHT, buff=0.12).move_to([-5.75, 3.35, 0])
        num = DecimalNumber(1.00, num_decimal_places=2, font_size=38, color=self.ACCENT)
        num.next_to(readout, RIGHT, buff=0.12)
        num.add_updater(lambda m: m.set_value(self.a.get_value()))
        self.play(FadeIn(readout), FadeIn(num), run_time=0.5)

        # x = 1 处的高度指示
        marker = always_redraw(lambda: Line(
            [ax.c2p(1, 0)[0], ax.c2p(1, 0)[1], 0],
            [ax.c2p(1, 0)[0], ax.c2p(1, self.a.get_value())[1], 0],
            color=self.ACCENT, stroke_width=3.0))
        mdot = always_redraw(lambda: Dot(
            ax.c2p(1, self.a.get_value()), radius=0.075, color=self.ACCENT))
        self.add(marker, mdot)

        # —— 一、开口向上 ——
        c1 = self.caption("a 越小，开口越宽")
        self.play(FadeIn(c1), run_time=0.5)
        self.wait(1.2)
        self.log("drag", "a:1.00->0.25")
        self.play(self.a.animate.set_value(0.25), run_time=3.2, rate_func=smooth)
        self.wait(1.0)
        self.play(FadeOut(c1), run_time=0.4)

        # —— 二、退化成直线（静音点）——
        self.log("silent_start")
        self.play(self.a.animate.set_value(0.0), run_time=2.4, rate_func=smooth)
        c2 = self.caption("a = 0：曲线退化成一条直线", color=self.ACCENT)
        self.play(FadeIn(c2, shift=UP * 0.06), run_time=0.6)
        self.log("silent_end")
        self.wait(1.6)

        # —— 三、开口向下 ——
        self.play(FadeOut(c2), run_time=0.3)
        self.log("drag", "a:0.00->-1.00")
        self.play(self.a.animate.set_value(-1.0), run_time=3.0, rate_func=smooth)
        c3 = self.caption("a < 0：开口向下")
        self.play(FadeIn(c3), run_time=0.5)
        self.wait(1.4)

        # —— 四、家族合影 ——
        ghost = VGroup(*[
            ax.plot(lambda x, k=k: k * x * x, x_range=[-2.25, 2.25, 0.02],
                    color=self.BLUE, stroke_width=2.0, stroke_opacity=0.22)
            for k in (-1.2, -0.4, 0.4, 1.2)
        ])
        self.play(FadeOut(c3), FadeIn(ghost), run_time=0.8)
        c4 = self.caption("a 只改一件事：开口的方向与宽窄")
        self.play(FadeIn(c4), run_time=0.6)
        self.wait(2.2)

        self.play(FadeOut(c4), FadeOut(ghost), run_time=0.6)
        self.log("drag", "a:-1.00->1.00")
        self.play(self.a.animate.set_value(1.0), run_time=2.2, rate_func=smooth)
        self.wait(1.6)

        self.play(FadeOut(curve), FadeOut(marker), FadeOut(mdot), FadeOut(num),
                  FadeOut(readout), FadeOut(track), FadeOut(knob), FadeOut(lo), FadeOut(hi),
                  FadeOut(ax), FadeOut(x_lab), FadeOut(y_lab), run_time=0.8)
