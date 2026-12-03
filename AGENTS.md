# AGENTS.md

本仓库是一个 agent skill，名字叫 **mathmv**。入口是根目录的 **`SKILL.md`**：先读它，再按其中「0. 开工前先做三件事」执行。

给 agent 的最短路径：

1. 读 `SKILL.md` —— 选样式、拍表、编码、装配、体检的规则与红线。
2. 读 `references/styles/NN-*.md` —— 目标样式的硬规则、色板、拍表模板、prompt、参考实现与三个坑。
3. 用户给了主题就直接按执行卡的 prompt 开工；没给样式就先走 `references/01-style-matrix.md` 的决策树。

约定：

- **改数据不改产物**：`README.md`、`references/styles/*.md`、`site/index.html` 都由 `data/styles.json` 生成；改完跑 `python tools/render_docs.py`。
- **换集只改一个场景文件**：不要改 `anim/base.py`、`chalk/chalk_core.py`、`paper/paper_core.py` 这些内核。
- **先拍表再写代码**：除非用户明确要求「直接出片」。
- **交付要说限制**：CG 替身、未成片、只能证关系，都要在交付说明里写明。
