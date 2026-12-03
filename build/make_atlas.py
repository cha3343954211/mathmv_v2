"""样式图谱海报生成器：16 种数学视频样式的「标本帧」+ 参数卡。

输出：
  out/style_atlas.png            4 列 × 4 行海报
  out/style_cards/NN_名称.png    单张卡片（可单独用于文档/演示）
"""
from __future__ import annotations

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
CARDS = OUT / "style_cards"

SPEC_W, SPEC_H = 850, 478
CARD_W, CARD_H = 850, 620
GAP, MARGIN, HEADER, GROUP_H = 30, 60, 210, 96

F_HEI = "C:/Windows/Fonts/simhei.ttf"
F_KAI = "C:/Windows/Fonts/simkai.ttf"
F_SERIF = "C:/Windows/Fonts/georgia.ttf"
F_SERIF_B = "C:/Windows/Fonts/georgiab.ttf"
F_UI = "C:/Windows/Fonts/segoeui.ttf"
F_UI_B = "C:/Windows/Fonts/segoeuib.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def new_spec(bg):
    img = Image.new("RGB", (SPEC_W, SPEC_H), bg)
    return img, ImageDraw.Draw(img)


def glow(img, xy, text, fnt, color, blur=14, anchor="mm"):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.text(xy, text, font=fnt, fill=color, anchor=anchor)
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    layer.filter(ImageFilter.GaussianBlur(blur))).convert("RGB"), (0, 0))
    d2 = ImageDraw.Draw(img)
    d2.text(xy, text, font=fnt, fill=color, anchor=anchor)


def grain(img, amount=10, seed=3):
    rng = np.random.default_rng(seed)
    a = np.asarray(img).astype(np.int16)
    a += rng.integers(-amount, amount, a.shape, endpoint=True)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def vignette(img, strength=60):
    w, h = img.size
    y, x = np.mgrid[0:h, 0:w]
    r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2) / math.sqrt(2)
    a = np.clip((r - 0.45) / 0.55, 0, 1) ** 2 * strength
    mask = Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(30))
    black = Image.new("RGB", img.size, (0, 0, 0))
    return Image.composite(black, img, mask)


# ----------------------------------------------------------------- 标本帧
def s01_blackboard():
    img, d = new_spec("#1A2A22")
    d.line([(90, 380), (760, 380)], fill="#8FA39A", width=3)          # 横轴
    d.line([(110, 400), (110, 90)], fill="#8FA39A", width=3)          # 纵轴
    pts = [(110 + i * 5, 380 - int(0.0042 * (i * 5 - 60) ** 2)) for i in range(130)]
    d.line(pts, fill="#F0F4F1", width=6, joint="curve")
    d.line([(300, 250), (520, 250)], fill="#E8DE82", width=5)
    d.text((90, 60), "f(x)", font=font(F_SERIF, 34), fill="#9BA8A0")
    d.text((600, 120), "f′(x)=2x", font=font(F_SERIF, 44), fill="#E8DE82")
    d.text((90, 430), "EP.01 · 导数", font=font(F_KAI, 24), fill="#7C8C84")
    return grain(vignette(img, 70), 6, 1)


def s02_lightboard():
    img, d = new_spec("#05070A")
    d.rectangle([0, 300, SPEC_W, SPEC_H], fill="#0A0D12")
    d.line([(0, 300), (SPEC_W, 300)], fill="#2A3542", width=4)
    glow(img, (500, 190), "∫₀¹ f(x) dx", font(F_SERIF, 62), "#BFE9FF", 18)
    glow(img, (520, 270), "= 1/2", font(F_SERIF, 40), "#8FD3FF", 14)
    d = ImageDraw.Draw(img)
    d.ellipse([30, 150, 130, 250], fill="#151B23")
    d.polygon([(10, 478), (60, 300), (170, 300), (210, 478)], fill="#151B23")
    d.line([(0, 305), (SPEC_W, 305)], fill="#31465A", width=2)
    return grain(img, 5, 2)


