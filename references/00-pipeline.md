# 00 · 流水线：从台词到母带

> 目标：任何一集都能用「台词 → 配音 → 拍点 → 渲染 → 母带 → 体检」六步复现，换集只改一个场景文件。

## 1. 环境

| 依赖 | 版本 | 检查 |
|---|---|---|
| Python | 3.10+（本项目实测 3.12.4） | `python -V` |
| Manim | 0.21 | `python -c "import manim; print(manim.__version__)"` |
| ffmpeg / ffprobe | 任意近期版本 | `ffmpeg -version` |
| numpy | 1.24+ | `python -c "import numpy; print(numpy.__version__)"` |
| edge-tts（有声样式） | 最新 | `python -c "import edge_tts"` |
| BGM（可选） | wav/mp3 | 环境变量 `MATHMV_BGM` |

Manim 在 Windows 需要 LaTeX（公式）与 `KaiTi` 字体（中文）。没有 LaTeX 时，把 `MathTex` 换成 `Text(..., font="Cambria Math")` 的降级版本，但交付前要说明。

## 2. 目录职责

```
anim/         动画直觉、白板、涂鸦、竖屏、纸笔、道具、分支、玻璃板、三维、平板、分屏、电影
chalk/        粉笔推演：chalk_core.py（三色 / 笔尖 / 拍点）+ ep01_derivative.py
paper/        切拼流：paper_core.py（纸面 / 刚体扇形 / 无缝梳形）+ cut_rearrange.py
build/        流水线：配音、时间轴、纹理、装配、母带；films/ 是每部片的声音配置
out/          成片、九宫格、体检报告、样式图谱
docs/         研究文档（为什么这么做）
data/         16 种样式的单一数据源
tools/        render_docs.py（由数据源生成 README / 样式卡 / 前端）
```

## 3. 五步命令

### 3.1 粉笔推演（EP.01，13 拍）

```bash
python build/vo_build.py                                                     # 台词 → 配音 → build/timing.json
python -m manim -r 1920,1080 --fps 30 chalk/ep01_derivative.py Ep01Derivative # 渲染（拍点对齐）
python build/make_texture.py && python build/assemble.py                     # 黑板纹理 + 混音 + 母带
```

### 3.2 切拼流（EP.02，零口播）

```bash
python -m manim -r 1920,1080 --fps 30 paper/cut_rearrange.py Ep02CircleArea  # 渲染并写出 build/ep02_events.json
python build/make_paper_texture.py && python build/assemble_ep02.py          # 纸纹 + 拟音 + 母带
```

### 3.3 任意一集（通用装配器）

```bash
# 有声：先做配音 → 生成 timing → 渲染 → 装配
python build/vo_ep03.py
python -m manim -r 1920,1080 --fps 30 anim/ep03_wave.py Ep03Wave
python build/make_film_configs.py
python build/assemble_film.py build/films/ep03.json
```

`build/assemble_film.py` 是通用装配器：读一个 JSON 配置，负责配音对位、拟音事件、BGM 与静音窗、纹理叠加、fade、−14 LUFS 母带、H.264/AAC 输出。

### 3.4 新增一集的顺序

1. 复制 `build/vo_ep03.py` → `build/vo_epNN.py`，改 `BEATS`（一句台词一条）。
2. 运行它，得到 `build/vo_epNN/bXX.mp3` 与 `build/timing_epNN.json`。
3. 复制一个场景（同样式），改 `TIMING` 与拍内动作，类名换成 `EpNNTopic`。
4. 渲染 → 写 `build/films/epNN.json` → `assemble_film.py`。
5. 九宫格 + 体检 + 记录实测值。

**不允许**先写动画再配音：拍长必须由配音物理时长决定。

## 4. `timing_epNN.json` 结构

