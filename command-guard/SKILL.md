---
name: command-guard
description: 要删东西之前先读这个——递归删除（rm -rf / Remove-Item -Recurse）、批量清理构建产物与临时目录、整目录搬迁，以及命令被 command-guard 闸门拦下（报 protected-root / var-in-destructive）要改写时。给出两层防护现在装在哪、覆盖到哪、被拦后怎么改写、要删受保护目录一层内的东西时的正规流程。Use before any recursive or bulk delete under D:\dshproject, D:\ZCodeprojecttt, or D:\VMs, or when a command-guard rule denies a command.
metadata:
  origin: 从 ZCode 主机继承（command-guard 引擎 + dsh-command-guard 适配器，2026-10-11）
---

# 防删库哨兵：在闸门下干活

**先记住这一句**：下面这几处工作区已被保护，**整目录递归删除会被拦下或被截断 —— 这是设计，不是故障**。看见了就改写命令，不要去找绕过办法。

## 1 两层防护现在装在哪

| 层 | 在哪 | 拦什么 | 什么时候生效 |
|---|---|---|---|
| 命令层 | DSH 插件 `dsh-command-guard`（装在 desktop 档案，钩 `tools/pre-execute`） | DSH 里 shell 类工具（pwsh / powershell / bash / sh / zsh / cmd / shell / terminal）**即将执行**的命令，命中直接拒绝 | 规则在插件装载时读一次 → **改完 guard.json 要重开 DSH** |
| 文件系统层 | 盘上的 `!000-guard` 哨兵目录 + 拒绝删除的权限项 | **任何程序、任何人**（含资源管理器、别家 harness、run_code 里跑的程序） | 装完立刻生效 |

单一事实源：`D:\ZCodeprojecttt\command-guard\guard.json` —— **受保护范围只从它读**（被 gitignore，删了等于引擎失去范围；改保护范围只改它）。引擎 `src/policy.mjs`；DSH 适配器源码 `D:\dshproject\dsh-command-guard\`；审计流水 `D:\ZCodeprojecttt\command-guard\logs\audit.jsonl`（每行带 `party`，`dsh` 与 ZCode 两边共用一份）。

当前受保护范围（`depth=1` = 根本身 + 第一层；**更深的文件不拦**，故意的，让"删错一项"只伤一项）：

| 根 | 现状 |
|---|---|
| `D:\ZCodeprojecttt` | 23 个目标全 OK（排除 `_trash`、`_session-temp`） |
| `D:\VMs` | 5 个目标全 OK |
| `D:\dshproject` | 20 个目标全 OK（2026-10-11 新纳入） |

## 2 三十秒自检

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File 'D:\ZCodeprojecttt\command-guard\protect\Guard.ps1' status
```

最后一行「体检结论：问题 N 处」——**N=0 才是两层都到位**；列出 `missing` 的目录就是只装了一层。装 / 撤是同一条命令换词：`install -Apply` / `remove -Apply`（不带 `-Apply` 只干跑，什么都不改）。

## 3 被拦了怎么写（四步）

1. 目标写成**字面量绝对路径**：不要 `$变量` 拼接、不要 `%VAR%`；
2. 拿掉 `-Recurse` / `-Force`（`/s`、`-rf` 同理）——能删单个文件就别删目录；
3. 把统计、校验、列举**拆到另一次调用**；
4. 真要删目录树：先 `Get-ChildItem -Recurse -File | Measure-Object -Sum Length` 量一次 → 删 → **再量一次对账**，没删干净就报 PARTIAL，不要自欺。

## 4 误报形状（写命令时绕开）

判据是**文本特征**（动词 + 目标 + 开关 + 变量），所以下面这些形状会引爆，即使你本意无害：

| 会引爆的写法 | 为什么 | 改成 |
|---|---|---|
| 破坏性动词 + 裸 `/` | 抽出来的目标是文件系统根 | 用字面/相对路径，删的命令里别出现裸 `/` |
| `-rf` / `-Recurse -Force` + 命令里任何 `$`（含 `$( )` 统计） | 比的是"变量形状"——跨 shell 展开核不了路径 | 删除调用零变量，统计另起一次 |
| 含破坏性动词的命令里**只读提到**受保护根（`ls 'D:/VMs/'` 也算） | 路径抽取不看动词意图 | 列举与删除分成两次调用 |
| `cd X; Remove-Item 别处` | cwd 被当成删除目标 | 删之前别 `cd`，或分两次调用 |
| `Move-Item 源 目标` | **目的地**被当成删除目标 | 搬迁单独一次调用，别和删除混写 |
| `pwsh -File 脚本.ps1 -Command "Remove-Item …"` | `-File` 的执行器脚本被当成目标，真正目标在 `-Command` 载荷里 | 删除别套一层 `-File`；直接写在当前命令里 |
| 脚本/正则/文档里**出现** `Remove-Item -Recurse -Force $x` 字样 | 只看文本共现，不区分是否同一句 | 写这类测试或文档时加 `// ask-guard:off` 不适用，改为拆行或转义动词 |

