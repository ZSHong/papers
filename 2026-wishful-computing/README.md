# 许愿式计算 · Wishful Computing

> **以愿望为规格、以可执行真值为契约** —— 一篇可以挂在 GitHub 上的计算机科学「许愿式论文」，附带能真实运行的 W2V 参考实现。

[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Type: Conceptual / Satirical](https://img.shields.io/badge/type-conceptual%20%7C%20satirical-amber.svg)](PAPER.md)

## 这篇论文在讲什么

2026 年，计算机圈接连出现了「许愿式编程（Wish Coding）」「许愿式科研」「许愿式密码分析（Wishful Cryptanalysis）」。它们共享一个底层结构：

> 用户说一句**低熵愿望** → 系统补全**未言明的约束** → 由**可执行真值**裁定是否成立。

本文把它们统一为「许愿式计算」，给出形式化模型（愿望 $W$、解释器 $I$、验证器 $V$、愿望-验证鸿沟 $\Delta$）、三条半正式定律、W2V 四阶段流水线，以及**十个计算机科学愿望**作为案例研究。外壳是顶会论文体，内核是对「一句话生成一切」的认真调侃。

⚠️ **声明**：这是创意写作 / 教学示例，**不是同行评审学术成果**，请勿用于投稿、学位或绩效材料。

## 本论文目录结构

本目录位于总仓库 `papers/` 下，对应总索引中的 [2026 年条目](../README.md)。

```
2026-wishful-computing/
├── README.md                  # 本文件
├── PAPER.md                   # 论文正文（中文，含 LaTeX 公式）
├── paper.tex                  # LaTeX 版，可直接丢进 Overleaf 编译
├── LICENSE                    # MIT
├── src/
│   └── wish.py                # W2V 最小零依赖参考实现（Python 标准库）
└── examples/
    └── sample_output.md       # 运行示例输出
```

## 快速开始

在总仓库根目录执行（若已进入本目录，去掉 `2026-wishful-computing/` 前缀即可）：

```bash
# 1. 跑一句愿望
python 2026-wishful-computing/src/wish.py "做一个能按熟度倒计时的溏心蛋计时器"

# 2. 跑内置演示（含 3 条愿望 + 汇总报告）
python 2026-wishful-computing/src/wish.py --demo

# 3. 模拟规格漂移，看独立验证器如何抓出失败（退出码 2）
python 2026-wishful-computing/src/wish.py "做一个能按熟度倒计时的溏心蛋计时器" --tamper

# 4. 机器可读输出（方便接 CI）
python 2026-wishful-computing/src/wish.py "做一个游戏 NPC 对话系统" --json
```

`wish.py` 不调用任何大模型、不需要装包，它演示的是论文第 6 节的核心主张：**章程生成与独立验证必须物理分离**，验证器只接收序列化后的章程快照，不共享解释器的任何中间状态。

作者信息已填为 **ZSHong（专注）**，位于 `PAPER.md`、`paper.tex`、`README.md` 与 `LICENSE`。仓库推送请见[总索引](../README.md)。

## 引用（BibTeX）

```bibtex
@misc{wishfulcomputing2026,
  title  = {许愿式计算：以愿望为规格、以可执行真值为契约的范式研究},
  author = {ZSHong},
  year   = {2026},
  note   = {Conceptual and satirical paper},
  url    = {https://github.com/ZSHong/papers/tree/main/2026-wishful-computing}
}
```

## 参考文献与灵感来源

- Wishful Cryptanalysis: [arXiv:2611.27729](https://arxiv.org/abs/2611.27729) / [DayanCryptoLab](https://github.com/DayanCryptoLab/WishfulCryptanalysis)
- 许愿式科研: [Eve / WISH-RESEARCH.md](https://github.com/ForrestGump618/Eve/blob/main/docs/WISH-RESEARCH.md)
- Vibe Coding vs Wish Coding: [百度智能云技术文章](https://cloud.baidu.com/article/9523712)
