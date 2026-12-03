"""EP.16《运镜字典》— 八种镜头运动，同一个画面。

同一个抛物线、同一个点，只换摄影机怎么走。字幕在后期烧录，钉死在屏幕上，
保证镜头怎么动，字都不动。
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Axes, Dot, FadeIn, FadeOut, MathTex, MovingCameraScene,
    Text, ValueTracker, VGroup, always_redraw, config, linear, smooth,
)

ROOT = Path(__file__).resolve().parents[1]
EVENTS = ROOT / "build" / "ep16_events.json"


class Ep16Camera(MovingCameraScene):
    BG = "#0D1017"
    INK = "#E9EEF6"
    MUTED = "#6F7B8C"
    CYAN = "#56CCF2"
    YELLOW = "#F2C94C"
    RED = "#EB5757"

    def setup(self):
        super().setup()
        self.camera.background_color = self.BG
        self.events = []
        self.cam = self.camera.frame
        self.W0 = config.frame_width

    def tear_down(self):
        super().tear_down()
        EVENTS.write_text(json.dumps({"events": self.events}, ensure_ascii=False, indent=2),
                          encoding="utf-8")

    def log(self, kind):
        self.events.append({"kind": kind, "t": round(float(self.renderer.time), 3)})

    def shot(self, sid):
        self.events.append({"kind": "shot_start", "id": sid,
                            "t": round(float(self.renderer.time), 3)})

    def shot_end(self):
        self.events.append({"kind": "shot_end",
                            "t": round(float(self.renderer.time), 3)})

    def zoom(self, w):
        self.cam.scale_to_fit_width(w)

    def world(self):
        axes = Axes(x_range=[-2.6, 2.6, 1], y_range=[-1.2, 5.2, 1],
                    x_length=6.4, y_length=5.6,
                    axis_config={"color": self.MUTED, "stroke_width": 1.6,
                                 "include_ticks": False, "include_numbers": False})
        curve = axes.plot(lambda x: x * x, x_range=[-2.35, 2.35], color=self.CYAN,
                          stroke_width=4)
        px = 1.15
        py = px * px
        point = Dot(axes.c2p(px, py), radius=0.075, color=self.YELLOW)
        tangent = axes.plot(lambda x: 2 * px * (x - px) + py, x_range=[0.15, 2.2],
                            color=self.YELLOW, stroke_width=3, stroke_opacity=0.9)
        lab = MathTex("y=x^2", font_size=34, color=self.CYAN).move_to(axes.c2p(-1.9, 3.5))
        self.axes, self.point, self.label = axes, point, lab
        return VGroup(axes, curve, tangent, point, lab)

    def construct(self):
        self.wait(0.35)
        self.log("whoosh")
        self.play(FadeIn(self.world()), run_time=1.2)
        self.wait(0.5)

        # 01 推
        self.shot("01")
        self.log("whoosh")
        self.play(self.cam.animate.scale_to_fit_width(5.4)
                  .move_to(self.point.get_center() + UP * 0.2), run_time=2.6, rate_func=smooth)
        self.wait(0.7)
        self.shot_end()

        # 02 拉
        self.shot("02")
        self.log("whoosh")
        self.play(self.cam.animate.scale_to_fit_width(self.W0).move_to([0, 1.1, 0]),
                  run_time=2.4, rate_func=smooth)
        self.wait(0.6)
        self.shot_end()

        # 03 摇
        self.shot("03")
        self.zoom(self.W0 * 0.75)
        self.cam.move_to([-3.6, 1.1, 0])
        self.log("whoosh")
        self.play(self.cam.animate.move_to([3.6, 1.1, 0]), run_time=2.6, rate_func=linear)
        self.wait(0.5)
        self.shot_end()

        # 04 移
        self.shot("04")
        self.zoom(self.W0 * 0.70)
        self.cam.move_to([0, -1.6, 0])
        self.log("whoosh")
        self.play(self.cam.animate.move_to([0, 2.6, 0]), run_time=2.4, rate_func=smooth)
        self.wait(0.5)
        self.shot_end()

        # 05 跟
        self.shot("05")
        self.zoom(self.W0 * 0.55)
        path = self.axes.plot(lambda x: x * x, x_range=[-2.05, 2.05], color=self.CYAN)
        alpha = ValueTracker(0)
        follower = always_redraw(
            lambda: Dot(path.point_from_proportion(alpha.get_value()), radius=0.095,
                        color=self.RED))
        self.add(follower)
        self.cam.move_to(follower.get_center() + np.array([0, 0.4, 0]))
        self.cam.add_updater(lambda f: f.move_to(follower.get_center() + np.array([0, 0.4, 0])))
        self.log("whoosh")
        self.play(alpha.animate.set_value(1), run_time=3.0, rate_func=linear)
        self.cam.clear_updaters()
        self.play(FadeOut(follower), run_time=0.3)
        self.shot_end()

        # 06 冲击变焦
        self.shot("06")
        self.log("whoosh")
        self.play(self.cam.animate.scale_to_fit_width(2.6).move_to(self.point.get_center()),
                  run_time=0.45, rate_func=lambda t: t ** 0.5)
        self.wait(0.9)
        self.shot_end()

        # 07 焦点切换
        self.shot("07")
        self.zoom(self.W0 * 0.62)
        self.cam.move_to([0, 1.4, 0])
        a = Text("先看这个点", font="KaiTi", font_size=34, color=self.YELLOW)
        a.move_to(self.axes.c2p(1.15, 2.7))
        self.add(a)
        self.play(FadeIn(a), run_time=0.4)
        self.wait(0.7)
        self.log("tick")
        self.play(a.animate.set_opacity(0.18), self.label.animate.scale(1.12), run_time=0.9)
        self.wait(0.8)
        self.play(FadeOut(a), run_time=0.35)
        self.shot_end()

        # 08 视差
        self.shot("08")
        self.zoom(self.W0 * 0.80)
        self.cam.move_to([-2.4, 1.2, 0])
        back = self.axes.copy().set_opacity(0.22)
        self.add(back)
        self.log("whoosh")
        self.play(back.animate.shift(RIGHT * 1.4), run_time=2.2, rate_func=smooth)
        self.play(self.cam.animate.move_to([2.6, 1.2, 0]),
                  self.axes.animate.shift(LEFT * 0.7), run_time=2.2, rate_func=smooth)
        self.wait(0.6)
        self.play(FadeOut(back), run_time=0.35)
        self.shot_end()

        self.play(self.cam.animate.scale_to_fit_width(self.W0).move_to([0, 0, 0]),
                  run_time=1.0)
        end = Text("运镜不是装饰，是引导注意力", font="KaiTi", font_size=40, color=self.INK)
        end.move_to([0, -3.1, 0])
        self.play(FadeIn(end), run_time=0.7)
        self.wait(1.6)
