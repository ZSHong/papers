# 许愿式超车 · Wishful Overtaking

> **以代际入口为赌注、以非对称窗口为契约** —— 《许愿式计算》系列第 3 篇，2008–2018 反事实战略推演，附可运行窗口验证器。

[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Type: Counterfactual / Satirical](https://img.shields.io/badge/type-counterfactual%20%7C%20satirical-amber.svg)](PAPER.md)

## 一句话

**超越不是赢得旧战争，而是提前站上新战场。** 不与在位者争关系链与流量入口，只在平台代际迁移的「非对称窗口」里轻资产占位，攒成独立入口，再复投下一波。

⚠️ **声明**：反事实思想实验与创意写作，**不构成商业或投资建议**，不代表对任何真实企业的评价。

## 目录结构

```
2026-overtake/
├── README.md
├── PAPER.md                   # 论文正文
├── paper.tex                  # LaTeX 版（Overleaf / XeLaTeX）
├── LICENSE
├── src/
│   └── window_wish.py         # 非对称窗口验证器（零依赖）
└── examples/
    └── sample_output.md
```

## 快速开始

在总仓库根目录执行（若已进入本目录，去掉 `2026-overtake/` 前缀）：

```bash
python 2026-overtake/src/window_wish.py --demo
python 2026-overtake/src/window_wish.py 2011 "做一个对标微信的聊天软件" --tamper
python 2026-overtake/src/window_wish.py 2013 "启动推荐算法与内容分发原型" --json
```

返回[总索引](../README.md) · 前两篇：[许愿式计算](../2026-wishful-computing/) · [许愿式 NPC](../2026-game-wish/)

## 引用（BibTeX）

```bibtex
@misc{wishfulovertaking2026,
  title  = {许愿式超车：以代际入口为赌注、以非对称窗口为契约的范式研究},
  author = {ZSHong},
  year   = {2026},
  note   = {Counterfactual and satirical strategy paper},
  url    = {https://github.com/ZSHong/papers/tree/main/2026-overtake}
}
```
