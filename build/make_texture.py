"""生成黑板纹理叠加层（RGBA）：粉笔灰颗粒 + 板擦痕 + 暗角。

输出 build/board_texture.png（1920×1080），由 ffmpeg 以 overlay 叠加到成片上，
使纯色底板获得真实的哑光黑板质感，而不污染 Manim 场景。
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
W, H = 1920, 1080
RNG = np.random.default_rng(20251202)


def dust_layer() -> Image.Image:
    """粉笔灰：细颗粒 + 低频不均 + 几道板擦残留。"""
    fine = RNG.normal(0, 1, (H, W))
    alpha = np.clip(np.abs(fine) * 5.5, 0, 22).astype(np.uint8)

    low = RNG.normal(0, 1, (H // 8, W // 8))
    low_img = Image.fromarray(((low - low.min()) / (np.ptp(low) + 1e-6) * 255).astype(np.uint8))
    low_img = low_img.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(28))
    low_a = np.asarray(low_img, dtype=np.float32) / 255.0
    alpha = np.clip(alpha.astype(np.float32) + (low_a - 0.5) * 18.0, 0, 34)

    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgba[..., 0:3] = 243
    rgba[..., 3] = alpha.astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA")

    # 板擦痕：几道低透明度弧形光带
    smudge = Image.new("L", (W, H), 0)
    px = smudge.load()
    for (cx, cy, rx, ry, th) in [(520, 300, 700, 120, 16), (1400, 700, 520, 90, 12),
                                 (980, 880, 640, 70, 10)]:
        for y in range(max(0, cy - ry - 60), min(H, cy + ry + 60)):
            for x in range(0, W, 1):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if abs(d - 1.0) < 0.06:
                    px[x, y] = th
    smudge = smudge.filter(ImageFilter.GaussianBlur(26))
    sm = np.asarray(smudge, dtype=np.uint8)
    rgba2 = np.array(img)
    rgba2[..., 3] = np.clip(rgba2[..., 3].astype(np.int16) + sm.astype(np.int16), 0, 255).astype(np.uint8)
    return Image.fromarray(rgba2, "RGBA")


def vignette_layer() -> Image.Image:
    y, x = np.mgrid[0:H, 0:W]
    nx = (x - W / 2) / (W / 2)
    ny = (y - H / 2) / (H / 2)
    r = np.sqrt(nx ** 2 + ny ** 2) / np.sqrt(2)
    a = np.clip((r - 0.42) / 0.58, 0, 1) ** 2 * 92
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgba[..., 3] = a.astype(np.uint8)
    return Image.fromarray(rgba, "RGBA").filter(ImageFilter.GaussianBlur(6))


def main():
    dust = dust_layer()
    vig = vignette_layer()
    out = Image.alpha_composite(dust, vig)
    path = ROOT / "build" / "board_texture.png"
    out.save(path)
    print("saved", path, out.size)


if __name__ == "__main__":
    main()
