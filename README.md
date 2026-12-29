# ZSHong 的论文仓库 · Papers

![GitHub](https://img.shields.io/badge/GitHub-ZSHong-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

收录我自己写的论文、习作与概念性研究，按「年份-短题目」分目录管理。每个目录自包含：说明、正文（Markdown / LaTeX）、可选的可复现代码与示例、以及许可证。

作者：**ZSHong（专注）** · [GitHub 主页](https://github.com/ZSHong)

---

## 论文索引

| 年份 | 标题 | 方向 | 类型 | 入口 |
|---|---|---|---|---|
| 2026 | 许愿式计算：以愿望为规格、以可执行真值为契约的范式研究 | AI / 软件工程 / 智能体 | 概念性 · 戏谑 | [2026-wishful-computing](2026-wishful-computing/) |
| 2026 | 许愿式 NPC：以对话意图为规格、以世界状态一致性为契约 | 游戏 AI / NPC 对话 | 概念性 · 游戏开发 | [2026-game-wish](2026-game-wish/) |
| 2026 | 许愿式超车：以代际入口为赌注、以非对称窗口为契约 | 反事实战略 / 平台迁移 | 概念性 · 戏谑 | [2026-overtake](2026-overtake/) |

---

## 目录规范

新增一篇论文时，按下面格式建目录并更新上面的索引表：

```text
papers/
├── README.md                 # 本总索引
└── YYYY-short-name/          # 例如 2027-game-ai-npc/
    ├── README.md             # 摘要、运行方式、BibTeX、链接
    ├── PAPER.md              # 正文（中文 Markdown + LaTeX 公式）
    ├── paper.tex             # 可选：Overleaf / XeLaTeX 编译版
    ├── LICENSE               # 可选：默认 MIT
    ├── src/                  # 可选：可复现代码
    └── examples/             # 可选：运行示例输出
```

建议：
- 目录名用 `年份-英文短名`，方便排序和做永久链接；
- 每篇论文在正文开头写明**类型**（正式论文 / 课程作业 / 概念性 / 戏谑），避免被误当成同行评审成果；
- 收录他人论文时，**只放标题、链接、DOI 与 BibTeX，不上传 PDF 全文**，尊重版权。

---

## 诚信声明

本仓库中的戏谑性 / 概念性文章仅作创意写作、技术讨论与教学示例，**不构成同行评审学术成果**，请勿用于投稿、学位申请或绩效材料。涉及真实实验的文章应附可复现代码与数据来源。

---

## 本地运行与推送

```bash
# 运行「许愿式计算」的参考实现（无需安装第三方包，Python 3.8+）
python 2026-wishful-computing/src/wish.py --demo
python 2026-wishful-computing/src/wish.py "做一个游戏 NPC 对话系统" --tamper

# 首次推送本仓库（先在 GitHub 新建空仓库 papers，不要勾选初始化 README）
git init
git add .
git commit -m "feat: papers index and 2026-wishful-computing"
git branch -M main
git remote add origin https://github.com/ZSHong/papers.git
git push -u origin main
```

之后新增论文只需：

```bash
git add .
git commit -m "add: <年份-题目>"
git push
```
