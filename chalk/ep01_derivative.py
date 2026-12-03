"""EP.01《为什么导数就是切线斜率》— 粉笔推演样式样片。

一块黑板，一条逻辑线，一次放大。
时间轴由 build/timing.json 驱动（配音物理时长已锁死），本文件只负责“画什么、怎么动”。
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, Axes, Create, Dot, FadeIn, FadeOut,
    DecimalNumber, Line, MathTex, Transform, VGroup, Write, ValueTracker, smooth, Text,
    DashedLine, there_and_back,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chalk_core import Chalk


class Ep01Derivative(Chalk):
    # ---------------------------------------------------------------- board
    def build_board(self):
        self.ax = Axes(
            x_range=[0, 3.4, 1], y_range=[0, 10, 2],
            x_length=4.05, y_length=3.75,
            axis_config={
                "color": self.MUTED, "stroke_width": 2.2, "tip_length": 0.16,
                "include_ticks": True, "tick_size": 0.05,
            },
        ).move_to([-4.10, -0.32, 0])

        self.curve = self.ax.plot(lambda x: x * x, x_range=[0, 3.12, 0.005],
                                  color=self.INK, stroke_width=4.2)
        # 深放大用的细节层：局部加密采样，避免 20 倍变焦后贝塞尔接缝显形
        self.detail = self.ax.plot(lambda x: x * x, x_range=[0.50, 1.50, 0.0002],
                                   color=self.INK, stroke_width=4.2)
        self.detail.set_stroke(opacity=0.0)
        self.p_pt = self.ax.c2p(1, 1)

        self.x_lab = MathTex("x", font_size=24, color=self.MUTED)
        self.x_lab.next_to(self.ax.x_axis.get_end(), RIGHT, buff=0.10)
        self.y_lab = MathTex("f(x)", font_size=24, color=self.MUTED)
        self.y_lab.next_to(self.ax.y_axis.get_end(), UP, buff=0.10)

        self.p_dot = Dot(self.p_pt, radius=0.058, color=self.INK)
        self.p_lab = MathTex("P", font_size=30, color=self.INK)
        self.p_lab.next_to(self.p_dot, LEFT, buff=0.16)

        self.xq = ValueTracker(2.80)

        def q_point():
            x = self.xq.get_value()
            return self.ax.c2p(x, x * x)

        self.q_dot = Dot(q_point(), radius=0.058, color=self.SECOND)
        self.q_dot.add_updater(lambda m: m.move_to(q_point()))
        self.q_lab = MathTex("Q", font_size=30, color=self.SECOND)
        self.q_lab.add_updater(
            lambda m: m.move_to(q_point() + RIGHT * 0.24 + UP * 0.05))

        p0, q0 = self.p_pt, q_point()
        d0 = q0 - p0
        self.secant = Line(p0 - d0 * 0.10, q0 + d0 * 0.12,
                           color=self.SECOND, stroke_width=3.0)

        def follow_chord(m):
            p, q = self.p_pt, q_point()
            d = q - p
            if np.linalg.norm(d) < 1e-3:      # 两点几乎重合：退化为极短线段，避免零长度
                d = np.array([1e-3, 1e-3, 0.0])
            m.put_start_and_end_on(p - d * 0.10, q + d * 0.12)

        self.follow_chord = follow_chord
        self.footer = Text("EP.01 · 导数", font=self.FONT, font_size=17,
                           color=self.MUTED)

    # ---------------------------------------------------------------- act 1
    def act1_question(self):
        with self.beat("b01"):
            self.play(FadeIn(self.ax), FadeIn(self.x_lab), FadeIn(self.y_lab), run_time=0.8)
            self.chalk(self.curve, rt=1.9)
            self.play(FadeIn(self.p_dot), FadeIn(self.p_lab), run_time=0.5)
            self.f_lab = MathTex("y", "=", "x^2", font_size=28, color=self.MUTED)
            self.f_lab.move_to(self.ax.c2p(2.70, 10.7))
            self.play(FadeIn(self.f_lab), run_time=0.5)
            self.footer.to_corner(LEFT + DOWN, buff=0.32).set_opacity(0.55)
            self.play(FadeIn(self.footer), run_time=0.5)

        with self.beat("b02"):
            self.add(self.q_dot, self.q_lab)
            self.play(FadeIn(self.q_dot), FadeIn(self.q_lab), run_time=0.45)
            self.play(Create(self.secant), run_time=0.8)
            x = self.xq.get_value()
            leg_x = Line(self.ax.c2p(1, 1), self.ax.c2p(x, 1), color=self.MUTED,
                         stroke_width=2.0, stroke_opacity=0.9)
            leg_y = Line(self.ax.c2p(x, 1), self.ax.c2p(x, x * x), color=self.MUTED,
                         stroke_width=2.0, stroke_opacity=0.9)
            dx_lab = MathTex(r"\Delta x", font_size=26, color=self.MUTED)
            dx_lab.next_to(leg_x, DOWN, buff=0.10)
            dy_lab = MathTex(r"\Delta y", font_size=26, color=self.MUTED)
            dy_lab.next_to(leg_y, RIGHT, buff=0.10)
            self.play(Create(leg_x), Create(leg_y), run_time=0.6)
            self.play(FadeIn(dx_lab), FadeIn(dy_lab), run_time=0.35)
            self.legs = VGroup(leg_x, leg_y, dx_lab, dy_lab)

            self.k_lab = MathTex("k", "=", font_size=44, color=self.INK)
            self.k_lab.move_to([-1.30, 2.42, 0], aligned_edge=LEFT)
            self.k_num = DecimalNumber(3.80, num_decimal_places=2, font_size=40,
                                       color=self.NOW)
            self.k_num.next_to(self.k_lab, RIGHT, buff=0.14)
            self.k_num.add_updater(lambda m: m.set_value(self.xq.get_value() + 1.0))
            self.play(FadeIn(self.k_lab), FadeIn(self.k_num), run_time=0.5)
            self.secant.add_updater(self.follow_chord)

        with self.beat("b03"):
            self.play(FadeOut(self.legs), run_time=0.5)
            ghosts = VGroup()
            for xg in (2.30, 1.75, 1.42):
                p, q = self.p_pt, self.ax.c2p(xg, xg * xg)
                d = q - p
                ghosts.add(Line(p - d * 0.10, q + d * 0.12, color=self.SECOND,
                                stroke_width=2.0, stroke_opacity=0.16))
            self.play(FadeIn(ghosts), run_time=0.5)
            self.play(self.xq.animate.set_value(1.25), run_time=3.0, rate_func=smooth)
            self.play(FadeOut(ghosts), run_time=0.4)

        with self.beat("b04"):
            self.play(self.xq.animate.set_value(1.02), run_time=1.5, rate_func=smooth)
            zero = MathTex(r"\frac{0}{0}", font_size=56, color=self.ALERT)
            zero.move_to([-0.55, 2.42, 0])
            self.k_num.clear_updaters()
            self.play(FadeOut(self.k_num), run_time=0.25)
            self.play(Write(zero), run_time=0.7)
            self.play(self.k_lab.animate.set_color(self.ALERT), run_time=0.35)
            self.play(zero.animate.scale(1.05), run_time=0.3)
            self.play(zero.animate.scale(1 / 1.05), run_time=0.3)
            self.zero = zero

    # ---------------------------------------------------------------- act 2
    def act2_symbols(self):
        with self.beat("b05"):
            self.play(FadeOut(self.k_lab), FadeOut(self.zero), run_time=0.5)
            self.play(self.ax.animate.set_opacity(0.30),
                      self.curve.animate.set_stroke(opacity=0.40), run_time=0.7)
            self.play(self.xq.animate.set_value(2.00), run_time=1.4, rate_func=smooth)

            h_line = Line(self.ax.c2p(1, 0), self.ax.c2p(2, 0), color=self.NOW, stroke_width=3.2)
            h_tick_l = Line(self.ax.c2p(1, -0.22), self.ax.c2p(1, 0.22), color=self.NOW, stroke_width=2.2)
            h_tick_r = Line(self.ax.c2p(2, -0.22), self.ax.c2p(2, 0.22), color=self.NOW, stroke_width=2.2)
            self.h_lab = MathTex("h", font_size=28, color=self.NOW)
            self.h_lab.next_to(h_line, DOWN, buff=0.38)
            self.h_group = VGroup(h_line, h_tick_l, h_tick_r, self.h_lab)
            self.play(Create(h_line), Create(h_tick_l), Create(h_tick_r), run_time=0.6)
            self.play(Write(self.h_lab), run_time=0.4)

            self.m1 = MathTex("k", "=", r"\frac{f(x+h)-f(x)}{h}", font_size=38, color=self.INK)
            self.m1.move_to([-1.30, 2.30, 0], aligned_edge=LEFT)
            self.play(Write(self.m1), run_time=1.1)
            self.set_now(self.m1)

        with self.beat("b06"):
            self.m2 = MathTex("=", r"\frac{(x+h)^2-x^2}{h}", font_size=38, color=self.INK)
            self.place_below(self.m2, self.m1)
            self.play(Write(self.m2), run_time=1.0)
            self.set_now(self.m2)
            self.m3 = MathTex("=", r"\frac{2xh+h^2}{h}", font_size=38, color=self.INK)
            self.place_below(self.m3, self.m2)
            self.play(Write(self.m3), run_time=1.0)
            self.set_now(self.m3)

        with self.beat("b07"):
            self.m4 = MathTex("=", r"\frac{h(2x+h)}{h}", font_size=38, color=self.INK)
            self.place_below(self.m4, self.m3)
            self.play(Write(self.m4), run_time=1.1)
            self.set_now(self.m4)
            self.note = MathTex("h", r"\neq", "0", font_size=30, color=self.ALERT)
            self.note.next_to(self.m4, RIGHT, buff=0.35)
            self.play(Write(self.note), run_time=0.6)
            self.play(self.note.animate.set_opacity(0.85), run_time=0.3)

        with self.beat("b08"):
            self.m5 = MathTex("=", "2x", "+", "h", font_size=40, color=self.INK)
            self.place_below(self.m5, self.m4)
            self.play(Write(self.m5), run_time=0.9)
            self.play(self.m5.animate.set_color(self.NOW), run_time=0.5)
            self.wait(0.6)   # 笔停、声停：把结论按在板上，等下一条线

    # ---------------------------------------------------------------- act 3
    def act3_zoom(self):
        with self.beat("b09"):
            self.play(self.xq.animate.set_value(1.01), run_time=1.1, rate_func=smooth)
            self.secant.clear_updaters()
            self.q_dot.clear_updaters()
            self.q_lab.clear_updaters()
            self.wait(1.2)

        with self.beat("b10"):
            chain = VGroup(self.m1, self.m2, self.m3, self.m4, self.note, self.m5)
            self.play(
                self.curve.animate.set_stroke(opacity=1.0),
                chain.animate.set_opacity(0.10),
                self.ax.animate.set_opacity(0.0),
                self.h_group.animate.set_opacity(0.0),
                FadeOut(self.f_lab),
                self.p_dot.animate.scale(0.30),
                FadeOut(self.x_lab), FadeOut(self.y_lab),
                FadeOut(self.q_lab), FadeOut(self.secant),
                FadeOut(self.p_lab),
                run_time=0.7,
            )
            self.remove(self.q_dot)
            self.add(self.detail)
            self.camera.frame.save_state()
            self.play(
                self.camera.frame.animate.set(width=0.85).move_to(self.p_pt),
                run_time=2.8, rate_func=smooth,
            )
            # 换细节层：几何位置完全重合，观众看不到切换
            self.curve.set_stroke(opacity=0.0)
            self.detail.set_stroke(opacity=1.0)
            self.tangent = Line(
                self.ax.c2p(0.52, 2 * 0.52 - 1), self.ax.c2p(1.48, 2 * 1.48 - 1),
                color=self.NOW, stroke_width=2.6, stroke_opacity=0.95,
            )
            self.play(Create(self.tangent), run_time=0.9)
            self.zoom_lab = self.place_in_zoom(self.slope_label("2x", self.NOW, 30, 34),
                                               -0.30, 0.30)
            self.play(FadeIn(self.zoom_lab), run_time=0.5)

        with self.beat("b11"):
            lab2 = self.place_in_zoom(self.slope_label("2", self.INK, 30, 34), -0.30, 0.30)
            self.play(FadeOut(self.zoom_lab), FadeIn(lab2), run_time=0.5)
            self.play(self.p_dot.animate.scale(1.22), run_time=0.9, rate_func=there_and_back)
            self.lab2 = lab2

    # ---------------------------------------------------------------- act 4
    def act4_close(self):
        with self.beat("b12"):
            chain = VGroup(self.m1, self.m2, self.m3, self.m4, self.note, self.m5)
            self.play(FadeOut(self.lab2), FadeOut(self.tangent), run_time=0.4)
            self.play(self.camera.frame.animate.restore(), run_time=2.6, rate_func=smooth)
            self.ax.set_opacity(0.30)
            self.curve.set_stroke(opacity=1.0)
            self.detail.set_stroke(opacity=0.0)
            self.p_dot.scale(1 / 0.30)
            self.play(FadeOut(chain), run_time=0.5)
            self.play(FadeIn(self.x_lab), FadeIn(self.y_lab), run_time=0.5)

            concl = MathTex("f'(x)", "=", "2x", font_size=50, color=self.INK)
            concl.move_to([2.80, 0.55, 0])
            self.play(Write(concl), run_time=1.0)
            line = self.txt("不是除以零，而是无限逼近。", size=27, color=self.NOW)
            line.move_to([2.80, -0.60, 0])
            self.play(Write(line), run_time=0.9)
            self.concl, self.c_line = concl, line

        with self.beat("b13"):
            p = self.p_pt
            q0 = self.ax.c2p(2.80, 2.80 ** 2)
            d = q0 - p
            ghost = Line(p - d * 0.10, q0 + d * 0.12, color=self.SECOND,
                         stroke_width=2.4, stroke_opacity=0.32)
            tgt = Line(self.ax.c2p(0.55, 2 * 0.55 - 1), self.ax.c2p(2.45, 2 * 2.45 - 1),
                       color=self.SECOND, stroke_width=2.4, stroke_opacity=0.55)
            self.play(FadeIn(ghost), run_time=0.5)
            self.play(Transform(ghost, tgt), run_time=1.6, rate_func=smooth)
            self.play(FadeIn(self.p_lab), run_time=0.4)

    # ---------------------------------------------------------------- utils
    def slope_label(self, expr: str, color, size_w: int = 25, size_m: int = 30):
        """中文不进 LaTeX：文字与公式分开成组，避免 TeX 编译崩溃。"""
        word = self.txt("斜率", size=size_w, color=color)
        math = MathTex("=" + expr, font_size=size_m, color=color)
        return VGroup(word, math).arrange(RIGHT, buff=0.10, aligned_edge=DOWN)

    def place_in_zoom(self, label, rel_x: float, rel_y: float):
        """把标注钉在“当前画面”的相对位置：先按机位缩放归一，再落到相对坐标。"""
        from manim import config
        f = self.camera.frame
        s = f.width / config.frame_width
        label.scale(s)
        h = f.width * config.frame_height / config.frame_width
        c = f.get_center()
        label.move_to([c[0] + rel_x * f.width, c[1] + rel_y * h, 0])
        return label

    def set_now(self, line):
        """当前这一步高亮，上一步退回陈述白 —— 一屏只有一个线索色。"""
        prev = getattr(self, "_now_line", None)
        if prev is not None and prev is not line:
            self.play(prev.animate.set_color(self.INK), run_time=0.3)
        self._now_line = line
        self.play(line.animate.set_color(self.NOW), run_time=0.3)

    def place_below(self, new, ref, buff=0.30):
        new.next_to(ref, DOWN, buff=buff)
        new.shift(RIGHT * (ref[0].get_left()[0] - new[0].get_left()[0]))
        return new

    def construct(self):
        self.wait(self.preroll)
        self.build_board()
        self.act1_question()
        self.act2_symbols()
        self.act3_zoom()
        self.act4_close()
        self.wait(self.timing["post"])
