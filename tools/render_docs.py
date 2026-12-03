#!/usr/bin/env python3
"""从 data/styles.json 生成三份产物，保证前端、README、样式卡永远一致：

1. references/styles/NN-slug.md   —— 单个样式的执行卡（给 agent 读）
2. README.md                       —— 仓库首页（给用户复制 prompt）
3. site/index.html                 —— 样式台（复制 + 改主题 + 看样片）

用法: python tools/render_docs.py
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "data" / "styles.json").read_text(encoding="utf-8"))
STYLES = DATA["styles"]
GROUPS = DATA["groups"]
REPO = "https://github.com/cha3343954211/mathmv_v2"

GROUP_ORDER = ["A", "B", "C", "D"]


def fill_prompt(style: dict, topic: str | None = None) -> str:
    return style["prompt"].replace("{topic}", topic or style["topic"])


def e(text: str) -> str:
    return html.escape(text, quote=True)


# --------------------------------------------------------------------------
# 1. 样式卡
# --------------------------------------------------------------------------

def style_card(s: dict) -> str:
    pal = "\n".join(
        f"| `{p['k']}` | `{p['v']}` | {p['note']} |" for p in s["palette"]
    )
    rules = "\n".join(f"{i}. {r}" for i, r in enumerate(s["rules"], 1))
    when = "\n".join(f"- ✅ {x}" for x in s["when"]) + "\n" + "\n".join(
        f"- ⛔ {x}" for x in s["avoid"]
    )
    beats = "\n".join(
        f"| {seg} | {sec} | {vis} | {aud} |" for seg, sec, vis, aud in s["beats"]
    )
    pits = "\n".join(f"- {p}" for p in s["pits"])
    prompt = fill_prompt(s)
    film = (
        f"[`out/{s['film']}`](../../out/{s['film']})（{s['durText']}，{s['lufs']} LUFS）"
        if s["film"]
        else "暂无成片（真人实拍样式，输出拍摄包）"
    )
    return f"""# {s['no']} · {s['name']} {s['en']}

> 组 {s['group']} · {GROUPS[s['group']]} ｜ 成本 {s['cost']} · 单集 {s['hours']} ｜ 典型时长 {s['dur']} ｜ {s['sound']}
> 样片：{film}

**一句话**：{s['tagline']}

## 什么时候用

{when}

## 硬规则

{rules}

## 参数

| 项 | 值 |
|---|---|
| 画幅 | {s['w']}×{s['h']} / 30 fps |
| 声音 | {s['sound']} |
| 成本 | {s['cost']} · {s['hours']} |
| 样片响度 | {s['lufs']} LUFS / 真峰值 {s['peak']} dBFS |

色板：

| Token | 值 | 用途 |
|---|---|---|
{pal}

## 结构模板

| 段 | 秒 | 画面任务 | 声音任务 |
|---|---|---|---|
{beats}

## 复制这段 Prompt

```text
{prompt}
```

把第一行 `主题：` 换成你的知识点即可；其余参数都是这条样式的默认值。

## 已知实现

`{s['code']}`

{s['codeNote']}

## 三个坑

{pits}
"""


def write_style_cards() -> None:
    out = ROOT / "references" / "styles"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.md"):
        old.unlink()
    for s in STYLES:
        (out / f"{s['no']}-{s['slug']}.md").write_text(style_card(s), encoding="utf-8")


# --------------------------------------------------------------------------
# 2. README
# --------------------------------------------------------------------------

def table_rows() -> str:
    rows = []
    for s in STYLES:
        film = f"[{s['durText']}](out/{s['film']})" if s["film"] else "未成片"
        rows.append(
            f"| [{s['no']}](references/styles/{s['no']}-{s['slug']}.md) | [**{s['name']}**](#p{s['no']}) "
            f"| {s['group']} | {s['cost']} | {s['dur']} | {s['sound']} | {film} |"
        )
    return "\n".join(rows)


def prompt_sections() -> str:
    chunks = []
    for g in GROUP_ORDER:
        items = [s for s in STYLES if s["group"] == g]
        chunks.append(f"\n### 组 {g} · {GROUPS[g]}\n")
        for s in items:
            link = (
                f"[看样片](out/{s['film']})" if s["film"] else "未成片 · 输出拍摄包"
            )
            chunks.append(
                f"""<a id="p{s['no']}"></a>
#### {s['no']} {s['name']} · {s['en']}

`成本 {s['cost']}` · `{s['dur']}` · `{s['sound']}` · {link} · [执行卡](references/styles/{s['no']}-{s['slug']}.md)

{s['tagline']}把第一行 **主题** 换掉就能用：

```text
{fill_prompt(s)}
```
"""
            )
    return "\n".join(chunks)


README_TEMPLATE = """<p align="center">
  <img src="site/assets/overview.png" alt="数学视频样式对照（15 部成片 + 1 格留白）" width="100%">
