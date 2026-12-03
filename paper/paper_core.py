"""切拼流 · 样式内核（Proof by Rearrangement）

不写公式，只搬动：每一块都是刚体，变换本身就是论证。
本文件提供纸面主题、刚体拼贴的几何、以及拟音事件记录。
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, ORIGIN, PI, FadeIn, FadeOut, MovingCameraScene,
    Sector, Text, VGroup, smooth,
)

ROOT = Path(__file__).resolve().parents[1]
EVENTS_PATH = ROOT / "build" / "ep02_events.json"


class Paper(MovingCameraScene):
    """纸面场景基类：暖白纸、墨线、两块交替色板。"""

    BG = "#F3EEE4"        # 暖白纸面
    INK = "#26221E"       # 墨线：轮廓与标注
    MUTED = "#8A8073"     # 铅笔灰：辅助与计数
    BLUE = "#2D5A7B"      # 纸片 A（墨青）
    RUST = "#CC5A36"      # 纸片 B（赭红）
    ACCENT = "#B53826"    # 结论朱红
    FILL_A = 0.24
    FILL_B = 0.28
    STROKE = 1.8
    FONT = "KaiTi"

    def setup(self):
        super().setup()
        self.camera.background_color = self.BG
        self.events: list[dict] = []

    def tear_down(self):
        super().tear_down()
        EVENTS_PATH.parent.mkdir(parents=True, exist_ok=True)
        EVENTS_PATH.write_text(
            json.dumps({"events": self.events}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def log(self, kind: str, note: str = ""):
        self.events.append({"kind": kind, "t": round(float(self.renderer.time), 3), "note": note})

    # —— 文字 ——
    def cn(self, s: str, size: int = 26, color: str | None = None) -> Text:
        return Text(s, font=self.FONT, font_size=size, color=color or self.INK)

    # —— 刚体纸片：扇形 ——
    def sector(self, center, radius, angle, start, color, filled=True):
        return Sector(
            radius=radius, angle=angle, start_angle=start, arc_center=center,
            fill_color=color, fill_opacity=(self.FILL_A if filled else 0.0),
            stroke_color=self.INK, stroke_width=self.STROKE,
        )

    def circle_pieces(self, n: int, center, radius: float) -> VGroup:
        theta = 2 * PI / n
        return VGroup(*[
            self.sector(center, radius, theta, i * theta,
                        self.BLUE if i % 2 == 0 else self.RUST)
            for i in range(n)
        ])

    def comb_pieces(self, n: int, center_x: float, radius: float, center_y: float = 0.0) -> VGroup:
        """把 n 个扇形还原成锯齿梳：偶数块顶点在下、奇数块顶点在上，严格无缝。

        w = 2R·sin(θ/2) 为弦长；偶数块顶点落在 y0，奇数块顶点落在 y0+H。
        """
        theta = 2 * PI / n
        half = theta / 2
        chord = 2 * radius * np.sin(half)
        height = radius * np.cos(half)
        width = (n / 2) * chord
        x0 = center_x - width / 2
        y0 = center_y - height / 2

        pieces = []
        for i in range(n):
            if i % 2 == 0:
                apex = np.array([x0 + (i / 2) * chord, y0, 0.0])
                start = PI / 2 - half
                color = self.BLUE
            else:
                apex = np.array([x0 + ((i - 1) / 2) * chord + chord / 2, y0 + height, 0.0])
                start = -PI / 2 - half
                color = self.RUST
            pieces.append(self.sector(apex, radius, theta, start, color))
        return VGroup(*pieces), width, height
