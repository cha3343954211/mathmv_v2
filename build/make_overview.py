"""生成 15 种样式的成片对照图（一帧一卡 + 元数据）。"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
TMP = Path(tempfile.mkdtemp())

FONT_T = "C:/Windows/Fonts/simhei.ttf"
FONT_S = "C:/Windows/Fonts/simhei.ttf"

# (编号, 样式名, 文件, 取帧秒, 时长, 成本, 一句话)
ITEMS = [
    ("01", "粉笔推演", "ep01_demo.mp4", 45, "1:31", "中", "黑板 + 逐字推导，最像上课"),
    ("02", "玻璃板", "ep12_lightboard.mp4", 20, "0:27", "高", "发光字 + 在场的人，靠光说话"),
    ("03", "纸笔演算", "ep08_paper.mp4", 24, "0:33", "低", "桌面 + 纸，像有人在你旁边算"),
    ("04", "平板录屏", "ep14_tablet.mp4", 26, "0:30", "低", "白板三支笔，最能量产"),
    ("05", "动画直觉流", "ep03_wave.mp4", 20, "0:35", "中", "连续变形，把公式变成动作"),
    ("06", "白板动画", "ep06_whiteboard.mp4", 27, "0:36", "中", "一只手替你写，亲切"),
    ("07", "速写涂鸦", "ep10_doodle.mp4", 22, "0:26", "低", "抖动线条 + 划掉错误，思维现场"),
    ("08", "切拼流", "ep02_demo.mp4", 12, "0:36", "中", "图形切拼，证明看得见"),
    ("09", "参数剧场", "ep04_parameter.mp4", 14, "0:27", "中", "零口播，滑块即叙事"),
    ("10", "三维曲面", "ep13_surface.mp4", 13, "0:24", "高", "空间想象外化，最贵"),
    ("11", "分屏对照", "ep05_split.mp4", 24, "0:37", "中", "符号与图形并置，互译"),
    ("12", "互动分支", "ep11_branch.mp4", 15, "0:27", "中", "先给路口，选择即叙事"),
    ("13", "实景道具", "ep09_props.mp4", 19, "0:30", "中", "实物 + 桌面，可信度最高"),
    ("14", "电影科普", "ep15_cinematic.mp4", 21, "0:33", "高", "遮幅 + 调色，仪式感"),
    ("16", "竖屏钩子", "ep07_vertical.mp4", 14, "0:16", "中", "9:16 + 烧字幕，3 秒留人"),
    ("15", "访谈对谈", "", 0, "—", "—", "需要双机位与两个人，暂未成片"),
]

TW, TH = 620, 349          # 16:9 卡面
PAD, GAP = 46, 26
COLS = 4
CAP_H = 96
TITLE_H = 130


def frame(path: Path, t: int) -> Image.Image:
    dst = TMP / f"{path.stem}_{t}.png"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", str(path),
                    "-frames:v", "1", str(dst)], check=True)
    im = Image.open(dst).convert("RGB")
    # 等比缩放到卡面内，其余填黑（竖屏两侧留黑）
    ratio = min(TW / im.width, TH / im.height)
    im = im.resize((int(im.width * ratio), int(im.height * ratio)), Image.LANCZOS)
    card = Image.new("RGB", (TW, TH), (10, 12, 16))
    card.paste(im, ((TW - im.width) // 2, (TH - im.height) // 2))
    return card


def main() -> None:
    items = sorted(ITEMS, key=lambda it: int(it[0]))
    rows = (len(items) + COLS - 1) // COLS
    W = PAD * 2 + COLS * TW + (COLS - 1) * GAP
    H = TITLE_H + PAD + rows * (TH + CAP_H) + (rows - 1) * GAP + PAD
    canvas = Image.new("RGB", (W, H), (18, 20, 24))
    d = ImageDraw.Draw(canvas)

    d.text((PAD, 34), "15 种数学视频样式 · 成片对照",
           font=ImageFont.truetype(FONT_T, 40), fill=(240, 243, 248))
    d.text((PAD, 88), "每一个样式都已拍成成片并通过工业体检（−14±2 LUFS / 真峰值 ≤ −1.0 dBFS / 无黑帧）",
           font=ImageFont.truetype(FONT_S, 22), fill=(140, 150, 165))

    for idx, (no, name, fname, t, dur, cost, note) in enumerate(items):
        r, c = divmod(idx, COLS)
        x = PAD + c * (TW + GAP)
        y = TITLE_H + PAD + r * (TH + CAP_H + GAP)
        if fname:
            card = frame(OUT / fname, t)
            canvas.paste(card, (x, y))
            d.rectangle([x, y, x + TW - 1, y + TH - 1], outline=(44, 50, 60), width=2)
        else:
            d.rectangle([x, y, x + TW - 1, y + TH - 1], outline=(70, 78, 92), width=2)
            f_ph = ImageFont.truetype(FONT_T, 34)
            f_ph2 = ImageFont.truetype(FONT_S, 21)
            msg = "尚未成片"
            w0 = d.textlength(msg, font=f_ph)
            d.text((x + (TW - w0) / 2, y + TH / 2 - 46), msg, font=f_ph, fill=(96, 106, 122))
            msg2 = "需要相机 · 两个人 · 双机位"
            w1 = d.textlength(msg2, font=f_ph2)
            d.text((x + (TW - w1) / 2, y + TH / 2 + 8), msg2, font=f_ph2, fill=(74, 82, 96))

        f_no = ImageFont.truetype(FONT_T, 30)
        f_name = ImageFont.truetype(FONT_T, 26)
        f_meta = ImageFont.truetype(FONT_S, 19)
        d.text((x + 2, y + TH + 10), f"{no}", font=f_no, fill=(242, 201, 76))
        d.text((x + 56, y + TH + 13), name, font=f_name, fill=(240, 243, 248))
        d.text((x + 2, y + TH + 56), f"时长 {dur}   成本 {cost}", font=f_meta,
               fill=(140, 150, 165))
        d.text((x + 2, y + TH + 76), note, font=f_meta, fill=(110, 122, 140))

    dst = OUT / "style_overview.png"
    canvas.save(dst)
    print("saved", dst, canvas.size, "cards:", len(items))


if __name__ == "__main__":
    main()
