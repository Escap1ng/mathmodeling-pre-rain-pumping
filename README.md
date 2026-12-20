<div align="center">

# 基于滞后降雨回归与区间鲁棒优化的日月湖排水调度研究

**数学建模竞赛 B 题 · 论文展示与可复现实现**

[![论文](https://img.shields.io/badge/论文-PDF-2f6feb?style=flat-square)](paper/paper.pdf)
![版式](https://img.shields.io/badge/28%20页-12%20图%20·%2010%20表-555555?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![LaTeX](https://img.shields.io/badge/LaTeX-XeLaTeX-008080?style=flat-square)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)
![匿名](https://img.shields.io/badge/展示-匿名版本-8b949e?style=flat-square)

</div>

强降雨来临前如何安排泵站开停，使未来 8 小时逐时水位始终处于 `[-4, 10]` cm 且总费用最低；当初始水位与雨量预报存在区间误差时，又该如何保证对所有误差组合硬可行。本文用三个递进模型回答该问题，全部数值结果、图件与论文均可由本仓库代码复现。

## 核心结果

| 问题 | 模型 | 方法与验证 | 关键结论 |
| --- | --- | --- | --- |
| 问题一 | 滞后降雨-水位回归（模型 I） | 无截距最小二乘；乙场开环递推；重抽样探针量化读数噪声下限 | β₁=0.1984、β₂=0.0997 cm/mm，R²=0.9877；乙场预测 MAE=0.0819 cm |
| 问题二 | 全枚举 0-1 泵调度（模型 II） | 256 方案全枚举、独立 MILP 求解与结构性下界三重验证 | 最迟首泵第 5 小时；最低费用 28 元（第 1–2 小时连开） |
| 问题三 | 角点情景区间鲁棒调度（模型 III） | 角点归约 + 双包络约束；全域枚举、双场景 MILP、20000 组蒙特卡洛 | 93/256 方案鲁棒可行，最低 48 元；推荐第 2–4 小时连开，最坏安全余量 1.93 cm |

## 论文

- [paper/paper.pdf](paper/paper.pdf)：完整论文（28 页，12 图，10 表，8 篇参考文献）
- [problem.md](problem.md)：匿名化题意重述与数据表
- [paper/paper.docx](paper/paper.docx)：Word 版
- [paper/paper.tex](paper/paper.tex)：LaTeX 源码
- [paper/abstract.txt](paper/abstract.txt)：摘要纯文本

## 图表精选

| 整体技术路线 | 问题一：回归拟合平面与逐时残差 |
| :---: | :---: |
| ![整体技术路线](figures/png/fig1_problem_flow.png) | ![回归拟合平面与逐时残差](figures/png/fig2_q1_fit_resid.png) |
| **问题二：三套方案开泵时序与费用对照** | **问题三：推荐方案 C 的双包络轨迹** |
| ![三套方案开泵时序与费用对照](figures/png/fig7_q2_gantt.png) | ![推荐方案 C 的双包络轨迹](figures/png/fig9_q3_envelope.png) |
| **鲁棒代价：28 元至 48 元的费用增量** | **全枚举方案空间：总费用与最坏安全余量** |
| ![鲁棒代价瀑布图](figures/png/fig11_robust_price.png) | ![全枚举方案空间散点](figures/png/fig12_scheme_space.png) |

全部 12 张图见 [figures/png](figures/png)（300 DPI 位图）与 [figures/pdf](figures/pdf)（矢量图）。

## 仓库结构

```text
.
├── problem.md            匿名化题意重述与数据表
├── paper/                论文 PDF / Word / LaTeX 源码、摘要与 Word 生成脚本
├── code/                 计算、验证与绘图脚本及结果 JSON
│   ├── common.py         数据、常量、SEED=42 与公共函数
│   ├── q1.py             问题一：回归与乙场开环预测
│   ├── q1_probe.py       问题一：L1 对比与读数噪声探针
│   ├── q2.py             问题二：全枚举调度
│   ├── q2_sensitivity.py 问题二：参数置信区间敏感性
│   ├── q3.py             问题三：区间鲁棒调度与蒙特卡洛复核
│   ├── plot_style.py     统一绘图样式
│   ├── fig1_flow.py      图 1 技术路线
│   └── make_figures.py   图 2–12 数据图
└── figures/
    ├── png/              12 张 300 DPI 位图
    └── pdf/              12 张矢量图
```

## 复现

```bash
pip install -r code/requirements.txt

# 计算（q2/q3/q2_sensitivity 通过 common.load_beta() 读取 q1_results.json，须先运行 q1.py）
cd code
python q1.py && python q1_probe.py && python q2.py && python q2_sensitivity.py && python q3.py

# 绘图（输出至 ../figures/png 与 ../figures/pdf）
python fig1_flow.py && python make_figures.py

# 论文（在 paper/ 下运行 xelatex 两遍）
cd ../paper
xelatex -interaction=nonstopmode paper.tex
```

Word 版另需 `pypandoc` 与 `python-docx`，在 `paper/` 下依次运行 `make_word_tex.py`、用 pypandoc 将 `paper_word.tex` 转为 `paper.docx`、再运行 `restyle_word.py`。

## 说明

- 本仓库为匿名展示版本，不包含作者姓名、学校或联系方式。
- 数据取自题目给定观测与预报；所有含随机性的步骤统一使用 `common.py` 中的 `SEED=42`，重跑结果与 `code/*_results.json` 一致。
- 论文中的公式编号、图注与数值均由上述脚本实际输出生成。
- 本仓库采用 [MIT 许可证](LICENSE)。
