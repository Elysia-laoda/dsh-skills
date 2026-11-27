---
name: borrow-library-navigation
description: 需要查本机「借鉴库」（WorkBuddy 解包素材）时使用——找提示词写法、工具描述、设计验证规则、专家定义、插件/市场样例。给出库位置、10 分区地图、推荐检索手法与授权边界。Use when consulting the local WorkBuddy reference library.
metadata:
  origin: 借鉴库（内部参考，不对外分发）
---

# 借鉴库怎么查（面向 agent）

**位置**：解包目录 \`D:\ZCodeprojecttt\workbuddy-analysis\library\\\`（压缩包同目录 \`workbuddy-library.zip\`）。
**授权边界**：库自述「仅自用、内部学习，不得再分发其中的文本资产」——**可以读、可以学设计思想，引用时必须用自己的话重写**，不要把原文搬进任何会外发的东西。

## 分区地图（先按这个定位，再进去读）

| 分区 | 装什么 | 什么时候去 |
|---|---|---|
| \`00-README.md\` | 全库索引与导览 | 第一次进库先读它 |
| \`01-prompts-desktop\\\` | 桌面端各模式系统提示词（.tpl，含 \`{% %}\` 占位符）+ 七种沟通风格 + 画布格式 | 想抄"人设/模式/风格"的结构 |
| \`02-prompts-fragments\\\` | 提示词碎片与拼装方式（interactionmode / prompt-common / welcomemode） | 想把一份大提示词拆成可复用层 |
| \`03-skills-builtin\\\` | 内置技能与插件全文（含设计全家桶、技能创建器） | 想学技能包结构、**按需加载的 references 写法** |
| \`04-prompts-cli\\\` | CLI 内核 120+ 条内联提示词：\`tool-<name>-description.tpl\`（工具描述全文）、命令安全审查、深度研究触发词、压缩/摘要/交接 instructions | **写工具描述、写审查规则、写子代理任务书** 时的第一手样例 |
| \`05-agents\\\` | 内部 agent 定义（标题生成、输入建议、记忆选择、模式分类…） | 想设计"小 agent 舰队" |
| \`06-tools\\\` | 工具注册表导出、特性开关、模型清单、技能审批规则 | 想知道一个成熟产品挂了哪些工具 |
| \`07-config\\\` | 五种部署形态的产品配置 | 产品化配置参考 |
| \`08-cli-internals\\\` | 内核 bundle（可 grep）、工作流示例 | 想看实现细节 |
| \`09-user-plugins\\\` | 用户侧插件体系实况（市场全量、已装技能样例、插件清单格式） | 写/审插件、市场条目 |
| \`10-experts\\\` | 专家策展清单（100+） | 设计"专家人格"分组 |

## 检索手法（别整包扫）

1. **先读索引**：\`library\\00-README.md\`。
2. **按名字找**：工具描述 = \`04-prompts-cli\\tool-<小写工具名>-description.tpl\`；提示词模板 = \`*.tpl\`。
3. **按内容找**：在工作目录里 grep（例如查"验证循环""阈值""审计"这类关键词），再读命中文件的相关片段，**不要一次读整份大文件**。
4. **按主题找**：设计验证 → \`03-skills-builtin\` 下 ardot 相关目录的 rules 文档；安全规则 → \`04-prompts-cli\` 的 security / safety 相关模板。
5. 条目数量很大（上万条），**永远先缩小范围再读**；需要"模糊找标题"时可以直接搜文件名与一级标题行。

## 已经提炼进 DSH 的部分（先看这些，别重复造）

- **技能**（\`~/.dsh/skills\`，热加载）：\`visual-verification-discipline\`、\`agent-prompt-patterns\`、\`third-party-skill-audit\`。
- **词库**：14 条 \`bl-*\` 提示词模式（标签：提示词工程 / 安全 / 验证 / 视觉 / 文档 / 研究 / 交付 / 记忆）。
- **preset**：\`borrow-design\` / \`borrow-doc\` / \`borrow-research\`。
- **面板（可选部件）**：右下角「借鉴库」按钮，给**人**浏览/拷贝用；agent 不需要它，直接按上面的路径读盘即可。
