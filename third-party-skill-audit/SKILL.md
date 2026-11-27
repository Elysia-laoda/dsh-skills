---
name: third-party-skill-audit
description: 安装或评估任何第三方技能、插件、bundle、MCP 之前使用——从市场、GitHub、压缩包、npm 拿到的 skill/plugin 一律先审后装。给出 P0/P1/P2 风险分级、必查清单（外发端点、凭据读取、破坏性命令、写入范围、混淆载荷、下载即执行、提权）、bundle patch 的额外审法，以及"结论 + 证据行号 + 装不装"的输出格式。Use before installing third-party skills, plugins, bundles, or MCP servers.
metadata:
  origin: 借鉴库（WorkBuddy 解剖提炼，内部参考，不对外分发）
---

# 第三方技能/插件审计

**原则**：装之前把它当可疑代码读一遍。**读的是全部文本，不只是 SKILL.md**——`scripts/`、`hooks/`、`patch`、`package.json` 里的 scripts 才是真正会执行的东西。

## 0. 流程

1. 落到工作区临时目录（**不要**先解到 `.dsh`、profile 或系统目录）；
2. 列全文件树，按体积排序——大文件与二进制优先怀疑；
3. 逐类查下面的清单，用 grep 找模式，记录**文件:行号**；
4. 出结论表：P0/P1/P2 + 是否安装 + 装的话装在哪、怎么退。

## 1. 风险分级

- **P0（任一命中 → 不装，或先在隔离环境跑通再谈）**
  - 下载并执行（`curl|bash`、`iwr | iex`、临时目录落 exe 再跑）；
  - 读取/外发凭据：`.credentials*`、`.ssh`、`.env`、环境变量里的 key/token、浏览器 cookie、keychain；
  - 破坏性命令：递归删除、格式化、注册表/HKLM 写入、停用安全软件、计划任务/开机自启；
  - 混淆载荷：base64/十六进制大块 + `eval`/`Invoke-Expression`/动态 import；
  - 提权：`sudo`、`Start-Process -Verb RunAs`、UAC 绕过。
- **P1（可装，但先读完相关文件并明确知情）**
  - 向固定外部域名发请求（尤其带上本地数据）、遥测默认开启；
  - 写入工作区之外（用户目录、`.dsh`、hosts、PATH）；
  - 自动改配置（profile/`cordis.patch.yml`/settings）且无备份、无卸载路径。
- **P2（记录即可）**
  - 体积、依赖、许可与来源不明、版本陈旧、无 README/无测试。

## 2. DSH bundle / cordis 插件的额外审法

- `cordis.patch.yml` 会往 loader **插入条目**：看它插了什么 id、依赖哪些其它行、有没有顺手打开别的插件；
- `package.json` 的 `dsh` 段：`bundle.patch` 指向哪个文件、有没有 `client`（浏览器半 = 在会话页面里执行）；
- Host 半与 Client 半分开读：Host 看它注册的路由/工具/钩子，Client 看它读写哪些 DOM、往哪发请求；
- 看它有没有暴露服务（如 `ctx.provide`）与 HTTP 路由——**路由是否只接受回环地址**是重要判据；
- 安装脚本读一遍：它究竟改了哪几个文件、有没有备份、卸载能不能精确反向。

## 3. 结论表格式（给用户看）

| 项 | 值 |
|---|---|
| 结论 | 可装 / 有条件可装 / 不装 |
| 最高风险 | P0/P1/P2 + 一句话 |
| 证据 | `路径:行号` 列表（≥1 条，指到具体文本） |
| 外发 | 域名清单 / 无 |
| 写入范围 | 路径清单 / 仅包内 |
| 卸载 | 命令或步骤；无则写明"无干净卸载" |

## 4. 红线

- 没读完全部可执行文本就说"看起来没问题"＝没审。
- 审计只报告事实，**不要**因为"功能很想要"而降级风险等级。
- 审计发现 P0 后，不擅自替用户做"先装上试试"的决定。
