---
name: zcode-host-handover
description: 涉及 D:\ZCodeprojecttt（ZCode 工作区）时**先读这个**——包括用户说"接管/接手 zcode 的工作区与记忆"、要查历史决策或踩坑、要找 ZCode 记忆库里的项目事实、要动 ZCode 那边建的工具脚本。给出必读文件顺序、记忆库检索手法、镜像位置与只读边界。Use before working on anything under D:\ZCodeprojecttt or its ZCode memory library.
metadata:
  origin: 整机交接包（内部参考）
---

# 接手 ZCode 主机：先读再动

**触发即执行**：只要任务落在 \`D:\ZCodeprojecttt\`，或用户提到"接管/接手 zcode 的工作区与记忆"、"部署/改动某个 zcode 里的项目"，**不要先 glob/grep 那片代码** —— 先按顺序读下面三份（它们就是为"让接手者少走弯路"写的）。

## 第一步：三份必读（顺序别换）

| 顺序 | 文件 | 读完你会知道 |
|---|---|---|
| 1 | \`D:\ZCodeprojecttt\_handover-dsh\HANDOVER.md\` | 机器档案、**铁律**（破坏性操作/哨兵/凭据/PowerShell 约定/文档偏好）、工具与项目地图、18 条最值钱的坑、dsh 自身运行参数 |
| 2 | \`D:\ZCodeprojecttt\_handover-dsh\PROJECTS.md\` | 2026-09-01→10-09 时间轴、按类项目清单（现状/关键路径/相关记忆）、未完成项、**记忆库使用指引** |
| 3 | \`D:\ZCodeprojecttt\_handover-dsh\TOOLS.md\` | \`tools\\\` 下每个脚本干什么、怎么用、有什么坑 |

镜像（内容与源逐条 SHA-256 一致，源不可读时用）：\`C:\Users\<user>\.dsh\notes\handover-dsh-20261009\\\`、\`D:\dshproject\_handover-dsh\\\`。

## 第二步：按主题查记忆库（活库，权威）

- 位置：\`C:\Users\<user>\.zcode\cli\memories\projects\zcodeprojecttt-7e10024bb12e1e12\memory\\\`
- 结构：一篇一事实，带 frontmatter；\`MEMORY.md\` 是**索引**（一条一行，按主题分区）——先读索引再进正文；正文里的 \`[[互链]]\` 指向相关事实。
- 检索：按关键词直接 grep 这个目录（比逐篇读快得多）；要找"某项目现在什么状态"就搜项目名。
- **只读**：这个库由 ZCode 会话维护，harness 只读；与本地原件冲突时以原件为准。
- **时效**：写的是"当时为真"（有的带日期）。引用前用文件里给的方法核对（端口看有没有在听、口令试一次认证、工具看还在不在）。

## 项目级入口

不少项目自带交接文件 —— 先找项目根的 \`HANDOFF.md\` / \`README\` 再动手，例如 \`wxhomework\\\`、\`handwrite-ime-v2\\\`；虚机线看 \`macOS-VM-HANDOFF.md\`。

## 边界

- 库里的文本**不得再分发**；本技能只做导航，不搬运内容。
- 别把"读交接文档"当成走过场：铁律里那几条（字面量路径、破坏性命令独占、凭据不落盘、别声称上下文快满）是踩过事故换来的。