def s03_paper():
    img, d = new_spec("#F6F0E4")
    rnd = random.Random(5)
    pts = [(60 + i * 6, 300 + int(60 * math.sin(i / 9)) + rnd.randint(-2, 2)) for i in range(120)]
    d.line(pts, fill="#2A2620", width=4, joint="curve")
    d.text((520, 120), "n² + 1", font=font(F_SERIF, 74), fill="#2A2620")
    d.text((90, 110), "x²", font=font(F_SERIF, 64), fill="#2A2620")
    d.line([(80, 400), (420, 400)], fill="#8A8073", width=2)
    return grain(img, 5, 3)


def s04_tablet():
    img, d = new_spec("#FFFFFF")
    for x in range(0, SPEC_W, 60):
        d.line([(x, 0), (x, SPEC_H)], fill="#F0F2F5", width=1)
    for y in range(0, SPEC_H, 60):
        d.line([(0, y), (SPEC_W, y)], fill="#F0F2F5", width=1)
    d.line([(80, 380), (760, 380)], fill="#9AA5B1", width=3)
    d.line([(110, 400), (110, 80)], fill="#9AA5B1", width=3)
    pts = [(120 + i * 6, 380 - int(0.0035 * (i * 6 - 40) ** 2)) for i in range(105)]
    d.line(pts, fill="#2D6CDF", width=8, joint="curve")
    d.line([(300, 280), (620, 280)], fill="#E07A2F", width=8)
    d.ellipse([560, 330, 600, 370], fill="#2D6CDF")
    d.text((80, 60), "y = ax² + b", font=font(F_UI, 34), fill="#1F2A37")
    d.text((640, 420), "Khan", font=font(F_UI_B, 26), fill="#B7C0CC")
    return img


def s05_three_b_one_b():
    img, d = new_spec("#121417")
    for x in range(0, SPEC_W, 50):
        d.line([(x, 0), (x, SPEC_H)], fill="#1B1F26", width=1)
    for y in range(0, SPEC_H, 50):
        d.line([(0, y), (SPEC_W, y)], fill="#1B1F26", width=1)
    d.line([(60, 380), (800, 380)], fill="#39404D", width=2)
    d.line([(100, 420), (100, 60)], fill="#39404D", width=2)
    pts = [(110 + i * 6, 380 - int(0.0032 * (i * 6 - 50) ** 2)) for i in range(110)]
    d.line(pts, fill="#3B82F6", width=6, joint="curve")
    d.line([(210, 330), (620, 120)], fill="#F97316", width=4)
    glow(img, (420, 232), "●", font(F_SERIF, 40), "#FBBF24", 12)
    d.text((560, 400), "lim", font=font(F_SERIF, 40), fill="#8892B0")
    return grain(img, 4, 4)


def s06_whiteboard():
    img, d = new_spec("#FBFBF9")
    d.ellipse([120, 100, 360, 340], outline="#1B1B1B", width=6)
    d.line([(360, 220), (620, 220)], fill="#1B1B1B", width=6)
    d.polygon([(620, 220), (580, 200), (580, 240)], fill="#1B1B1B")
    d.text((430, 150), "r", font=font(F_KAI, 44), fill="#1B1B1B")
    # 简化的手 + 笔
    d.polygon([(700, 380), (760, 300), (830, 340), (800, 440), (720, 440)], fill="#E8C9A8",
              outline="#C9A784")
    d.line([(690, 392), (640, 300)], fill="#2F2F2F", width=10)
    d.polygon([(640, 300), (628, 288), (652, 292)], fill="#2F2F2F")
    return img


def s07_doodle():
    img, d = new_spec("#FBF6EA")
    rnd = random.Random(11)
    for k in range(7):
        cx, cy, r = rnd.randint(80, 760), rnd.randint(90, 400), rnd.randint(20, 60)
        d.arc([cx - r, cy - r, cx + r, cy + r], rnd.randint(0, 90), rnd.randint(200, 360),
              fill="#2B2620", width=3)
    for k in range(5):
        x0, y0 = rnd.randint(60, 700), rnd.randint(80, 380)
        pts = [(x0 + i * 12, y0 + int(20 * math.sin(i / 2 + k))) for i in range(10)]
        d.line(pts, fill="#2B2620", width=2)
    d.text((520, 300), "∞", font=font(F_SERIF, 90), fill="#2B2620")
    d.text((110, 330), "∞ + 1", font=font(F_KAI, 46), fill="#2B2620")
    return grain(img, 4, 5)


