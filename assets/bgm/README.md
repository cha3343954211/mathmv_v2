# BGM 放这里

本仓库不附带 BGM 音频（版权与体积原因）。三种用法：

1. **不配 BGM**：什么都不用做。装配器会静音铺底，不阻塞出片。
2. **放默认文件**：把任意 wav/mp3 命名为 `ambient_piano.wav` 放进本目录。
3. **指定路径**：设置环境变量 `MATHMV_BGM=/path/to/your_bgm.wav`。

要求：纯音乐、无强节奏、约 −21 dBFS 的衬底电平；顿悟段由 `bgm_silence` 整段撤掉。