</p>

<h1 align="center">mathmv · 数学视频样式技能</h1>

<p align="center">
  <b>16 种数学视频样式</b>，15 种拍成了成片，每一种都有一条可以复制粘贴的 prompt。<br>
  给一个知识点，选一种样式，拿到拍表、Manim 工程、母带和体检报告。
</p>

<p align="center">
  <img alt="styles" src="https://img.shields.io/badge/styles-16-1A2A22">
  <img alt="manim" src="https://img.shields.io/badge/manim-0.21-3B82F6">
  <img alt="loudness" src="https://img.shields.io/badge/loudness--14%C2%B12_LUFS-F2C94C">
  <img alt="qa" src="https://img.shields.io/badge/QA-blackframe_0_%7C_freeze_0-6FCF97">
</p>

---

## 这是什么

这是一个 **agent skill**（技能包），不是一堆教程。它把「把数学命题拍成 30–90 秒视频」这件事拆成 16 种可复用的样式，每种样式都写明：

- **什么时候用 / 什么时候别用**（避免选错赛道）
- **视觉语法与参数**（色板、字号、拍长、静音、运镜次数）
- **结构模板**（几拍、每拍几秒、画面与声音各做什么）
- **一条可直接复制的 prompt**（把主题换掉即开工）
- **已落地的参考实现**（仓库里的 Manim 场景）
- **三个坑**（发布前对照，避免返工）

宿主（DSH / Claude Code / 其他读 `SKILL.md` 的工具）读根目录的 `SKILL.md` 开工；人读这份 README 复制 prompt。

已落地 15 部样式样片 + 1 个竖屏重排版 + 1 部《运镜字典》，全部 1080p30、−14±2 LUFS、真峰值 ≤ −1.0 dBFS，黑帧 0 / 卡死 0。类型覆盖：黑板、玻璃板、纸笔、平板、动画直觉、白板、涂鸦、切拼、参数、三维、分屏、分支、道具、电影科普、访谈（拍摄包）、竖屏。

## 三分钟上手

**1）装技能**（二选一，路径按你的宿主改）

```bash
# DeepSeek Harness
git clone https://github.com/cha3343954211/mathmv_v2.git ~/.dsh/skills/mathmv

# Claude Code / 其他读取 SKILL.md 的宿主
git clone https://github.com/cha3343954211/mathmv_v2.git ~/.claude/skills/mathmv
```

Windows 下对应 `C:/Users/<you>/.dsh/skills/mathmv` 与 `C:/Users/<you>/.claude/skills/mathmv`。演示片约 65 MB；只要技能本体时，保留 `SKILL.md`、`references/`、`anim/`、`build/` 即可。

**2）复制一条 prompt**（下面 16 条任选，改第一行主题）

```text
用 mathmv 技能做「08 切拼流」一集。
主题：圆的面积为什么是 πr²
规格：36 秒 · 1920×1080 · 30fps · 零口播（拟音当家）
硬约束：8→16→32→64 块刚体扇形，只平移 / 旋转 / 翻转；块边严格共线（≤1 px）；交替两色编码相邻块；极限段真静音 ≥3 s；结尾卷回圆、结论留在原地。
交付：Manim 场景 + 拟音事件表 + 320 kbps 母带 −14 LUFS；黑帧 / 卡死 0。
先给六拍拍表，我确认后再写代码。
```

**3）按确认门推进**：技能先给拍表/分镜 → 你点头 → 再写 Manim 场景 → 渲染 → 混音母带 → 九宫格 + 体检报告。不想逐步确认时，把最后一行改成「直接出片，不用等确认」。

> 在线样式台：[`site/index.html`](site/index.html) —— 卡片式浏览 16 种样式，改主题实时生成 prompt，一键复制。

![样式台：点卡片改主题，实时生成 prompt](site/assets/workbench.png)

## 16 种样式总表

| # | 样式 | 组 | 成本 | 典型时长 | 声轨 | 样片 |
|---|---|---|---|---|---|---|
@@ROWS@@

> 组 A 语言驱动 · 组 B 图形驱动 · 组 C 数据与交互 · 组 D 人格与实物。
> 样片列可直接点开播放；`未成片` 的 15 访谈对谈输出的是拍摄包，不是 Manim 工程。
>
> 另有一部不在 16 种样式里的技术对照片：[`out/ep16_camera.mp4`](out/ep16_camera.mp4)《运镜字典》——八种镜头运动拍同一个抛物线，用来给 05 / 10 选运镜；说明见 [`docs/07_运镜字典.md`](docs/07_运镜字典.md)。

## 复制即用的 Prompt

每一条都已经填好默认参数，**只改第一行「主题：」**。想要别的时长/画幅/声轨，直接改「规格」那一行；想加限制就追加到「硬约束」。

@@SECTIONS@@

## Prompt 语法

一条 prompt 只有五段，改哪一段就换什么：

