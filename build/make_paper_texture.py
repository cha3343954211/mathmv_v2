"""生成纸张纹理叠加层（RGBA）：纸纤维 + 极轻暗角。

输出 build/paper_texture.png（1920×1080），由 ffmpeg overlay 到 EP.02 成片上。
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
W, H = 1920, 1080
RNG = np.random.default_rng(20251202)


def main():
    # 纤维：横向拉长的细噪声
    fine = RNG.normal(0, 1, (H // 2, W // 2))
    fib = Image.fromarray(((fine - fine.min()) / np.ptp(fine) * 255).astype(np.uint8))
    fib = fib.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.6))
    fib = np.asarray(fib, dtype=np.float32) / 255.0

    alpha = np.clip((fib - 0.5) * 16 + 5, 0, 14)

    # 低频不均：纸张厚薄
    low = RNG.normal(0, 1, (H // 16, W // 16))
    low_img = Image.fromarray(((low - low.min()) / np.ptp(low) * 255).astype(np.uint8))
    low_img = low_img.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))
    low_a = np.asarray(low_img, dtype=np.float32) / 255.0
    alpha = np.clip(alpha + (low_a - 0.5) * 10, 0, 18)

    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgba[..., 0:3] = 252
    rgba[..., 3] = alpha.astype(np.uint8)
    dust = Image.fromarray(rgba, "RGBA")

    # 暗角：暖一点，别太脏
    y, x = np.mgrid[0:H, 0:W]
    nx = (x - W / 2) / (W / 2)
    ny = (y - H / 2) / (H / 2)
    r = np.sqrt(nx ** 2 + ny ** 2) / np.sqrt(2)
    a = np.clip((r - 0.50) / 0.50, 0, 1) ** 2 * 46
    vig = np.zeros((H, W, 4), dtype=np.uint8)
    vig[..., 0] = 90
    vig[..., 1] = 78
    vig[..., 2] = 60
    vig[..., 3] = a.astype(np.uint8)
    vig_img = Image.fromarray(vig, "RGBA").filter(ImageFilter.GaussianBlur(8))

    out = Image.alpha_composite(dust, vig_img)
    path = ROOT / "build" / "paper_texture.png"
    out.save(path)
    print("saved", path, out.size)


if __name__ == "__main__":
    main()
