"""VO 生成与时长测量：为分镜每一拍合成一条配音，输出 timing.json。

用法: python build/vo_build.py
产物: build/vo/bXX.mp3, build/timing.json
"""
import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
VO_DIR = ROOT / "build" / "vo"
VOICE = "zh-CN-YunxiNeural"
RATE = "-6%"
PITCH = "-2Hz"

# 每一拍：id, 台词。顺序即时间顺序。
BEATS = [
    ("b01", "看这条曲线。我想知道，它在这一点上有多陡。"),
    ("b02", "取旁边另一点，连一条割线。斜率可以算：纵差除以横差。"),
    ("b03", "让第二点朝第一点滑过去，斜率在变，而且变得很有规律。"),
    ("b04", "可当两点重合，横差成了零。零做分母，斜率就没了。"),
    ("b05", "换个说法：把横差记作 h，斜率就写成这个式子。"),
    ("b06", "代入 x 平方。分子展开，多出 2xh 和 h 平方。"),
    ("b07", "上下同时约掉 h。注意，这一步只在 h 不为零时成立。"),
    ("b08", "约完剩下：斜率等于 2x 加 h。"),
    ("b09", "现在，让 h 走向零。"),
    ("b10", "把这一点放大。放大到足够近，曲线看起来就是一条直线。"),
    ("b11", "这条直线的斜率是 2x。在 x 等于 1 的地方，就是 2。"),
    ("b12", "所以零比零从来不是一个要算出来的数，而是一个逼近的过程。"),
    ("b13", "回到最初那条割线——它没有消失，它停在了切线该在的位置。"),
]


def probe_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out)


async def synth(bid: str, text: str) -> Path:
    out = VO_DIR / f"{bid}.mp3"
    tts = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH)
    await tts.save(str(out))
    return out


# 逐拍额外留白（秒）：只为「停顿」服务，不为凑时长
EXTRA = {
    "b04": 0.70,   # 0/0 悬在板上，让不适感停留
    "b08": 1.30,   # 顿悟前：笔停、声停
    "b11": 0.40,
    "b13": 0.90,   # 结尾回扣
}


def main():
    VO_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for bid, text in BEATS:
        path = VO_DIR / f"{bid}.mp3"
        if not (path.exists() and path.stat().st_size > 1000):   # 缓存：台词不变则不重合成
            path = asyncio.run(synth(bid, text))
        dur = probe_duration(path)
        rows.append({"id": bid, "text": text, "file": str(path.relative_to(ROOT)),
                     "vo": round(dur, 3)})
        print(f"{bid}  {dur:5.2f}s  {text}")

    # 每拍：0.25s 入画前置 + 配音 + 0.45s 收尾留白 + 该拍专属停顿
    lead, tail, preroll, post = 0.25, 0.45, 0.30, 1.10
    t = preroll
    for r in rows:
        extra = EXTRA.get(r["id"], 0.0)
        r["start"] = round(t, 3)
        r["dur"] = round(lead + r["vo"] + tail + extra, 3)
        r["speech_at"] = round(t + lead, 3)
        t += r["dur"]
    total = round(t + post, 3)

    timing = {"voice": VOICE, "rate": RATE, "pitch": PITCH,
              "lead": lead, "tail": tail, "preroll": preroll, "post": post,
              "total": total, "beats": rows}
    (ROOT / "build" / "timing.json").write_text(
        json.dumps(timing, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n总时长 {total:.2f}s / {int(total // 60)}:{total % 60:05.2f}")


if __name__ == "__main__":
    main()