> 2026-11-24 会话考古实测：98 个被记为"删除目标"的路径里约一半是上面这些形状的误报（`cd` 的目录、`Move-Item` 目的地、`-File` 执行器、测试载荷），**判定某文件是否"该删未删"时必须回会话看动机，不能只看审计里的 target**。

## 5 要删受保护根一层内的东西

**首选：删除白名单**（2026-11-24 起，`dsh-command-guard` 0.2.0）。它是专门给临时产物留的窄缝，不需要改 `guard.json`：

```bash
node D:\dshproject\dsh-command-guard\scripts\allow.mjs add "D:\dshproject\_probe.mjs" --note "临时探查脚本"
```

登记后照常删（**一次只能一个目标**）：

```powershell
Remove-Item -LiteralPath 'D:\dshproject\_probe.mjs' -ErrorAction Stop
```

铁律：

- **一次只删一个目标**：命令里出现 2 个及以上绝对路径目标直接拒绝，逐条来；
- 只放行 `protected-depth`；变量插值、通配符、卷根、哨兵、注册表等规则**照旧硬拦**；
- 默认**一次性 + 24 小时**过期，删完条目自动消失（`--uses` / `--ttl-hours` 可调）；
- **删前快照、删后比对**：放行时给父目录拍快照（类型/大小/mtime，小文件 sha256），命令跑完再比一次；邻近文件有任何非预期增删改 → 审计记 `integrity: block`，并**自动挂起整张白名单**，必须 `allow.mjs resume` 才能再用；
- 卷根、系统目录、`~/.dsh`、`!000-guard`、目录联接/符号链接 一律不允许入单。

常用命令：`allow.mjs list` / `revoke "<路径>"` / `purge` / `resume` / `check "<路径>"`。

**兜底**（不是临时产物、或确实要整树）：临时把 `guard.json` 里该根的 `depth` 调成 `0`（只护根本身）→ 执行删除 → **立刻改回 `1`**。改配置与删东西是**两次不同调用**，全程透明、事后复原。

## 6 上膛：DSH 里必须自己写

哨兵要"撞上就整批停"，命令必须带 `-ErrorAction Stop`。没有它，拒绝会被**跳过**、其余照删 —— 保护只剩空壳（残留空目录）。

ZCode 那边由遮蔽层自动补上；**DSH 的 `pwsh` 工具按 `-NoProfile` 起（2026-10-11 实测：探测用 profile 不会被加载），遮蔽层在 DSH 里不生效** → 递归删除一律自己写全：

```powershell
Remove-Item -LiteralPath 'D:\somewhere\tree' -Recurse -Force -ErrorAction Stop
```

## 7 边界（别指望它管不该管的）

- 定位是**防手滑的绊线，不是安全软件**：不防有意的对手，**也不提供任何恢复能力**。
- 命令层看不到 `run_code` 程序、写文件、文档正文里的命令文本（那是数据，不是要执行的命令）——所以"写一条删除类测试用例"不会被拦；反过来，程序里用 `fs.rmSync` 删库只归文件系统层管。
- 动词白名单只认 `Remove-Item` / `ri` / `rm` / `rmdir` / `rd` / `del` / `erase` / `Clear-RecycleBin` / `Format-Volume` / `git clean -f`；`parted` / `mkfs` / `dd` / `qemu-img` 不在视野内。
- 命令层与遮蔽层一句话就能绕（`-NoProfile`、模块限定名、`[IO.File]::Delete`、`cmd /c del`）；ACL 那层绕不过，但**所有者随时能改回权限**。
- `Remove-Item` **从不走回收站**（与 `-Force` 无关，实测过）。要"删了还能回来"就走回收站那套：同一个调用里先 `Import-Module 'D:\ZCodeprojecttt\powershell-safe-delete\SafeDelete\SafeDelete.psd1'` 再用 `Remove-Safely -LiteralPath '<字面量>'`（DSH 每次 `pwsh` 都是新进程，模块导入不跨调用；列出用 `Get-RecycledItem`、还原用 `Restore-RecycledItem`）。或者靠版本控制。

## 8 出处与实录

策略引擎与分层设计来自 `Elysia-laoda/command-guard`（MIT，本机副本 `D:\ZCodeprojecttt\command-guard\`）；`dsh-command-guard` 是它的 DSH 入口，与 ZCode 的 `adapters/zcode-hook.mjs` 平级。继承过程、核验证据与未做项见 `~/.dsh/notes/command-guard-inherit-20261011.md`。
