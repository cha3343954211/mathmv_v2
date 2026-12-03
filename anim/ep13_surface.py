"""EP.13《梯度指向哪里》— 三维曲面样片。

一个马鞍面、一个点、一支箭头：把"最陡上升"从想象变成可见。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, ORIGIN, Arrow3D, Create, Dot3D, FadeIn, FadeOut,
    MathTex, Surface, Text, ThreeDAxes, ThreeDScene, VGroup, Write, config,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parents[1]
EVENTS = ROOT / "build" / "ep13_events.json"


class Ep13Surface(ThreeDScene):
    BG = "#0B0E14"
    INK = "#E8EEF6"
    MUTED = "#7C8798"
    CYAN = "#5EC8C8"
    YELLOW = "#F2C94C"
    BLUE_A = "#27405A"
    BLUE_B = "#345C7E"

    def setup(self):
        super().setup()
        self.camera.background_color = self.BG
        self.events = []
        data = json.loads((ROOT / "build" / "timing_ep13.json").read_text(encoding="utf-8"))
        self.beats = {b["id"]: b for b in data["beats"]}
        self.total = data["total"]
        self.t0 = 0.0

    def start(self):
        self.t0 = self.renderer.time

    def pad(self, bid):
        left = self.beats[bid]["dur"] - (self.renderer.time - self.t0)
        if left > 0.02:
            self.wait(left)

    def tear_down(self):
        super().tear_down()
        EVENTS.write_text(json.dumps({"events": self.events}, ensure_ascii=False, indent=2),
                          encoding="utf-8")

    def log(self, kind):
        self.events.append({"kind": kind, "t": round(float(self.renderer.time), 3)})

    def f(self, x, y):
        return x * x - y * y

    def construct(self):
        self.wait(0.40)

        axes = ThreeDAxes(x_range=[-2.4, 2.4, 1], y_range=[-2.4, 2.4, 1],
                          z_range=[-4, 5, 2], x_length=5.2, y_length=5.2, z_length=3.6,
                          axis_config={"color": self.MUTED, "stroke_width": 1.6,
                                       "include_ticks": False})
        surf = Surface(
            lambda u, v: axes.c2p(u, v, self.f(u, v)),
            u_range=[-2, 2], v_range=[-2, 2], resolution=(20, 20),
            fill_color=self.BLUE_A, stroke_color=self.BLUE_B, stroke_width=0.6,
            fill_opacity=0.85,
        )
        surf.set_fill_by_checkerboard(self.BLUE_A, self.BLUE_B, opacity=0.85)

        self.set_camera_orientation(phi=62 * np.pi / 180, theta=-58 * np.pi / 180, zoom=0.92)
        self.begin_ambient_camera_rotation(rate=0.012)

        px, py = 1.0, 0.5
        z = self.f(px, py)
        grad = np.array([2 * px, -2 * py])
        gdir = grad / np.linalg.norm(grad)

        # —— b01：马鞍面 ——
        self.start()
        with_axes = self.play(Create(axes), run_time=1.0)
        self.play(FadeIn(surf), run_time=2.2)
        self.pad("b01")

        # —— b02：一个点 ——
        self.start()
        point = Dot3D(axes.c2p(px, py, z), radius=0.105, color=self.YELLOW)
        drop = Arrow3D(axes.c2p(px, py, z), axes.c2p(px, py, z - 1.6),
                       color=self.MUTED, thickness=0.006, base_radius=0.010)
        self.log("tick")
        self.play(FadeIn(point), Create(drop), run_time=1.2)
        self.pad("b02")

        # —— b03：梯度（水平方向） ——
        self.start()
        g_arrow = Arrow3D(axes.c2p(px, py, z),
                          axes.c2p(px + gdir[0] * 1.05, py + gdir[1] * 1.05, z),
                          color=self.CYAN, thickness=0.012, base_radius=0.022)
        g_lab = MathTex(r"\nabla f=(2,\,-1)", font_size=42, color=self.CYAN)
        g_lab.to_corner(UP + RIGHT, buff=0.7)
        self.add_fixed_in_frame_mobjects(g_lab)
        self.log("whoosh")
        self.play(Create(g_arrow), FadeIn(g_lab), run_time=1.4)
        self.pad("b03")

        # —— b04：沿曲面的最陡上升 ——
        self.start()
        ex, ey = px + gdir[0] * 0.85, py + gdir[1] * 0.85
        up_arrow = Arrow3D(axes.c2p(px, py, z), axes.c2p(ex, ey, self.f(ex, ey)),
                           color=self.YELLOW, thickness=0.012, base_radius=0.022)
        note = Text("梯度 = 上升最快的方向", font="KaiTi", font_size=32, color=self.MUTED)
        note.to_corner(DOWN + LEFT, buff=0.7)
        self.add_fixed_in_frame_mobjects(note)
        self.log("whoosh")
        self.play(Create(up_arrow), run_time=1.2)
        self.play(FadeIn(note), run_time=0.6)
        self.pad("b04")
        self.wait(1.3)
