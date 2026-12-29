# 许愿式 NPC · Wishful NPCs

> **以对话意图为规格、以世界状态一致性为契约** —— 《许愿式计算》系列第 2 篇，应用到游戏 NPC 自由对话，附零依赖可运行参考实现。

[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Type: Conceptual / Game Dev](https://img.shields.io/badge/type-conceptual%20%7C%20game%20dev-amber.svg)](PAPER.md)

## 这篇论文在讲什么

玩家对 NPC 随口一句「把门开开」，可能隐含「我拿着钥匙」这个根本不成立的前提。通用对话模型倾向顺着说，于是制造出「门开了」的世界状态谎言。

本文把 [W2V 框架](../2026-wishful-computing/) 实例化为 **W2G（Wish-to-Game）**：把 NPC 的**回复文本**与**世界状态变更**拆成两个输出，后者必须过独立状态机的不变量检查才能提交。核心结论一句话：**让玩家尽情许愿，让世界状态替我们说不。**

⚠️ **声明**：创意写作 / 游戏开发教学示例，**不是同行评审学术成果**，请勿用于投稿、学位或绩效材料。

## 目录结构

```
2026-game-wish/
├── README.md                  # 本文件
├── PAPER.md                   # 论文正文
├── paper.tex                  # LaTeX 版（Overleaf / XeLaTeX）
├── LICENSE                    # MIT
├── src/
│   └── npc_wish.py            # W2G 最小零依赖参考实现
└── examples/
    └── sample_output.md       # 运行示例输出
```

## 快速开始

在总仓库根目录执行（若已进入本目录，去掉 `2026-game-wish/` 前缀）：

```bash
# 1. 内置演示：3 条玩家愿望，含「无钥匙要求开门」
python 2026-game-wish/src/npc_wish.py --demo

# 2. 模拟 NPC 顺从玩家、谎称开门，看验证器如何拒绝（退出码 2）
python 2026-game-wish/src/npc_wish.py "把村口的铁门打开" --tamper

# 3. 机器可读输出
python 2026-game-wish/src/npc_wish.py "铁匠师傅，借我一把锤子" --json
```

世界设定：村东头铁匠铺的老铁匠阿铁，村口有一扇上锁的铁门，玩家初始**没有钥匙**。

作者信息已填为 **ZSHong（专注）**。返回[总索引](../README.md)。

## 引用（BibTeX）

```bibtex
@misc{wishfulnpc2026,
  title  = {许愿式 NPC：以对话意图为规格、以世界状态一致性为契约的范式研究},
  author = {ZSHong},
  year   = {2026},
  note   = {Conceptual and game-development study},
  url    = {https://github.com/ZSHong/papers/tree/main/2026-game-wish}
}
```