| 段 | 作用 | 可改项 |
|---|---|---|
| `用 mathmv 技能做「NN 样式名」一集。` | 选样式 | 换成 01–16 任意编号；也可以写「先帮我选样式」，技能会走决策树 |
| `主题：…` | 知识点 | 一句话命题，越具体越好（带“为什么/是多少/凭什么”） |
| `规格：时长 · 画幅 · 帧率 · 声轨` | 交付形态 | 15/30/60/90 秒；1920×1080 或 1080×1920；配音 / 零口播 |
| `硬约束：…` | 该样式的命门 | 保留原文，或按你的口味加「不许运镜」「字幕必须烧录」 |
| `交付：…` + 最后一行 | 验收与确认门 | 写「直接出片」跳过确认；写「只要拍表」只做前期 |

**通用追加句**（粘在最后一行之前）：

- `节奏再慢一点，每次落笔停 1.4 s。`
- `全部中文用楷体，公式用 MathTex，不许在公式里写中文。`
- `追加一条竖屏版，复用同一段配音。`
- `把这一集拆成 3 条 15 秒竖屏切片。`

## 技能怎么工作

```
① 选样式      决策树：能看见吗 → 需要人担保吗 → 观众在哪看 → 预算
② 写拍表      一句台词 = 一拍；先量配音时长，再写动画（不许反过来）
③ 编码        仓库里的样式内核 + 单集场景；换集只改一个文件
④ 装配        build/assemble_film.py：配音 / 拟音 / BGM / 纹理 / −14 LUFS 母带
⑤ 体检        九宫格看板 + qa：黑帧 0 / 卡死 0 / 响度 / 真峰值 / 声画重叠
```

```bash
# 渲染一集（示例：切拼流）
python -m manim -r 1920,1080 --fps 30 paper/cut_rearrange.py Ep02CircleArea
# 装配（配置见 build/films/*.json）
python build/assemble_film.py build/films/ep03.json
```

依赖：Python 3.10+、Manim 0.21、ffmpeg、numpy；配音用 `edge-tts`（`zh-CN-YunxiNeural`）。BGM 通过 `MATHMV_BGM` 指定任意 wav/mp3，未设置时静音混音，不阻塞出片。

已在本仓库实测：从仓库根执行 `python -m manim -ql --fps 15 anim/ep04_parameter.py Ep04Parameter` 可直接出低清预览（`media/videos/...`）。

## 质量线

| 指标 | 线 | 检查方式 |
|---|---|---|
| 集成响度 | −14 ± 2 LUFS | `ffmpeg -af ebur128` |
| 真峰值 | ≤ −1.0 dBFS | 同上 |
| 黑帧 / 卡死 | 0 / 0 | 逐帧亮度与帧差 |
| 语义色 | 一帧只一个强调色 | 目检 + 调色板常量 |
| 顿悟静音 | ≥1.2 s（切拼流 ≥3 s） | 音频包络 + 画面帧差同时为 0 |
| 声画互补 | 屏幕文字与台词重复率 <20% | 台词表与屏幕文本对照 |

## 为什么是这些规则（证据）

| 结论 | 出处 | 落在哪条规则 |
|---|---|---|
| 词 + 图 > 纯词（中位 d≈1.67） | Mayer 2017, *JCAL*, doi:10.1111/jcal.12197 | 先画再写符号 |
| 屏幕复述口播会互相竞争 | 同上（冗余原则） | 屏幕只留符号 |
| 6 分钟注意力曲线 | Guo, Kim & Rubin 2014, *L@S* | 60–90 秒微单元 |
| 看老师“现场画”优于看成品图 | Fiorella & Mayer 2016, *JEP* 108(4) | 永不整块出现 |
| 板书的物理限速提供加工时间 | *Adv Physiol Educ* 2015 | 一句台词一次落笔 |
| 具体教具优于纯符号（N=7,237） | Carbonneau et al. 2013, *JEP* | 切拼流 / 实景道具 |
| 动态几何软件效应量 ≈1.0–1.3 | Chan & Leung 2014；GeoGebra 元分析 | 参数剧场 / 三维曲面 |

完整推导与研究笔记见 [`docs/01_样式研究.md`](docs/01_样式研究.md)、[`docs/05_样式图谱.md`](docs/05_样式图谱.md)。

## 诚实边界

- **15 访谈对谈没有成片**：需要两个人、两台机位、两支领夹麦，当前管线只输出拍摄包（问题清单 / 机位图 / 剪辑点表 / 切片脚本）。
- **02 玻璃板、13 实景道具的样片是 CG 替身**：真实感来自“被灯照亮的真人”和“真能操作的道具”，CG 版只验证语法。交付时必须标注。
- **切拼流只能证“关系”**，不能引入定义与条件；那是粉笔推演的活。
- **三维曲面与电影科普**单集 10 小时起步，没有明确需求不要开工。

## 目录

