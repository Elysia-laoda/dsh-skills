# DSH 技能包（dsh-skills）

给 DeepSeek Harness 用的**个人技能库**：一份份 `SKILL.md`，纯 Markdown，不依赖插件系统。
每个目录放一份 `SKILL.md`（可带附属脚本/文档），放到 `~/.dsh/skills/<name>/` 即生效。

> 本仓库里的路径统一用 `<user>` 占位（原为本机用户名）；换机时替换成自己的用户名即可。

---

## 收录（自己写的）

| 技能 | 作用 |
|---|---|
| `agent-prompt-patterns` | 写提示词 / 技能 / 工具描述 / 子代理任务书的模式库 |
| `ai-image-generation` | 百炼 DashScope `wan2.2-t2i` 批量出图（白底立绘、跨章统一、断点重跑） |
| `aliyun-vl` | 视觉操作纪律：分流（vlkit 默认 / Vision Router 兜底）、批量、交叉核对；配套工具 [vlkit](https://github.com/Elysia-laoda/vlkit) |
| `assertion-selfcheck` | 写断言、读验收结果、给带数字结论时的自查问句 |
| `bilibili-comments` | 拉 B站评论/视频信息的三条路与限频纪律；yt-dlp + ffmpeg + vlkit ASR 的下载/观看视频管线；配套工具 [find-bgm](https://github.com/Elysia-laoda/find-bgm) |
| `borrow-library-navigation` | 查本机「借鉴库」的分区地图与检索手法 |
| `code-rendered-video` | 代码成片的旧版入口（已并入 `video-craft`，保留兼容） |
| `command-guard` | 撞上删除闸门时怎么改写命令；白名单用法。配套插件 [command-guard](https://github.com/Elysia-laoda/command-guard) |
| `creative-divergence` | 开放式任务先发散再收敛的工序 |
| `find-video-bgm` | 查"这段音乐是什么"：工具链、相似度判据、坑表；配套工具 [find-bgm](https://github.com/Elysia-laoda/find-bgm) |
| `illustration-to-live2d` | 单图 → 分层 → PSD 修补 → Live2D 绑定导出的流水线 |
| `novel-revision` | 长稿改定稿的流水线：手写版/AI 扩写版取舍或合并、去 AI 味、校错字、理伏笔、排 docx（含任务书模板与 4 个脚本） |
| `third-party-skill-audit` | 装第三方技能/插件前的审计清单与输出格式 |
| `visual-verification-discipline` | 看得到的产物怎么验：结构层优先、像素层稀缺、收敛阈值 |
| `zcode-host-handover` | 涉及 ZCode 工作区时的交接包读取顺序与只读边界 |

## 不在这儿的技能（它们有自己的源）

| 技能 / 能力 | 真正的来源 | 怎么装 |
|---|---|---|
| `logisim` | [HJWqa/Logisim-SKILL](https://github.com/HJWqa/Logisim-SKILL)（第三方，MIT，© 2026 HJWqa） | `git clone https://github.com/HJWqa/Logisim-SKILL.git ~/.dsh/skills/logisim` |
| `logisim-classic-lab-workflow` | [Tebie888/logisim-classic-lab-tools](https://github.com/Tebie888/logisim-classic-lab-tools)（第三方，MIT） | clone 该仓库，把 `skills/logisim-classic-lab-workflow` 放进 `~/.dsh/skills/` |
| `video-craft` | [Elysia-laoda/video-craft](https://github.com/Elysia-laoda/video-craft) | clone 到 `D:\dshproject\video-craft-kit`，再建 junction 到 `~/.dsh/skills/video-craft` |
| `video-shotcraft` | [Vincentwei1021/video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft)（第三方） | clone 到 `D:\dshproject\video-shotcraft`，再建 junction |

## 用法

```powershell
git clone https://github.com/Elysia-laoda/dsh-skills.git D:\tmp\dsh-skills
Copy-Item D:\tmp\dsh-skills\<skill> "$env:USERPROFILE\.dsh\skills\<skill>" -Recurse
```

技能是每轮会话开头按描述匹配加载的，复制后**新会话**即生效，不需要重启宿主。

## 许可

MIT（见 LICENSE）。`logisim` 与 `logisim-classic-lab-workflow` 属第三方，不在本仓库内分发，按其各自许可使用。
