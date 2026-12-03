"""通用场景基类：按 timing JSON 的拍点推进，保证动画不会跑在配音前面。"""
from __future__ import annotations

import json
from contextlib import contextmanager
from pathlib import Path

from manim import Scene

ROOT = Path(__file__).resolve().parents[1]


class TimedScene(Scene):
    TIMING = "build/timing_ep03.json"
    BG = "#121417"

    # 语义色（动画直觉流）
    INK = "#ECEFF4"
    MUTED = "#8892B0"
    BLUE = "#3B82F6"
    ORANGE = "#F97316"
    YELLOW = "#FBBF24"
    GREEN = "#10B981"

    def setup(self):
        super().setup()
        self.camera.background_color = self.BG
        data = json.loads((ROOT / self.TIMING).read_text(encoding="utf-8"))
        self.timing = data
        self.beats = {b["id"]: b for b in data["beats"]}
        self.preroll = data["preroll"]
        self.total = data["total"]
        self._late: list[str] = []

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
            self._late.append(f"{bid} +{-left:.2f}s")

    def tear_down(self):
        super().tear_down()
        if self._late:
            print("[timing] late:", ", ".join(self._late))
