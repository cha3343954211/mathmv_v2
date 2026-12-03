"""EP.07《负负得正，是转了两圈》— 竖屏钩子样片（9:16，无口播）。

3 秒钩子 + 一个动作 + 一句收束。烧字幕，静音可看。
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Arc, Create, Dot, FadeIn, FadeOut, Line, MathTex,
    MoveAlongPath, Scene, Text, VGroup, smooth, config,
)

ROOT = Path(__file__).resolve().parents[1]
EVENTS = ROOT / "build" / "ep07_events.json"

# 竖屏画幅：宽 4.5 / 高 8，与 1080×1920 的像素比例一致
config.frame_width = 4.5
config.frame_height = 8.0


class Ep07Vertical(Scene):
    BG = "#0F1115"
    INK = "#F2F5F9"
    MUTED = "#7C8798"
    YELLOW = "#F2C94C"
    CYAN = "#56CCF2"

    def setup(self):
        super().setup()
        self.camera.background_color = self.BG
        self.events = []
        self.R = 1.45
        self.Y = 0.55

    def tear_down(self):
        super().tear_down()
        EVENTS.write_text(json.dumps({"events": self.events}, ensure_ascii=False, indent=2),
                          encoding="utf-8")

    def log(self, kind):
        self.events.append({"kind": kind, "t": round(float(self.renderer.time), 3)})

    def text(self, s, y, size=56, color=None):
        return Text(s, font="KaiTi", font_size=size, color=color or self.INK).move_to([0, y, 0])

    def math(self, s, y, size=56, color=None):
        return MathTex(s, font_size=size, color=color or self.INK).move_to([0, y, 0])

    def row(self, tex, chinese, y, color=None, size=52, gap=0.16):
        m = MathTex(tex, font_size=size, color=color or self.INK)
        t = Text(chinese, font="KaiTi", font_size=size, color=color or self.INK)
        return VGroup(m, t).arrange(RIGHT, buff=gap, aligned_edge=DOWN).move_to([0, y, 0])

    def construct(self):
        self.wait(0.25)

        # —— 钩子 ——
        t1 = self.text("负 × 负", 3.15, 54)
        t2 = self.text("= 正？", 2.45, 54, self.YELLOW)
        self.play(FadeIn(t1, shift=DOWN * 0.12), run_time=0.5)
        self.play(FadeIn(t2, shift=DOWN * 0.12), run_time=0.45)
        self.play(t2.animate.scale(1.08), run_time=0.28)
        self.play(t2.animate.scale(1 / 1.08), run_time=0.28)
        self.wait(0.6)

        # —— 数轴 ——
        axis = Line([-1.95, self.Y, 0], [1.95, self.Y, 0], color=self.MUTED, stroke_width=3)
        ticks = VGroup(*[Line([x, self.Y - 0.09, 0], [x, self.Y + 0.09, 0],
                              color=self.MUTED, stroke_width=2.6) for x in (-self.R, self.R)])
        zero = Dot([0, self.Y, 0], radius=0.055, color=self.MUTED)
        self.play(Create(axis), FadeIn(ticks), FadeIn(zero), run_time=0.8)

        dot = Dot([self.R, self.Y, 0], radius=0.13, color=self.CYAN)
        lab = MathTex("2", font_size=52, color=self.CYAN).next_to(dot, DOWN, buff=0.22)
        self.play(FadeIn(dot), FadeIn(lab), run_time=0.45)

        c1 = self.row(r"\times(-1)", "：转半圈", -1.60, size=38)
        self.play(FadeIn(c1), run_time=0.45)
        self.wait(0.4)

        arc = Arc(radius=self.R, start_angle=0, angle=np.pi, arc_center=[0, self.Y, 0],
                  color=self.YELLOW, stroke_width=5, stroke_opacity=0.9)
        self.log("whoosh")
        self.play(Create(arc), FadeOut(lab), run_time=0.45)
        self.play(MoveAlongPath(dot, arc), run_time=1.6, rate_func=smooth)
        newlab = MathTex("-2", font_size=52, color=self.YELLOW).next_to(dot, DOWN, buff=0.22)
        self.play(FadeIn(newlab), run_time=0.3)
        self.wait(0.9)

        # —— 第二次半圈 ——
        c2 = self.row(r"\times(-1)", "：又转回来", -1.60, size=38)
        self.play(FadeOut(c1), FadeIn(c2), run_time=0.45)
        arc2 = Arc(radius=self.R, start_angle=np.pi, angle=-np.pi, arc_center=[0, self.Y, 0],
                   color=self.CYAN, stroke_width=5, stroke_opacity=0.9)
        self.log("whoosh")
        self.play(Create(arc2), FadeOut(newlab), run_time=0.45)
        self.play(MoveAlongPath(dot, arc2), run_time=1.6, rate_func=smooth)
        back = MathTex("2", font_size=52, color=self.CYAN).next_to(dot, DOWN, buff=0.22)
        self.play(FadeIn(back), run_time=0.3)
        self.wait(0.8)

        # —— 收束 ——
        c3 = self.text("两次半圈 = 一整圈", -1.30, 34)
        c4 = self.math(r"(-2)\times(-3)=+6", -2.30, 50, self.YELLOW)
        self.play(FadeOut(c2), FadeIn(c3), run_time=0.45)
        self.play(FadeIn(c4, shift=UP * 0.08), run_time=0.6)
        self.play(FadeOut(t1), FadeOut(t2), run_time=0.45)
        self.wait(1.4)

        e1 = self.text("负负得正", 3.10, 40, self.MUTED)
        e2 = self.text("不是规定，是转了两圈", 2.55, 30, self.MUTED)
        self.play(FadeIn(e1), FadeIn(e2), run_time=0.7)
        self.wait(2.0)
