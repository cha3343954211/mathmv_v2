"""EP.02 装配：纸纹纹理 + 拟音（切/滑/笔）+ 轻 BGM + 母带。

无人声。声音只做一件事：让「搬动」这件事被听见。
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
RNG = np.random.default_rng(7)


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
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(SR), "-ac", "2",
         "-f", "wav", "-"], capture_output=True, check=True).stdout
    with wave.open(io.BytesIO(raw), "rb") as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    return data.reshape(-1, 2).astype(np.float32) / 32768.0


def band_noise(n: int, lo: float, hi: float) -> np.ndarray:
    x = RNG.standard_normal(n)
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    spec[(f < lo) | (f > hi)] = 0.0
    y = np.fft.irfft(spec, n)
    return y / (np.max(np.abs(y)) + 1e-9)


def paper_slide(dur: float = 0.45, gain: float = 0.55) -> np.ndarray:
    n = int(dur * SR)
    body = band_noise(n, 1200, 6500)
    t = np.linspace(0, 1, n)
    env = np.exp(-4.5 * t) * (1 - np.exp(-40 * t))
    return body * env * gain


def scissor_tick(gain: float = 0.30) -> np.ndarray:
    dur = 0.055
    n = int(dur * SR)
    body = band_noise(n, 2500, 9000)
    env = np.exp(-28 * np.linspace(0, 1, n))
    return body * env * gain


def pencil(dur: float = 0.30, gain: float = 0.10) -> np.ndarray:
    n = int(dur * SR)
    body = band_noise(n, 900, 3800)
    t = np.linspace(0, 1, n)
    env = np.sin(np.pi * t) ** 2
    return body * env * gain


def place(track, clip, at, pan=0.0):
    i = int(at * SR)
    if i >= len(track):
        return
    n = min(len(clip), len(track) - i)
    l = clip[:n] * (1 - max(0.0, pan) * 0.5)
    r = clip[:n] * (1 - max(0.0, -pan) * 0.5)
    track[i:i + n, 0] += l
    track[i:i + n, 1] += r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", default="media/videos/cut_rearrange/1080p30/Ep02CircleArea.mp4")
    ap.add_argument("--out", default="out/ep02_demo.mp4")
    args = ap.parse_args()

    video = ROOT / args.video
    total = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(video)],
        capture_output=True, text=True, check=True).stdout.strip())

    events = json.loads((ROOT / "build" / "ep02_events.json").read_text(encoding="utf-8"))["events"]
    n = int((total + 1.0) * SR)
    foley = np.zeros((n, 2), dtype=np.float32)

    for e in events:
        kind, t = e["kind"], e["t"]
        if kind == "cut":
            for i in range(8):
                place(foley, scissor_tick(0.15 + 0.012 * i), t + i * 0.16, pan=-0.4 + 0.1 * i)
        elif kind == "slide":
            place(foley, paper_slide(0.5, 0.42), t + 0.02, pan=-0.2)
        elif kind == "pen":
            place(foley, pencil(0.35, 0.09), t, pan=0.1)

    bgm, has_bgm = bgm_bed(n)

    tt = np.arange(n) / SR
    env = np.full(n, 0.16, dtype=np.float32)
    env *= np.clip(tt / 1.6, 0, 1)
    env *= np.clip((total - tt) / 1.8, 0, 1)

    s = next((e["t"] for e in events if e["kind"] == "silent_start"), None)
    f = next((e["t"] for e in events if e["kind"] == "silent_end"), None)
    if s is not None and f is not None:
        ramp = 0.45
        dip = np.clip((tt - s) / ramp, 0, 1) * np.clip((f - tt) / ramp, 0, 1)
        env *= (1.0 - 0.995 * dip)

    mix = foley + bgm * env[:, None]

    mix_path = ROOT / "build" / "ep02_mix.wav"

    def write(arr):
        with wave.open(str(mix_path), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(arr, -1, 1) * 32767).astype(np.int16).tobytes())

    import re
    limit = lambda x: np.tanh(x / 0.85) * 0.85      # 软限幅：保住底噪、压掉瞬态尖峰

    def measure(arr):
        write(arr)
        r = subprocess.run(["ffmpeg", "-v", "info", "-i", str(mix_path),
                            "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace").stderr
        m = re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS", r)
        return float(m[-1]) if m else -23.0

    raw = mix.copy()
    gain = 1.0
    cur = -30.0
    for _ in range(3):
        cur = measure(limit(raw * gain))
        gain *= 10 ** ((-15.5 - cur) / 20.0)
    mix = limit(raw * gain)
    print(f"loudness {cur:.1f} LUFS -> gain {20*np.log10(gain):+.1f} dB")

    print("mix ->", mix_path, f"{total:.2f}s")

    tex = ROOT / "build" / "paper_texture.png"
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    fade_out = max(0.0, total - 0.55)
    fc = (
        f"[1:v][0:v]overlay=0:0:format=auto,fade=t=in:st=0:d=0.30,"
        f"fade=t=out:st={fade_out:.2f}:d=0.50[v];"
        f"[2:a]volume=1.0[a]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-i", str(tex),
        "-i", str(video),
        "-i", str(mix_path),
        "-filter_complex", fc,
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p",
        "-r", "30", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
        "-t", f"{total:.2f}", "-movflags", "+faststart", str(out),
    ], check=True)
    print("video ->", out)


if __name__ == "__main__":
    main()
