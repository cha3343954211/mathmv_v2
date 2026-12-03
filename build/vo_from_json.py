"""按 JSON 规格批量生成配音与时间轴。

用法: python build/vo_from_json.py build/vos/ep05.json
规格字段: voice, rate, pitch, preroll, post, lead, tail, out, beats[[id,text]], extra{id:sec}
"""
from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parents[1]


def probe(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


async def synth(path: Path, text: str, voice: str, rate: str, pitch: str):
    tts = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    await tts.save(str(path))


def main(spec_path: str):
    spec = json.loads((ROOT / spec_path).read_text(encoding="utf-8"))
    voice = spec.get("voice", "zh-CN-YunxiNeural")
    rate = spec.get("rate", "-5%")
    pitch = spec.get("pitch", "-2Hz")
    lead, tail = spec.get("lead", 0.25), spec.get("tail", 0.45)
    preroll, post = spec.get("preroll", 0.30), spec.get("post", 1.20)
    extra = spec.get("extra", {})
    out_dir = ROOT / spec["out_dir"]
    out_dir.mkdir(parents=True, exist_ok=True)

    rows, t = [], preroll
    for bid, text in spec["beats"]:
        path = out_dir / f"{bid}.mp3"
        if not (path.exists() and path.stat().st_size > 1000):
            asyncio.run(synth(path, text, voice, rate, pitch))
        vo = round(probe(path), 3)
        dur = round(lead + vo + tail + extra.get(bid, 0.0), 3)
        rows.append({"id": bid, "text": text, "file": str(path.relative_to(ROOT)),
                     "vo": vo, "start": round(t, 3), "dur": dur,
                     "speech_at": round(t + lead, 3)})
        t += dur
    total = round(t + post, 3)

    (ROOT / spec["timing"]).write_text(json.dumps(
        {"voice": voice, "rate": rate, "pitch": pitch, "lead": lead, "tail": tail,
         "preroll": preroll, "post": post, "total": total, "beats": rows},
        ensure_ascii=False, indent=2), encoding="utf-8")
    for r in rows:
        print(f"{r['id']} {r['start']:6.2f} {r['dur']:5.2f} {r['text']}")
    print(f"total {total:.2f}s -> {spec['timing']}")


if __name__ == "__main__":
    import sys
    main(sys.argv[1])