def s08_rearrange():
    img, d = new_spec("#F3EEE4")
    R, n = 150, 8
    half = math.pi / n
    chord = 2 * R * math.sin(half)
    h = R * math.cos(half)
    x0, y0 = 70, 240
    for i in range(n):
        if i % 2 == 0:
            apex = (x0 + (i // 2) * chord, y0 + h / 2)
            start = math.pi / 2 - half
            col = "#7FA3C4"
        else:
            apex = (x0 + ((i - 1) // 2) * chord + chord / 2, y0 - h / 2)
            start = -math.pi / 2 - half
            col = "#E3A98F"
        p1 = (apex[0] + R * math.cos(start), apex[1] - R * math.sin(start))
        p2 = (apex[0] + R * math.cos(start + 2 * half), apex[1] - R * math.sin(start + 2 * half))
        d.polygon([apex, p1, p2], fill=col + "", outline="#26221E")
    d.text((x0 + 40, 400), "πr", font=font(F_SERIF, 40), fill="#26221E")
    d.ellipse([640, 120, 800, 280], outline="#26221E", width=4)
    d.text((660, 300), "S = πr²", font=font(F_SERIF, 38), fill="#B53826")
    return grain(img, 4, 6)


def s09_parameter():
    img, d = new_spec("#FFFFFF")
    d.line([(80, 360), (800, 360)], fill="#333", width=3)
    d.line([(120, 390), (120, 70)], fill="#333", width=3)
    for a in (0.6, 1.0, 1.7):
        pts = [(130 + i * 7, 360 - int(a * 0.30 * (i * 7) ** 1.55) // 8) for i in range(80)]
        d.line(pts, fill="#C9CED6", width=3)
    pts = [(130 + i * 7, 360 - int(1.7 * 0.30 * (i * 7) ** 1.55) // 8) for i in range(80)]
    d.line(pts, fill="#2D5A7B", width=5)
    d.rounded_rectangle([300, 410, 760, 432], radius=11, fill="#E7E9EE")
    d.ellipse([560, 402, 596, 440], fill="#2D5A7B")
    d.text((300, 60), "a = 1.7", font=font(F_SERIF, 40), fill="#1F2A37")
    d.text((640, 60), "拖动 →", font=font(F_KAI, 28), fill="#8A93A0")
    return img


def s10_surface():
    img, d = new_spec("#0B0E14")
    for k in range(14):
        pts = [(60 + i * 8, 200 + k * 16 + int(26 * math.sin(i / 9 + k / 3))) for i in range(92)]
        d.line(pts, fill="#2B3A55", width=2)
    for j in range(24):
        pts = [(60 + j * 31, 200 + 0 + int(26 * math.sin(j * 3.4 / 9))) for _ in range(1)]
        x = 60 + j * 31
        ys = [200 + k * 16 + int(26 * math.sin((x - 60) / 72 + k / 3)) for k in range(14)]
        d.line([(x, y) for y in ys], fill="#2B3A55", width=2)
    pts = [(60 + i * 8, 200 + 6 * 16 + int(26 * math.sin(i / 9 + 2))) for i in range(92)]
    d.line(pts, fill="#5EC8C8", width=4, joint="curve")
    d.text((620, 70), "z = f(x, y)", font=font(F_SERIF, 34), fill="#6C7A93")
    return grain(img, 4, 7)


def s11_split():
    img, d = new_spec("#101216")
    d.rectangle([0, 0, SPEC_W // 2, SPEC_H], fill="#0F1115")
    d.rectangle([SPEC_W // 2, 0, SPEC_W, SPEC_H], fill="#F4EFE6")
    d.text((210, 200), "x²+y²=r²", font=font(F_SERIF, 46), fill="#EDEFF4", anchor="mm")
    d.text((210, 270), "代数", font=font(F_KAI, 34), fill="#8892B0", anchor="mm")
    cx, cy, r = 630, 210, 90
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline="#26221E", width=4)
    d.line([(cx - r, cy), (cx + r, cy)], fill="#B53826", width=4)
    d.line([(cx, cy), (cx + 62, cy - 62)], fill="#26221E", width=4)
    d.text((630, 350), "几何", font=font(F_KAI, 34), fill="#8A8073", anchor="mm")
    d.line([(SPEC_W // 2, 0), (SPEC_W // 2, SPEC_H)], fill="#3A3F48", width=3)
    return img


def s12_branch():
    img, d = new_spec("#141A22")
    d.ellipse([80, 170, 220, 310], outline="#4C7FB8", width=5)
    d.text((150, 236), "?", font=font(F_SERIF, 70), fill="#9CC7FF", anchor="mm")
    for k, (label, y) in enumerate([("A 代数", 90), ("B 几何", 220), ("C 反例", 350)]):
        d.rounded_rectangle([420, y - 35, 760, y + 35], radius=16, fill="#1D2735",
                            outline="#2F3F55", width=2)
        d.text((450, y), label, font=font(F_KAI, 32), fill="#DCE6F2", anchor="lm")
        d.line([(225, 240), (415, y)], fill="#2F3F55", width=3)
    return img


def s13_props():
    img, d = new_spec("#8C6242")
    for y in range(0, SPEC_H, 3):
        shade = 140 - int(30 * y / SPEC_H)
        d.line([(0, y), (SPEC_W, y)], fill=(shade, int(shade * 0.68), int(shade * 0.46)))
    for k in range(6):
        cx = 120 + k * 105
        d.ellipse([cx - 45, 240, cx + 45, 320], fill="#C9A24A", outline="#8A6A24", width=3)
        d.ellipse([cx - 30, 252, cx + 30, 308], outline="#8A6A24", width=2)
    d.ellipse([60, 330, 700, 390], fill="#6D4A32")
    d.polygon([(620, 470), (700, 250), (800, 280), (850, 400), (790, 478)], fill="#E8C9A8",
              outline="#C9A784")
    d.text((70, 90), "1000 次抛硬币", font=font(F_KAI, 42), fill="#F3E3D0")
    return grain(img, 6, 8)


def s14_cinematic():
    img = Image.new("RGB", (SPEC_W, SPEC_H))
    px = img.load()
    for y in range(SPEC_H):
        for x in range(SPEC_W):
            t = (x / SPEC_W) * 0.6 + (y / SPEC_H) * 0.4
            px[x, y] = (int(10 + 40 * t), int(20 + 18 * t), int(28 + 10 * t))
    d = ImageDraw.Draw(img)
    for r, a in [(260, 26), (180, 34), (110, 46)]:
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        dl = ImageDraw.Draw(layer)
        dl.ellipse([420 - r, 200 - r, 420 + r, 200 + r], fill=(255, 196, 120, a))
        img = Image.alpha_composite(img.convert("RGBA"), layer.filter(ImageFilter.GaussianBlur(28))).convert("RGB")
    d = ImageDraw.Draw(img)
    d.text((430, 190), "WHY?", font=font(F_SERIF_B, 86), fill="#F7EFE6", anchor="mm")
    d.text((430, 280), "为什么 0.999… = 1", font=font(F_KAI, 40), fill="#F2C99B", anchor="mm")
    d.rectangle([0, 0, SPEC_W, 46], fill="#05070A")
    d.rectangle([0, SPEC_H - 46, SPEC_W, SPEC_H], fill="#05070A")
    return grain(img, 5, 9)


def s15_interview():
    img, d = new_spec("#241F1A")
    d.ellipse([80, 150, 190, 260], fill="#3A3128")
    d.polygon([(40, 478), (90, 270), (185, 270), (230, 478)], fill="#3A3128")
    d.ellipse([660, 150, 770, 260], fill="#463A2D")
    d.polygon([(620, 478), (665, 270), (760, 270), (810, 478)], fill="#463A2D")
    rnd = random.Random(4)
    bars = [int(40 * abs(math.sin(i / 3)) + rnd.randint(4, 26)) for i in range(26)]
    for i, b in enumerate(bars):
        x = 280 + i * 11
        d.line([(x, 215 - b), (x, 215 + b)], fill="#D8B48A", width=6)
    d.text((300, 330), "「那它到底等于几？」", font=font(F_KAI, 34), fill="#E8DCCB")
    return grain(img, 5, 10)


def s16_vertical():
    img, d = new_spec("#0F1115")
    phone = [230, 30, 620, 448]
    d.rounded_rectangle(phone, radius=34, fill="#F5F0E6", outline="#2A2E36", width=6)
    d.text((425, 170), "0.999…", font=font(F_SERIF_B, 62), fill="#1B1B1B", anchor="mm")
    d.text((425, 260), "= 1 ?", font=font(F_SERIF_B, 72), fill="#B53826", anchor="mm")
    d.rounded_rectangle([270, 340, 580, 396], radius=12, fill="#1B1B1B")
    d.text((425, 368), "3 秒讲明白", font=font(F_KAI, 32), fill="#F5F0E6", anchor="mm")
    d.text((60, 120), "9:16", font=font(F_UI_B, 30), fill="#4C5462")
    d.text((60, 170), "自动播放", font=font(F_KAI, 26), fill="#3B424E")
    d.text((60, 220), "静音友好", font=font(F_KAI, 26), fill="#3B424E")
    return img


# ----------------------------------------------------------------- 卡片与海报
STYLES = [
    # (组, 序号, 中文名, 英文, 参数行, 成本, 绘制函数)
    ("A · 语言驱动", 1, "黑板讲授", "Blackboard Lecture",
     "墨绿板面 #1A2A22 ｜ 0.9–1.6s 停顿 ｜ 真人可不出镜", 2, s01_blackboard),
    ("A · 语言驱动", 2, "玻璃板 Lightboard", "Lightboard",
     "近黑 #05070A ｜ 发光字 ｜ 讲师侧身书写", 3, s02_lightboard),
    ("A · 语言驱动", 3, "纸笔演算", "Paper & Pen",
     "暖纸 #F6F0E4 ｜ 手写抖动 ｜ 俯拍 + 加速", 3, s03_paper),
    ("A · 语言驱动", 4, "平板录屏", "Tablet Screencast",
     "纯白 #FFFFFF ｜ 粗马克笔 ｜ 可无限返工", 1, s04_tablet),
    ("B · 图形驱动", 5, "动画直觉流", "Animated Intuition",
     "墨蓝 #121417 ｜ 连续变换 ｜ 无真人", 5, s05_three_b_one_b),
    ("B · 图形驱动", 6, "白板动画", "Whiteboard Animation",
     "白板 #FBFBF9 ｜ 马克笔 + 手 ｜ 逐笔显形", 2, s06_whiteboard),
    ("B · 图形驱动", 7, "速写涂鸦", "Doodle Scribble",
     "米纸 #FBF6EA ｜ 涂鸦线 ｜ 语速极快", 2, s07_doodle),
    ("B · 图形驱动", 8, "切拼流", "Proof by Rearrangement",
     "纸面 #F3EEE4 ｜ 刚体块 ｜ 零口播", 2, s08_rearrange),
    ("C · 数据与交互", 9, "参数剧场", "Parameter Theater",
     "白底 ｜ 滑块 ｜ 一帧一变量", 2, s09_parameter),
    ("C · 数据与交互", 10, "三维曲面", "3D Surface",
     "深空 #0B0E14 ｜ 线框 ｜ 缓慢环绕", 4, s10_surface),
    ("C · 数据与交互", 11, "分屏对照", "Split-Screen Duel",
     "双底 ｜ 左符号右图形 ｜ 同步推进", 3, s11_split),
    ("C · 数据与交互", 12, "互动分支", "Interactive Branching",
     "深灰 ｜ 选择卡 ｜ 观众决定路径", 3, s12_branch),
    ("D · 人格与实物", 13, "实景道具", "Physical Props",
     "木桌 ｜ 实物 ｜ 手入画", 3, s13_props),
    ("D · 人格与实物", 14, "电影科普", "Cinematic Explainer",
     "电影调色 ｜ 大字 ｜ 情绪优先", 4, s14_cinematic),
    ("D · 人格与实物", 15, "访谈对谈", "Conversation",
     "暖褐 ｜ 双人 ｜ 长镜头", 2, s15_interview),
    ("D · 人格与实物", 16, "竖屏钩子", "Vertical Hook",
     "9:16 ｜ 3 秒钩子 ｜ 静音友好", 1, s16_vertical),
]



def star(cx, cy, r, fill):
    pts = []
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    return pts


FINISHED = {1: "粉笔推演", 2: "EP.12", 3: "EP.08", 4: "EP.14", 5: "EP.03", 6: "EP.06",
            7: "EP.10", 8: "EP.02", 9: "EP.04", 10: "EP.13", 11: "EP.05", 12: "EP.11",
            13: "EP.09", 14: "EP.15", 16: "EP.07"}


def make_card(group, idx, cn, en, meta, cost, fn):
    spec = fn()
    if idx in FINISHED:
        sd = ImageDraw.Draw(spec)
        label = f"已成片 · {FINISHED[idx]}"
        f = font(F_KAI, 24)
        w = sd.textlength(label, font=f)
        sd.rounded_rectangle([SPEC_W - w - 58, 18, SPEC_W - 18, 62], radius=14,
                             fill="#0E1013", outline="#E8C07A", width=2)
        sd.text((SPEC_W - w - 38, 40), label, font=f, fill="#E8C07A", anchor="lm")
    card = Image.new("RGB", (CARD_W, CARD_H), "#16191E")
    card.paste(spec, (0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, CARD_W - 1, CARD_H - 1], radius=16, outline="#262B33", width=2)
    d.text((26, 498), f"{idx:02d}  {cn}", font=font(F_HEI, 40), fill="#EDEFF3")
    d.text((26, 546), en, font=font(F_UI, 21), fill="#7C8798")
    for k in range(5):
        cx = CARD_W - 26 - (4 - k) * 26
        filled = k < cost
        d.polygon(star(cx, 514, 11, None), fill="#E8C07A" if filled else "#2C323C",
                  outline="#E8C07A" if filled else "#3A424E")
    d.text((26, 578), meta, font=font(F_KAI, 21), fill="#8E97A5")
    d.text((CARD_W - 26, 578), group.split("·")[0].strip(), font=font(F_KAI, 19),
           fill="#4E5866", anchor="ra")
    return card


def main():
    OUT.mkdir(exist_ok=True)
    CARDS.mkdir(exist_ok=True)

    cols, rows = 4, 4
    width = MARGIN * 2 + cols * CARD_W + (cols - 1) * GAP
    height = MARGIN * 2 + HEADER + GROUP_H + rows * CARD_H + (rows - 1) * GAP
    poster = Image.new("RGB", (width, height), "#0E1013")
    d = ImageDraw.Draw(poster)

    d.text((MARGIN, 64), "数学视频样式图谱", font=font(F_HEI, 92), fill="#F2F4F8")
    d.text((MARGIN, 168), "16 种可复现的形态 · 按「推进介质」分四组 · 每格为一帧标本",
           font=font(F_KAI, 32), fill="#8E97A5")
    d.text((width - MARGIN, 92), "★ = 单集制作成本（1–5）", font=font(F_KAI, 26), fill="#6E7683", anchor="ra")
    d.text((width - MARGIN, 132), "详规见 05_样式图谱.md", font=font(F_KAI, 26), fill="#6E7683", anchor="ra")

    for i, (group, idx, cn, en, meta, cost, fn) in enumerate(STYLES):
        col, row = i // rows, i % rows
        x = MARGIN + col * (CARD_W + GAP)
        y = MARGIN + HEADER + GROUP_H + row * (CARD_H + GAP)
        card = make_card(group, idx, cn, en, meta, cost, fn)
        poster.paste(card, (x, y))
        card.save(CARDS / f"{idx:02d}_{cn}.png")

    for col in range(cols):
        x = MARGIN + col * (CARD_W + GAP)
        group = STYLES[col * rows][0]
        d.line([(x, MARGIN + HEADER + 58), (x + CARD_W, MARGIN + HEADER + 58)],
               fill="#2A303A", width=2)
        d.text((x, MARGIN + HEADER + 16), group, font=font(F_HEI, 34), fill="#C9D1DC")

    path = OUT / "style_atlas.png"
    poster.save(path)
    print("saved", path, poster.size, "cards:", len(STYLES))


if __name__ == "__main__":
    main()
