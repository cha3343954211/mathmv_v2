"""为每部成片生成装配配置（配音落点、BGM 静音窗、母带参数）。

用法: python build/make_film_configs.py
产物: build/films/ep03.json, build/films/ep04.json
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILMS = ROOT / "build" / "films"


def main():
    FILMS.mkdir(parents=True, exist_ok=True)

    # ---- EP.03 动画直觉流：配音驱动 ----
    t3 = json.loads((ROOT / "build" / "timing_ep03.json").read_text(encoding="utf-8"))
    ep03 = {
        "video": "media/videos/ep03_wave/1080p30/Ep03Wave.mp4",
        "out": "out/ep03_wave.mp4",
        "mix_wav": "build/mix_ep03.wav",
        "voice": [{"file": b["file"], "at": b["speech_at"]} for b in t3["beats"]],
        "bgm_gain": 0.10,
        "bgm_silence": [],
        "target_lufs": -14.5,
        "limiter": 0.85,
        "fade_in": 0.35,
        "fade_out": 0.60,
    }
    (FILMS / "ep03.json").write_text(json.dumps(ep03, ensure_ascii=False, indent=2),
                                     encoding="utf-8")

    # ---- EP.04 参数剧场：拟音驱动 ----
    ev = json.loads((ROOT / "build" / "ep04_events.json").read_text(encoding="utf-8"))["events"]
    s = next((e["t"] for e in ev if e["kind"] == "silent_start"), None)
    f = next((e["t"] for e in ev if e["kind"] == "silent_end"), None)
    ep04 = {
        "video": "media/videos/ep04_parameter/1080p30/Ep04Parameter.mp4",
        "out": "out/ep04_parameter.mp4",
        "mix_wav": "build/mix_ep04.wav",
        "voice": [],
        "events": "build/ep04_events.json",
        "bgm_gain": 0.15,
        "bgm_silence": [[max(0.0, s - 0.2), f + 0.4]] if (s is not None and f is not None) else [],
        "target_lufs": -14.5,
        "limiter": 0.85,
        "fade_in": 0.40,
        "fade_out": 0.60,
    }
    (FILMS / "ep04.json").write_text(json.dumps(ep04, ensure_ascii=False, indent=2),
                                     encoding="utf-8")
    # ---- EP.05 分屏对照 ----
    t5 = json.loads((ROOT / "build" / "timing_ep05.json").read_text(encoding="utf-8"))
    ep05 = {
        "video": "media/videos/ep05_split/1080p30/Ep05Split.mp4",
        "out": "out/ep05_split.mp4",
        "mix_wav": "build/mix_ep05.wav",
        "voice": [{"file": b["file"], "at": b["speech_at"]} for b in t5["beats"]],
        "bgm_gain": 0.10, "bgm_silence": [], "target_lufs": -14.5, "limiter": 0.85,
        "fade_in": 0.35, "fade_out": 0.55,
    }
    (FILMS / "ep05.json").write_text(json.dumps(ep05, ensure_ascii=False, indent=2),
                                     encoding="utf-8")

    # ---- EP.06 白板动画（白底：不做黑场淡入淡出）----
    t6 = json.loads((ROOT / "build" / "timing_ep06.json").read_text(encoding="utf-8"))
    ep06 = {
        "video": "media/videos/ep06_whiteboard/1080p30/Ep06Whiteboard.mp4",
        "out": "out/ep06_whiteboard.mp4",
        "mix_wav": "build/mix_ep06.wav",
        "voice": [{"file": b["file"], "at": b["speech_at"]} for b in t6["beats"]],
        "bgm_gain": 0.12, "bgm_silence": [], "target_lufs": -14.5, "limiter": 0.85,
        "fade_in": 0.0, "fade_out": 0.0,
    }
    (FILMS / "ep06.json").write_text(json.dumps(ep06, ensure_ascii=False, indent=2),
                                     encoding="utf-8")

    print("ep03:", len(ep03["voice"]), "| ep04 silence:", ep04["bgm_silence"],
          "| ep05:", len(ep05["voice"]), "| ep06:", len(ep06["voice"]))


if __name__ == "__main__":
    main()
