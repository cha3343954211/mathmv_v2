"""装配成片：配音时间轴 + 环境 BGM（含顿悟静音）+ 黑板纹理 + -14 LUFS 母带。

用法: python build/assemble.py [--video PATH]
"""
from __future__ import annotations

import argparse
import io
import os
import json
import subprocess
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
BGM = Path(os.environ.get("MATHMV_BGM", ROOT / "assets" / "bgm" / "ambient_piano.wav"))


def bgm_bed(n: int):
    """BGM 铺底。未提供 BGM 时返回静音，保证没有外部素材也能出片。

    用环境变量 MATHMV_BGM 指向任意 wav/mp3；未设置时尝试 assets/bgm/ambient_piano.wav。
    """
    if not BGM.exists():
        return np.zeros((n, 2), dtype=np.float32), False
    clip = decode(BGM)
    reps = int(np.ceil(n / len(clip))) + 1
    return np.tile(clip, (reps, 1))[:n], True

def decode(path: Path) -> np.ndarray:
    """任意音频 → 48k 立体声 float32 (n, 2)。"""
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(SR), "-ac", "2",
         "-f", "wav", "-"], capture_output=True, check=True).stdout
    with wave.open(io.BytesIO(raw), "rb") as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    return data.reshape(-1, 2).astype(np.float32) / 32768.0


def place(track: np.ndarray, clip: np.ndarray, at: float, gain: float = 1.0):
    i = int(at * SR)
    if i >= len(track):
        return
    n = min(len(clip), len(track) - i)
    track[i:i + n] += clip[:n] * gain


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", default="media/videos/ep01_derivative/1080p30/Ep01Derivative.mp4")
    ap.add_argument("--out", default="out/ep01_demo.mp4")
    args = ap.parse_args()

    timing = json.loads((ROOT / "build" / "timing.json").read_text(encoding="utf-8"))
    total = timing["total"]
    n = int(total * SR) + SR // 2
    vo = np.zeros((n, 2), dtype=np.float32)

    for b in timing["beats"]:
        clip = decode(ROOT / b["file"])
        place(vo, clip, b["speech_at"])

    # —— BGM：极轻衬底；顿悟段（h→0 之前到放大完成）整段撤掉，只留人声与静默 ——
    bgm, has_bgm = bgm_bed(n)

    t = np.arange(n) / SR
    b8 = next(b for b in timing["beats"] if b["id"] == "b08")
    b9 = next(b for b in timing["beats"] if b["id"] == "b09")
    b11 = next(b for b in timing["beats"] if b["id"] == "b11")
    duck_from = b8["start"] + timing["lead"] + b8["vo"] - 0.15
    duck_to = b11["start"] + b11["dur"] - 0.6

    env = np.full(n, 0.085, dtype=np.float32)          # ≈ -21 dB 衬底
    env *= np.clip((t - 0.0) / 2.0, 0, 1)              # 淡入
    env *= np.clip((total - t) / 2.0, 0, 1)            # 淡出
    ramp = 0.6
    dip = np.clip((t - duck_from) / ramp, 0, 1) * np.clip((duck_to - t) / ramp, 0, 1)
    env *= (1.0 - 0.985 * dip)

    mix = vo + bgm * env[:, None]
    peak = float(np.max(np.abs(mix))) or 1.0
    if peak > 0.98:
        mix *= 0.98 / peak

    mix_path = ROOT / "build" / "mix.wav"
    with wave.open(str(mix_path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    print("mix ->", mix_path, f"{total:.2f}s peak={peak:.2f}")

    # —— 合成：纹理叠加 + 淡入淡出 + 响度标准化 ——
    video = ROOT / args.video
    tex = ROOT / "build" / "board_texture.png"
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    fade_out = max(0.0, total - 0.50)
    fc = (
        f"[1:v][0:v]overlay=0:0:format=auto,fade=t=in:st=0:d=0.35,"
        f"fade=t=out:st={fade_out:.2f}:d=0.45[v];"
        f"[2:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    )
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-i", str(tex),
        "-i", str(video),
        "-i", str(mix_path),
        "-filter_complex", fc,
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p",
        "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", f"{total - 0.05:.2f}",
        "-movflags", "+faststart", str(out),
    ]
    subprocess.run(cmd, check=True)
    print("video ->", out)


if __name__ == "__main__":
    main()
