"""把运镜说明烧进画面（后期 drawtext，字幕不随镜头动）。"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

LABELS = {
    "01": ("推", "Dolly in · 逼近重点"),
    "02": ("拉", "Dolly out · 交代位置"),
    "03": ("摇", "Pan · 横向扫过"),
    "04": ("移", "Truck · 平行移动"),
    "05": ("跟", "Follow · 镜头拴在点上"),
    "06": ("冲击变焦", "Crash zoom · 强调"),
    "07": ("焦点切换", "Rack focus · 换主语"),
    "08": ("视差", "Parallax · 分层推进"),
}

FONT = "C:/Windows/Fonts/simhei.ttf"
SIZE_T, SIZE_N, SIZE_I = 54, 26, 22


def esc(p: Path) -> str:
    """ffmpeg filter 里 Windows 路径要转义冒号与反斜杠。"""
    return str(p).replace("\\", "/").replace(":", "\\:")


def main(video: str, out: str, events: str) -> None:
    ev = json.loads(Path(events).read_text(encoding="utf-8"))["events"]
    shots: list[tuple[str, float, float]] = []
    cur_id, cur_t = None, 0.0
    for e in ev:
        if e["kind"] == "shot_start":
            cur_id, cur_t = e["id"], e["t"]
        elif e["kind"] == "shot_end" and cur_id:
            shots.append((cur_id, cur_t, e["t"]))
            cur_id = None

    tmp = Path(tempfile.mkdtemp())
    filters = []
    for sid, t0, t1 in shots:
        title, hint = LABELS[sid]
        f_title = tmp / f"t_{sid}.txt"
        f_note = tmp / f"n_{sid}.txt"
        f_idx = tmp / f"i_{sid}.txt"
        f_title.write_text(title, encoding="utf-8")
        f_note.write_text(hint, encoding="utf-8")
        f_idx.write_text(f"{sid} / 08", encoding="utf-8")
        win = f"between(t,{t0:.2f},{t1:.2f})"
        fade = (f"if(lt(t,{t0:.2f}+0.25),min(1,(t-{t0:.2f})/0.25),"
                f"if(gt(t,{t1:.2f}-0.25),max(0,({t1:.2f}-t)/0.25),1))")
        for fpath, size, y, color in ((f_idx, SIZE_I, "h-260", "0x8FA0B4"),
                                      (f_title, SIZE_T, "h-205", "0xF2F5F9"),
                                      (f_note, SIZE_N, "h-135", "0x8FA0B4")):
            filters.append(
                f"drawtext=fontfile='{esc(Path(FONT))}':textfile='{esc(fpath)}':"
                f"fontcolor={color}:fontsize={size}:x=64:y={y}:"
                f"enable='{win}':alpha='{fade}'")

    vf = ",".join(filters)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", video,
           "-vf", vf, "-c:v", "libx264", "-crf", "16", "-preset", "medium",
           "-pix_fmt", "yuv420p", "-an", out]
    subprocess.run(cmd, check=True)
    print("shots:", len(shots), "->", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
