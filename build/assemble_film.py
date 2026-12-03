"""通用成片装配：配音 / 拟音 / BGM / 纹理 / 响度母带。

用法: python build/assemble_film.py build/films/ep03.json
配置字段见 build/films/ 下示例。
"""
from __future__ import annotations

import argparse
import io
import os
import json
import re
import subprocess
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
BGM = Path(os.environ.get("MATHMV_BGM", ROOT / "assets" / "bgm" / "ambient_piano.wav"))
RNG = np.random.default_rng(11)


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


def duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", str(path)],
                         capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def band_noise(n: int, lo: float, hi: float) -> np.ndarray:
    x = RNG.standard_normal(n)
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    spec[(f < lo) | (f > hi)] = 0.0
    y = np.fft.irfft(spec, n)
    return y / (np.max(np.abs(y)) + 1e-9)


def foley(kind: str) -> np.ndarray:
    if kind == "click":
        n = int(0.045 * SR)
        body = band_noise(n, 2200, 7000)
        env = np.exp(-32 * np.linspace(0, 1, n))
        return body * env * 0.16
    if kind == "tick":
        n = int(0.022 * SR)
        body = band_noise(n, 3500, 9000)
        env = np.exp(-40 * np.linspace(0, 1, n))
        return body * env * 0.10
    if kind == "clink":
        n = int(0.16 * SR)
        tt = np.linspace(0, 1, n)
        tone = (0.55 * np.sin(2 * np.pi * 2350 * tt) + 0.35 * np.sin(2 * np.pi * 3720 * tt))
        body = band_noise(n, 2000, 9000) * 0.5
        env = np.exp(-19 * tt)
        return (tone + body) * env * 0.20
    if kind == "whoosh":
        n = int(0.65 * SR)
        body = band_noise(n, 320, 2600)
        t = np.linspace(0, 1, n)
        env = np.sin(np.pi * t) ** 1.2
        return body * env * 0.24
    if kind in ("drag", "slide"):
        n = int(0.85 * SR)
        body = band_noise(n, 900, 4200)
        t = np.linspace(0, 1, n)
        env = np.sin(np.pi * t) ** 1.4
        return body * env * 0.20
    n = int(0.2 * SR)
    return band_noise(n, 800, 3000) * 0.1


def place(track: np.ndarray, clip: np.ndarray, at: float, gain: float = 1.0):
    i = int(at * SR)
    if i >= len(track):
        return
    n = min(len(clip), len(track) - i)
    if clip.ndim == 1:
        track[i:i + n] += clip[:n, None] * gain
    else:
        track[i:i + n] += clip[:n] * gain


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    args = ap.parse_args()
    cfg = json.loads((ROOT / args.config).read_text(encoding="utf-8"))

    video = ROOT / cfg["video"]
    total = duration(video)
    out = ROOT / cfg["out"]
    n = int((total + 0.8) * SR)

    mix = np.zeros((n, 2), dtype=np.float32)

    for v in cfg.get("voice", []):
        place(mix, decode(ROOT / v["file"]), v["at"], v.get("gain", 1.0))

    events = []
    if cfg.get("events"):
        events = json.loads((ROOT / cfg["events"]).read_text(encoding="utf-8"))["events"]
    for e in events:
        if e["kind"] in ("drag", "slide", "click", "tick", "whoosh", "clink"):
            place(mix, foley(e["kind"]), e["t"] + 0.02, e.get("gain", 1.0))

    bed, has_bgm = bgm_bed(n)
    t = np.arange(n) / SR
    env = np.full(n, cfg.get("bgm_gain", 0.14), dtype=np.float32)
    env *= np.clip(t / 1.5, 0, 1)
    env *= np.clip((total - t) / 1.8, 0, 1)
    for s, e in cfg.get("bgm_silence", []):
        ramp = 0.45
        dip = np.clip((t - s) / ramp, 0, 1) * np.clip((e - t) / ramp, 0, 1)
        env *= (1.0 - 0.995 * dip)
    mix += bed * env[:, None]

    mix_path = ROOT / cfg.get("mix_wav", "build/mix_tmp.wav")

    def write(arr):
        with wave.open(str(mix_path), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((np.clip(arr, -1, 1) * 32767).astype(np.int16).tobytes())

    ceiling = cfg.get("limiter", 0.85)
    limit = lambda x: np.tanh(x / ceiling) * ceiling

    def measure(arr):
        write(arr)
        r = subprocess.run(["ffmpeg", "-v", "info", "-i", str(mix_path),
                            "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace").stderr
        m = re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS", r)
        return float(m[-1]) if m else -23.0

    target = cfg.get("target_lufs", -14.5)
    raw = mix.copy()
    gain, cur = 1.0, -30.0
    for _ in range(3):
        cur = measure(limit(raw * gain))
        gain *= 10 ** ((target - cur) / 20.0)
    write(limit(raw * gain))
    print(f"loudness {cur:.1f} LUFS -> {target} (gain {20*np.log10(gain):+.1f} dB)")

    vf = []
    if cfg.get("texture"):
        vf.append(f"[1:v][0:v]overlay=0:0:format=auto")
        inputs = ["-loop", "1", "-i", str(ROOT / cfg["texture"])]
    else:
        vf.append("[0:v]null")
        inputs = []
    fi = cfg.get("fade_in", 0.35)
    fo = cfg.get("fade_out", 0.55)
    fades = ""
    if fi > 0.01:
        fades += f",fade=t=in:st=0:d={fi}"
    if fo > 0.01:
        fades += f",fade=t=out:st={max(0.0, total - fo):.2f}:d={fo}"
    chain = vf[0] + f"{fades}[v];[2:a]volume=1.0[a]"
    if inputs:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-i", str(video), "-i", str(mix_path),
               "-filter_complex", chain, "-map", "[v]", "-map", "[a]"]
    else:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(mix_path),
               "-filter_complex", chain.replace("[2:a]", "[1:a]"), "-map", "[v]", "-map", "[a]"]
    cmd += ["-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p",
            "-r", "30", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
            "-t", f"{total:.2f}", "-movflags", "+faststart", str(out)]
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(cmd, check=True)
    print("video ->", out)


if __name__ == "__main__":
    main()
