"""EP.03（动画直觉流）配音与时间轴。

用法: python build/vo_ep03.py
产物: build/vo_ep03/bXX.mp3, build/timing_ep03.json
"""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
VO_DIR = ROOT / "build" / "vo_ep03"
VOICE = "zh-CN-YunxiNeural"
RATE = "-5%"
PITCH = "-2Hz"

BEATS = [
    ("b01", "一个点，绕着圆周匀速走。"),
    ("b02", "只看它的高度。把每一刻的高度，向右排开。"),
    ("b03", "圆上的匀速，摊平之后，就成了这条波。"),
    ("b04", "转得越快，同样的时间里，波就越密。"),
    ("b05", "圆越大，波就越高。"),
    ("b06", "同一个运动，两种读法：一个是循环，一个是一段波形。"),
]

EXTRA = {"b03": 1.30, "b05": 0.70, "b06": 1.40}
LEAD, TAIL, PREROLL, POST = 0.25, 0.45, 0.30, 1.20


def probe(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


async def synth(bid: str, text: str) -> Path:
    out = VO_DIR / f"{bid}.mp3"
    tts = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH)
    await tts.save(str(out))
    return out


def main():
    VO_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for bid, text in BEATS:
        path = VO_DIR / f"{bid}.mp3"
        if not (path.exists() and path.stat().st_size > 1000):
            path = asyncio.run(synth(bid, text))
        rows.append({"id": bid, "text": text,
                     "file": str(path.relative_to(ROOT)),
                     "vo": round(probe(path), 3)})

    t = PREROLL
    for r in rows:
        r["start"] = round(t, 3)
        r["dur"] = round(LEAD + r["vo"] + TAIL + EXTRA.get(r["id"], 0.0), 3)
        r["speech_at"] = round(t + LEAD, 3)
        t += r["dur"]
    total = round(t + POST, 3)

    (ROOT / "build" / "timing_ep03.json").write_text(
        json.dumps({"voice": VOICE, "rate": RATE, "pitch": PITCH,
                    "lead": LEAD, "tail": TAIL, "preroll": PREROLL,
                    "post": POST, "total": total, "beats": rows},
                   ensure_ascii=False, indent=2), encoding="utf-8")
    for r in rows:
        print(f"{r['id']} {r['start']:6.2f} {r['dur']:5.2f} {r['text']}")
    print(f"total {total:.2f}s")


if __name__ == "__main__":
    main()