```json
{
  "voice": "zh-CN-YunxiNeural",
  "rate": "-5%",
  "pitch": "-2Hz",
  "lead": 0.25,
  "tail": 0.45,
  "preroll": 0.35,
  "post": 0.8,
  "total": 35.3,
  "beats": [
    {"id": "b01", "text": "…", "file": "build/vo_ep03/b01.mp3",
     "vo": 3.384, "start": 0.3, "dur": 4.084, "speech_at": 0.55}
  ]
}
```

| 字段 | 含义 |
|---|---|
| `vo` | 该拍配音的物理时长（ffprobe 实测） |
| `start` | 该拍在成片时间轴上的起点 |
| `dur` | 该拍占用的总时长（含停顿） |
| `speech_at` | 配音在成片时间轴上的绝对入点（装配器用它对位） |
| `preroll/post` | 片头起手与片尾留白 |

场景侧用 `anim/base.py` 的 `TimedScene.beat("b07")` 包住每一拍：动画慢了会在 `tear_down` 打印 `late` 列表，直接定位是哪一拍超时。

## 5. `films/epNN.json` 结构

```json
{
  "video": "media/videos/ep03_wave/1080p30/Ep03Wave.mp4",
  "out": "out/ep03_wave.mp4",
  "mix_wav": "build/mix_ep03.wav",
  "voice": [{"file": "build/vo_ep03/b01.mp3", "at": 0.55}],
  "events": "build/ep02_events.json",
  "texture": "build/board_texture.png",
  "bgm_gain": 0.1,
  "bgm_silence": [[24.0, 27.2]],
  "target_lufs": -14.5,
  "limiter": 0.85,
  "fade_in": 0.35,
  "fade_out": 0.6
}
```

| 字段 | 说明 |
|---|---|
| `voice` | 配音文件 + 绝对入点（来自 timing 的 `speech_at`） |
| `events` | 拟音事件表（场景渲染时写出），支持 `tick/slide/drag/click/whoosh/clink/silent_start/silent_end` |
| `texture` | 叠加的板面/纸纹 PNG（可选） |
| `bgm_silence` | 真静音区间，单位秒；`[start, end]` |
| `limiter` | 软限幅天花板（0.85 ≈ −1.4 dBFS 余量） |

## 6. BGM 与素材

- `MATHMV_BGM=/path/to/bgm.wav` 指定衬底；未设置时读 `assets/bgm/ambient_piano.wav`；两者都没有就用静音混音，**不阻塞出片**。
- 噪声型拟音（切、滑、纸）编码用 **AAC 320 kbps**；192 kbps 会让瞬态峰值抬高约 4 dB。
- 限幅不要硬饱和：`tanh` 平顶会让编码器振铃，峰值反而更高。用软限幅 + 迭代归一到 −14.5。

## 7. 排错

| 症状 | 原因 | 处理 |
|---|---|---|
| `FileNotFoundError: build/timing_ep03.json` | 还没跑配音 | 先运行对应的 `vo_epNN.py` |
| 中文变方框 | 字体缺失 | `Text(font="KaiTi")`；Windows 自带，Linux 装 `fonts-arphic-ukai` |
| `Latex error` | MathTex 里混了中文 | 中文用 `Text`，公式用 `MathTex`，`VGroup` 拼 |
| 渲染出界 | 没守安全区 | 横屏 `x∈[−6.2,6.2]`、`y∈[−3.4,3.4]`；竖屏 `frame_width=4.5` |
| 声音对不上 | 用了预估时长 | 用 `speech_at`，不要用 `start` |
| 响度上不去 | 硬限幅压平 | 降 `limiter` 到 0.8，迭代归一目标 −14.5 |
| 一帧黑 | 转场先撤后上 | 交叉溶解重叠 ≥0.2 s |
| 竖屏被裁 | 只改了宽度 | 同时改 `frame_width` 与 `frame_height` |

## 8. 一稿多版

同一份 `timing_ep14.json` 可以出横版与竖版：只换场景文件与画幅，配音、混音、体检全部复用。
竖版代价：字号整体降 30%，版面压到 `y∈[3.05, −2.70]`，底部 12% 留给手机 UI。
