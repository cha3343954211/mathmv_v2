"""粉笔推演 Chalk-Derivation · 样式内核

一块黑板 = 一个命题；一支粉笔 = 一条逻辑线。
本文件把「样式规范」落成可复用的 Manim 基类：色板、笔迹、拍点计时、静音纪律。
"""
from __future__ import annotations

import json
from contextlib import contextmanager
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, Create, Dot, MovingCameraScene,
    Text, ValueTracker, smooth,
)

ROOT = Path(__file__).resolve().parents[1]
TIMING_PATH = ROOT / "build" / "timing.json"


class Chalk(MovingCameraScene):
    """黑板场景基类：颜色即语义，笔迹即时间。"""

    # —— 画布与三色纪律（语义色，不做装饰）——
    BG = "#1A2A22"        # 哑光深墨绿板面
    INK = "#F0F4F1"       # 粉笔白：陈述与推导
    MUTED = "#9BA8A0"     # 粉笔灰：坐标、辅助、页脚
    NOW = "#E8DE82"       # 柠檬粉笔黄：当前这一步 / 结论
    SECOND = "#7BDCB5"    # 粉笔湖绿：第二对象（割线）
    ALERT = "#FF8B94"     # 粉笔朱红：矛盾与限制条件
    FONT = "KaiTi"        # 板书楷体

    # —— 节奏纪律（秒）——
    PAUSE_MIN, PAUSE_MAX = 0.9, 1.6   # 一次书写后的认知停顿区间
    SILENCE = 1.2                     # 顿悟前真静音

    def setup(self):
        super().setup()
        self.camera.background_color = self.BG
        t = json.loads(TIMING_PATH.read_text(encoding="utf-8"))
        self.timing = t
        self.beats = {b["id"]: b for b in t["beats"]}
        self.preroll = t["preroll"]
        self._overruns: list[str] = []

    # —— 计时：每一拍 = 配音物理时长 + 认知留白 ——
    @contextmanager
    def beat(self, bid: str):
        b = self.beats[bid]
        t0 = self.renderer.time
        yield b
        used = self.renderer.time - t0
        left = b["dur"] - used
        if left > 0.02:
            self.wait(left)
        elif left < -0.05:
            self._overruns.append(f"{bid} +{-left:.2f}s")

    def tear_down(self):
        super().tear_down()
        if self._overruns:
            print("[timing] overrun:", ", ".join(self._overruns))

    # —— 笔迹 ——
    def txt(self, s: str, size: int = 36, color: str | None = None, **kw) -> Text:
        return Text(s, font=self.FONT, font_size=size, color=color or self.INK, **kw)

    def chalk(self, mob, rt: float = 1.2, tip: bool = True, tip_color: str | None = None):
        """沿路径书写，笔尖挂一颗粉笔灰亮点。"""
        if not tip:
            self.play(Create(mob, run_time=rt))
            return
        tr = ValueTracker(0.001)
        dot = Dot(radius=0.045, color=tip_color or self.INK, fill_opacity=0.85)

        def follow(m):
            a = float(np.clip(tr.get_value(), 0.001, 0.999))
            m.move_to(mob.point_from_proportion(a))

        dot.add_updater(follow)
        self.add(dot)
        self.play(
            tr.animate.set_value(1.0),
            Create(mob, run_time=rt),
            run_time=rt,
            rate_func=smooth,
        )
        dot.clear_updaters()
        self.remove(dot)

    def dim(self, *mobs, opacity: float = 0.32, rt: float = 0.8):
        self.play(*[m.animate.set_opacity(opacity) for m in mobs], run_time=rt)

    def hold(self, t: float):
        self.wait(t)