```
mathmv_v2/
├── SKILL.md                  ← 技能入口（宿主读这个）
├── AGENTS.md                 给 coding agent 的最短路径
├── references/
│   ├── 00-pipeline.md        五步流水线与命令
│   ├── 01-style-matrix.md    决策树、组合配方、成本表
│   ├── 90-prompt-grammar.md  提示词语法与追加句
│   ├── 91-qa.md              体检阈值与十六种死法
│   └── styles/01…16-*.md     16 张执行卡（含 prompt）
├── anim/ chalk/ paper/      样式内核与单集场景（Manim）
├── build/                    流水线：配音 / 时间轴 / 纹理 / 装配 / 母带 + films 配置
├── out/                      18 个视频（15 部样式样片 + 竖屏重排 + 运镜字典）+ 九宫格 + 体检 + 图谱
├── site/                     样式台（改主题、复制 prompt、看样片）
├── docs/                     原始研究文档（01–07）
├── data/styles.json          16 种样式的单一数据源
└── tools/render_docs.py      由数据源重新生成 README / 样式卡 / 前端
```

改完 `data/styles.json` 跑一次 `python tools/render_docs.py`，三处产物同步更新。

## 许可与致谢

样式语法受益于 3Blue1Brown（动画直觉）、Numberphile（实物与访谈）、Vi Hart（涂鸦）、RSA Animate（白板）与无字证明传统。研究引用见 `docs/`。代码与文档可自由用于教学。
"""


def write_readme() -> None:
    body = README_TEMPLATE.replace("@@ROWS@@", table_rows()).replace(
        "@@SECTIONS@@", prompt_sections()
    )
    (ROOT / "README.md").write_text(body, encoding="utf-8")


# --------------------------------------------------------------------------
# 3. 前端
# --------------------------------------------------------------------------

SITE_TEMPLATE = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>mathmv · 16 种数学视频样式 · 复制即用的 Prompt</title>
<style>
  :root{
    --bg:#0b0d11; --bg2:#11151b; --card:#151a22; --line:#242c38;
    --ink:#eef2f7; --dim:#8b97a8; --gold:#f2c94c; --cyan:#56ccf2; --green:#6fcf97;
    --red:#eb5757;
  }
  *{box-sizing:border-box}
  html,body{margin:0;padding:0;background:var(--bg);color:var(--ink);
    font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
    -webkit-font-smoothing:antialiased}
  a{color:inherit}
  .wrap{max-width:1440px;margin:0 auto;padding:0 32px}
  header{padding:60px 0 26px;border-bottom:1px solid var(--line)}
  .kicker{font-size:13px;letter-spacing:.22em;color:var(--gold);text-transform:uppercase}
  h1{font-family:"Songti SC","Noto Serif SC",Georgia,serif;font-size:54px;line-height:1.08;
     margin:14px 0 12px;letter-spacing:-.01em}
  h1 em{font-style:normal;color:var(--gold)}
  .sub{color:var(--dim);font-size:16px;line-height:1.75;max-width:820px}
  .install{margin-top:22px;display:flex;gap:10px;flex-wrap:wrap;align-items:center}
  .install code{background:#141a22;border:1px solid var(--line);color:#9fb0c6;
    padding:7px 11px;border-radius:8px;font-size:12.5px}
  .steps{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
  .steps span{font-size:12.5px;color:var(--dim);border:1px solid var(--line);
    border-radius:999px;padding:6px 12px}
  .steps b{color:var(--gold);font-weight:600;margin-right:6px}
  .stats{display:flex;gap:40px;margin-top:26px;flex-wrap:wrap}
  .stat b{display:block;font-size:26px;font-weight:600;letter-spacing:-.02em}
  .stat span{font-size:12px;color:var(--dim);letter-spacing:.12em}
  .bar{position:sticky;top:0;z-index:20;background:rgba(11,13,17,.94);
       backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
  .bar .inner{display:flex;gap:14px;align-items:center;padding:13px 0;flex-wrap:wrap}
  .chips{display:flex;gap:8px;flex-wrap:wrap}
  .chip{border:1px solid var(--line);background:transparent;color:var(--dim);
        padding:7px 14px;border-radius:999px;font-size:13px;cursor:pointer;transition:.18s}
  .chip:hover{color:var(--ink);border-color:#3a4658}
  .chip[aria-pressed="true"]{background:var(--ink);color:#0b0d11;border-color:var(--ink)}
  .grow{flex:1}
  input[type=search]{background:var(--card);border:1px solid var(--line);color:var(--ink);
    padding:8px 14px;border-radius:10px;font-size:14px;min-width:210px;outline:none}
  input[type=search]:focus{border-color:#3f7fd4}
  main{padding:32px 0 80px}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:22px}
  .card{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden;
        cursor:pointer;transition:transform .18s ease,border-color .18s,box-shadow .18s;
        display:flex;flex-direction:column}
  .card:hover{transform:translateY(-3px);border-color:#3a4658;
              box-shadow:0 18px 40px -20px rgba(0,0,0,.9)}
  .thumb{position:relative;aspect-ratio:16/9;background:#05070a;overflow:hidden}
  .thumb img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;display:block;
             filter:saturate(1.02) contrast(1.02);z-index:0}
  .badge{position:absolute;z-index:2;top:10px;left:10px;background:rgba(8,10,14,.82);
         border:1px solid var(--line);color:var(--gold);font-size:12px;letter-spacing:.1em;
         padding:4px 9px;border-radius:8px}
  .cost{position:absolute;z-index:2;top:10px;right:10px;font-size:11px;padding:4px 9px;border-radius:8px;
        background:rgba(8,10,14,.82);border:1px solid var(--line);color:var(--dim)}
  .cost.low{color:var(--green)} .cost.mid{color:var(--gold)} .cost.high{color:var(--red)}
  .card .thumb::after{content:"复制 Prompt";position:absolute;inset:0;display:grid;place-items:center;
    font-size:14px;letter-spacing:.14em;color:#0b0d11;background:rgba(242,201,76,.88);opacity:0;
    transition:opacity .18s;z-index:1}
  .card:hover .thumb::after{opacity:1}
  .body{padding:16px 18px 18px;display:flex;flex-direction:column;gap:8px;flex:1}
  .row1{display:flex;align-items:baseline;gap:10px}
  .name{font-family:"Songti SC","Noto Serif SC",Georgia,serif;font-size:21px;letter-spacing:.01em}
  .dur{margin-left:auto;font-size:12px;color:var(--dim);font-variant-numeric:tabular-nums}
  .note{font-size:13.5px;color:var(--dim);line-height:1.6}
  .tags{display:flex;gap:6px;flex-wrap:wrap;margin-top:2px}
  .tag{font-size:11px;color:#9fb0c6;background:#1b2230;border:1px solid #26303f;
       padding:3px 8px;border-radius:6px}
  .card.soon{cursor:default;border-style:dashed}
  .card.soon:hover{transform:none;box-shadow:none;border-color:var(--line)}
  .card.soon .thumb::after{content:"输出拍摄包";background:rgba(139,151,168,.85)}
  .soon-body{aspect-ratio:16/9;display:grid;place-content:center;gap:8px;text-align:center;
             background:repeating-linear-gradient(45deg,#0d1117,#0d1117 10px,#0f141b 10px,#0f141b 20px)}
  .soon-body b{font-size:18px;color:#4d5a6d}
  .soon-body span{font-size:12.5px;color:#3d4756}

  dialog{border:none;padding:0;background:transparent;max-width:min(900px,94vw);width:100%}
  dialog::backdrop{background:rgba(4,6,9,.86);backdrop-filter:blur(6px)}
  .panel{background:var(--bg2);border:1px solid var(--line);border-radius:16px;overflow:hidden}
  .phead{padding:22px 24px 14px;border-bottom:1px solid var(--line);position:relative}
  .ptitle{font-family:"Songti SC","Noto Serif SC",Georgia,serif;font-size:26px;margin:0 0 6px}
  .pmeta{font-size:13px;color:var(--dim);line-height:1.7}
  .pmeta b{color:var(--ink);font-weight:600}
  .x{position:absolute;top:16px;right:16px;background:rgba(8,10,14,.9);border:1px solid var(--line);
     color:var(--ink);width:34px;height:34px;border-radius:9px;cursor:pointer;font-size:18px;line-height:1}
  .pbody{padding:18px 24px 24px}
  .field{display:flex;gap:10px;align-items:center;margin-bottom:12px;flex-wrap:wrap}
  .field label{font-size:13px;color:var(--dim)}
  .field input{flex:1;min-width:220px;background:#0f141b;border:1px solid var(--line);
    color:var(--ink);padding:10px 12px;border-radius:9px;font-size:14px;outline:none}
  .field input:focus{border-color:#3f7fd4}
  textarea{width:100%;min-height:220px;background:#0f141b;border:1px solid var(--line);
    color:#d7e0ec;padding:14px 16px;border-radius:11px;font-size:13px;line-height:1.75;
    font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;resize:vertical;outline:none}
  textarea:focus{border-color:#3f7fd4}
  .pfoot{display:flex;gap:10px;align-items:center;margin-top:14px;flex-wrap:wrap}
  .btn{border:1px solid var(--line);background:var(--ink);color:#0b0d11;padding:10px 18px;
    border-radius:9px;font-size:13px;cursor:pointer;transition:.18s}
  .btn:hover{opacity:.88}
  .btn.ghost{background:transparent;color:var(--dim)}
  .btn.ghost:hover{color:var(--ink);border-color:#3a4658}
  .hint{font-size:12px;color:var(--dim);margin-left:auto}
  footer{border-top:1px solid var(--line);padding:26px 0 60px;color:var(--dim);font-size:13px;line-height:1.8}
  footer code{color:#9fb0c6;background:#141a22;padding:2px 6px;border-radius:5px;font-size:12px}
  @media (max-width:720px){
    h1{font-size:32px} .wrap{padding:0 18px} header{padding:38px 0 20px}
    .stats{gap:22px}
  }
</style>
</head>
<body>

<header>
  <div class="wrap">
    <div class="kicker">mathmv · Math Video Styles</div>
    <h1>十六种样式，<em>十六条 Prompt</em></h1>
    <p class="sub">点任意卡片改主题，实时生成可直接粘贴的 prompt。每条都已填好该样式的默认参数（时长、画幅、声轨、母带、确认门）；demo 全部 1080p30、−14±2 LUFS、黑帧 0 / 卡死 0。</p>
    <div class="install">
      <code>git clone https://github.com/cha3343954211/mathmv_v2.git ~/.dsh/skills/mathmv</code>
      <code>~/.claude/skills/mathmv</code>
    </div>
    <div class="steps">
      <span><b>1</b> 克隆到 skills 目录</span>
      <span><b>2</b> 点卡片，改主题</span>
      <span><b>3</b> 复制 prompt 粘给 agent</span>
    </div>
    <div class="stats">
      <div class="stat"><b>16</b><span>样式</span></div>
      <div class="stat"><b>15</b><span>已成片</span></div>
      <div class="stat"><b>−14±2</b><span>LUFS</span></div>
      <div class="stat"><b>0</b><span>黑帧 / 卡死</span></div>
    </div>
  </div>
</header>

<div class="bar">
  <div class="wrap inner">
    <div class="chips" id="chips"></div>
    <div class="grow"></div>
    <input type="search" id="q" placeholder="搜索样式 / 标签 / 适用场景…" aria-label="搜索">
  </div>
</div>

<main class="wrap">
  <div class="grid" id="grid"></div>
</main>

<footer>
  <div class="wrap">
    <p>卡片与 prompt 由 <code>data/styles.json</code> 生成；样式说明见 <a href="../references/01-style-matrix.md">样式矩阵</a>，
    执行卡在 <a href="../references/styles/">references/styles/</a>，研究笔记在 <a href="../docs/">docs/</a>。</p>
    <p>第 15 种「访谈对谈」需要真人实拍，当前管线只输出拍摄包；02 玻璃板与 13 实景道具的样片是 CG 替身，已在交付说明中标注。</p>
    <p>提示：本页是静态文件。本地直接打开，或部署到 GitHub Pages；在 GitHub 上点开 <code>site/index.html</code> 只会看到源码视图。</p>
  </div>
</footer>

<dialog id="dlg">
  <div class="panel">
    <div class="phead">
      <button class="x" id="close" aria-label="关闭">×</button>
      <h2 class="ptitle" id="ptitle"></h2>
      <div class="pmeta" id="pmeta"></div>
    </div>
    <div class="pbody">
      <div class="field">
        <label for="topic">主题</label>
        <input id="topic" type="text" placeholder="把知识点写在这里">
        <button class="btn ghost" id="reset">还原示例</button>
      </div>
      <textarea id="prompt" spellcheck="false"></textarea>
      <div class="pfoot">
        <button class="btn" id="copy">复制 Prompt</button>
        <a class="btn ghost" id="film" href="#" target="_blank" rel="noopener" style="text-decoration:none">看样片</a>
        <a class="btn ghost" id="card" href="#" target="_blank" rel="noopener" style="text-decoration:none">执行卡</a>
        <span class="hint" id="hint"></span>
      </div>
    </div>
  </div>
</dialog>

<script>
const STYLES = @@DATA@@;

const GROUPS = [["all","全部"],["A","A 语言驱动"],["B","B 图形驱动"],["C","C 数据与交互"],["D","D 人格与实物"]];
let state = { g:"all", q:"" };
const grid = document.getElementById("grid");
const chips = document.getElementById("chips");

GROUPS.forEach(([k,label]) => {
  const b = document.createElement("button");
  b.className = "chip"; b.textContent = label; b.dataset.k = k;
  b.setAttribute("aria-pressed", k === "all");
  b.onclick = () => { state.g = k;
    [...chips.children].forEach(c => c.setAttribute("aria-pressed", c.dataset.k === k));
    render(); };
  chips.appendChild(b);
});

document.getElementById("q").addEventListener("input", e => {
  state.q = e.target.value.trim().toLowerCase(); render();
});

function costClass(c){ return c === "低" ? "low" : c === "中" ? "mid" : c === "高" ? "high" : ""; }

function apply(){
  let out = STYLES.filter(r => state.g === "all" || r.group === state.g);
  if (state.q){
    out = out.filter(r => (r.no + " " + r.name + " " + r.en + " " + r.tagline + " " +
      r.tags.join(" ") + " " + r.when.join(" ")).toLowerCase().includes(state.q));
  }
  return out;
}

function card(r){
  const el = document.createElement("article");
  el.className = "card" + (r.status === "ready" ? "" : " soon");
  const thumb = r.poster
    ? `<div class="thumb"><img src="assets/${r.poster}" alt="${r.name} 画面" loading="lazy">
         <span class="badge">${r.no}</span>
         <span class="cost ${costClass(r.cost)}">${r.cost === "—" ? "—" : r.cost + "成本"}</span></div>`
    : `<div class="soon-body"><b>尚未成片</b><span>需要相机 · 两个人 · 双机位</span></div>`;
  el.innerHTML = `${thumb}
    <div class="body">
      <div class="row1"><span class="name">${r.name}</span><span class="dur">${r.durText}</span></div>
      <div class="note">${r.tagline}</div>
      <div class="tags">${r.tags.map(t => `<span class="tag">${t}</span>`).join("")}</div>
    </div>`;
  el.onclick = () => open(r);
  return el;
}

function render(){
  const list = apply();
  grid.innerHTML = "";
  const frag = document.createDocumentFragment();
  list.forEach(r => frag.appendChild(card(r)));
  grid.appendChild(frag);
}

const dlg = document.getElementById("dlg");
const ta = document.getElementById("prompt");
const topic = document.getElementById("topic");
let current = null;

function fill(r, t){
  return r.prompt.replace("{topic}", t && t.trim() ? t.trim() : r.topic);
}

function open(r){
  current = r;
  document.getElementById("ptitle").textContent = `${r.no} · ${r.name} · ${r.en}`;
  document.getElementById("pmeta").innerHTML =
    `<b>${r.durText}</b> · ${r.w}×${r.h} · 成本 ${r.cost} · ${r.sound}` +
    (r.status === "ready" ? ` · 样片 <b>${r.lufs} LUFS</b> / 峰值 ${r.peak} dBFS` : " · 未成片（输出拍摄包）");
  topic.value = r.topic;
  ta.value = fill(r, r.topic);
  const film = document.getElementById("film");
  if (r.film){ film.href = "../out/" + r.film; film.style.display = ""; }
  else { film.style.display = "none"; }
  document.getElementById("card").href = "../references/styles/" + r.no + "-" + r.slug + ".md";
  document.getElementById("hint").textContent = "";
  dlg.showModal();
}

topic.addEventListener("input", () => { if (current) ta.value = fill(current, topic.value); });
document.getElementById("reset").onclick = () => {
  if (!current) return;
  topic.value = current.topic; ta.value = fill(current, current.topic);
};
document.getElementById("copy").onclick = async () => {
  const text = ta.value;
  try {
    await navigator.clipboard.writeText(text);
    document.getElementById("hint").textContent = "已复制，去对话里粘贴即可";
  } catch (err) {
    ta.select(); document.execCommand("copy");
    document.getElementById("hint").textContent = "已复制（兼容模式）";
  }
};
document.getElementById("close").onclick = () => dlg.close();
dlg.addEventListener("click", e => { if (e.target === dlg) dlg.close(); });
document.addEventListener("keydown", e => { if (e.key === "Escape" && dlg.open) dlg.close(); });

render();
</script>
</body>
</html>
"""


def site_payload() -> str:
    keys = ["no", "slug", "name", "en", "group", "tagline", "cost", "dur", "durText",
            "sound", "film", "poster", "w", "h", "lufs", "peak", "status", "tags",
            "when", "prompt", "topic"]
    slim = [{k: s[k] for k in keys} for s in STYLES]
    return json.dumps(slim, ensure_ascii=False, indent=1)


def write_site() -> None:
    (ROOT / "site" / "index.html").write_text(
        SITE_TEMPLATE.replace("@@DATA@@", site_payload()), encoding="utf-8"
    )


# --------------------------------------------------------------------------
# 4. 样式矩阵（组合与决策树）
# --------------------------------------------------------------------------

MATRIX = """# 样式矩阵 · 16 种样式怎么选

> 单一数据源：`data/styles.json`。每张执行卡在 `references/styles/`。

## 四个坐标

| 轴 | 取值 | 决定了什么 |
|---|---|---|
| 推进介质 | 语言 / 图形 / 数据 / 人格 | 观众靠什么跟上你 |
| 是否出镜 | 真人 / 只有手 / 无人 | 信任感 vs 制作成本 |
| 时间结构 | 3 秒钩子 / 90 秒微单元 / 6–9 分钟正片 / 长访谈 | 留存曲线 |
| 语言依赖 | 中文台词 / 符号为主 / 零语言 | 能否静音、能否跨语言 |

## 决策树

```
拿到一个知识点
│
├─ 它能被"看见"吗？
│   ├─ 可重排的图形关系（面积/体积/和）…… 08 切拼流
│   ├─ 随参数连续变化（函数族/轨迹）……… 09 参数剧场
│   ├─ 看不见的结构（高维/场/复平面）…… 05 动画直觉流 → 10 三维曲面
│   └─ 只能靠符号推进（定义/证明/反例）…… 往下
│
├─ 需要"人"来担保吗？（争议、动机、故事）
│   ├─ 需要 ……………………………………… 14 电影科普 / 15 访谈 / 13 实景道具
│   └─ 不需要 ……………………………………… 往下
│
├─ 观众在哪看？
│   ├─ 手机信息流（静音、3 秒决策）……… 16 竖屏钩子（外层）+ 内层任意
│   ├─ 电脑/课堂（能停能回看）……………… 01 黑板 / 02 玻璃板 / 04 平板录屏
│   └─ 想要"过程感"……………………………… 03 纸笔 / 06 白板动画 / 07 速写
│
└─ 产能预算？
    ├─ ≤3 小时/集 …… 04 平板录屏、06 白板、08 切拼流
    ├─ 1–2 天 ………… 01 粉笔推演、09 参数剧场、11 分屏对照
    └─ ≥1 周 ………… 05 动画直觉流、10 三维曲面、14 电影科普
```

## 成本与产能

| 样式 | 最小装备 | 单集工时 | 一周产能 |
|---|---|---|---|
| 01 粉笔推演 | 一套 Manim 工程 | 3 h | 3–4 集（脚本复用） |
| 02 玻璃板 | 玻璃 + 补光 + 镜像（或 CG 替身） | 2.5 h | 2 集 |
| 03 纸笔 | 俯拍支架 + 手机（或版式复用） | 2 h | 3 集 |
| 04 平板录屏 | 白底版式 + 三支笔色 | 1 h | 6–10 集 |
| 05 动画直觉 | Manim + 分镜 + 配音 | 20–80 h | 一月一集 |
| 06 白板 | 手部矢量 + 马克笔 | 3 h | 3 集 |
| 07 速写 | 抖动线条库 | 2 h | 3 集 |
| 08 切拼 | 几何内核 + 拟音库 | 2 h | 3 集 |
| 09 参数剧场 | 坐标系 + ValueTracker | 3 h | 2–3 集 |
| 10 三维曲面 | Manim 3D | 10–30 h | 一月一集 |
| 11 分屏 | 两条版式轨 | 4 h | 2 集 |
| 12 互动分支 | 分支表 + 主线 | 6 h × 支线 | 一条支线/天 |
| 13 实景道具 | 桌面 + 道具 + 微距 | 4 h | 2 集 |
| 14 电影科普 | 调色 + 场景 + 配乐 | 3–5 天 | 两周一集 |
| 15 访谈 | 双机位 + 领夹麦 | 半天 | 一周两集 |
| 16 竖屏钩子 | 4.5×8 版式 + 烧字幕 | 1 h | 6–10 条 |

## 五种跨样式配方

| 配方 | 结构 | 为什么有效 | 成本 |
|---|---|---|---|
| 钩子 × 推导 | 前 3 秒竖屏钩子（16）→ 横屏粉笔推导（01） | 信息流负责拉人，横屏负责讲透 | ★★ |
| 变 × 不变 | 先拖滑块看变化（09）→ 再切开重排证明"什么没变"（08） | 动态建立直觉，刚体变换锁定结论 | ★★ |
| 问 × 答 | 真人提问与停顿（15）→ 动画回答（05） | 人格提供动机，动画提供结构 | ★★★★ |
| 手 × 屏 | 手里摆硬币（13）→ 屏幕同步计数（09） | 实物给锚点，屏幕给精度 | ★★★ |
| 双证并置 | 左黑板推代数（01）/ 右平板画几何（04），同一节拍（11） | 空间邻近原则，减少来回扫视 | ★★★ |

## 选择矩阵：两种最常用样式互斥在哪

| 内容特征 | 01 粉笔推演 | 08 切拼流 |
|---|---|---|
| 需要定义、符号、推导链 | ● | ○ |
| 面积 / 体积 / 重排型证明 | ○ | ● |
| 不等式与极值 | ● | ◐ |
| 高维、连续场、概率分布 | ✕ | ✕ |
| 需要静音播放 / 跨语言 | ◐ | ● |
| 单集成本 | 约 3 h | 约 2 h |

● 首选　◐ 可用　○ 不推荐　✕ 都不适合
"""


def write_matrix() -> None:
    (ROOT / "references" / "01-style-matrix.md").write_text(MATRIX, encoding="utf-8")


def main() -> None:
    write_style_cards()
    write_readme()
    write_site()
    write_matrix()
    print("generated:",
          len(STYLES), "style cards,",
          (ROOT / "README.md").stat().st_size, "bytes README,",
          (ROOT / "site" / "index.html").stat().st_size, "bytes site")


if __name__ == "__main__":
    main()
