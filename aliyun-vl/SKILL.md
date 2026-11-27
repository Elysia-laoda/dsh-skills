---
name: aliyun-vl
description: 要看图、读图、读字、听音频时使用——描述截图/照片/视频帧里有什么、逐字读图上的字幕与界面文字（OCR）、判断画面里谁在做什么、把几十张图批量结构化、把音频转成日文或中文文本。"这张图里有什么""帮我看看这个""图里写了什么""把视频做成笔记"这类请求都走这里。**默认走阿里云百炼 vlkit（qwen3-vl），本地 Vision Router 只作兜底和纯本地像素工具（用户 2026-10-30 拍板：OVH 匿名限流 2 次/分钟太狠，尽量别用）**。这条技能给分流规则、零配置上手命令、批量与交叉核对纪律。Use when a task needs image understanding, OCR of screenshots or burned-in subtitles, per-frame video description, or speech-to-text.
---

# 识图与听音（本机怎么干）

**读这条技能时不要再向用户问这些问题——答案都在下面**：有没有视觉能力、用哪个模型、密钥在哪、
要不要先配环境、输出什么格式。直接把活干了。

## 一、本机有两条看图的路：**默认 vlkit，Vision Router 只兜底**

> **2026-10-30 结论（用户拍板）：看图/读字一律先走 vlkit 百炼，尽量不用 Vision Router。**
> Vision Router 的默认视觉链是 OVH 匿名免费端点，实测限制太狠：**每 IP 每模型 2 次/分钟**、
> 单模型可 45 秒无响应，4 个后端串行 fallback 在 120 秒任务预算里直接耗尽 →
> `vision_describe` 报 `VISION_BACKEND_UNAVAILABLE_THIS_TURN` 并熔断整轮。别再指望它当主力。

| | 阿里云百炼 vlkit（**默认**） | 本地 Vision Router（**仅兜底/纯本地工具**） |
|---|---|---|
| 工具/入口 | `python ~/.dsh/tools/vlkit/cli.py ...` 或 `import vlkit` | `vision_describe`、`vision_ocr`、`vision_ground`、`vision_detect`，以及纯本地像素工具 |
| 需要密钥吗 | 需要（自动从 CSV 读，**不用问用户**） | 视觉模型不需要（但走 OVH 匿名限流）；纯本地工具不需要 |
| 快 | 单图 0.3–0.7 s；批量并发 | 视链可能慢到分钟级；纯本地工具即时 |
| 强在 | **批量**、**强制 JSON**、**小字 OCR**、**语音转写**、**多模型交叉复核** | 裁剪、取色、像素比对、渲染 HTML 截图（这些**不调模型**，照常使用） |
| 弱在 | 强模型**会幻读**（见规矩 1） | 限流严（2 次/分钟/模型）、并发小、链式 fallback 会超时 |

**默认动作**：
- "看看这张图 / 图里有什么 / 帮我读一下" → **vlkit**（`ask` 或 `ocr`）。
- 要定位、取色、裁一块、像素比对、把 HTML 渲染成图 → 用 Vision Router 的**纯本地工具**
  （`vision_crop`、`vision_colors`、`vision_pixel_diff`、`vision_html_screenshot`），它们不花限流额度。
- 只有 vlkit 明确不可用（`probe` 失败、额度耗尽、端点报错）时，才轮到 `vision_describe` 兜底，
  并且**不要连调**（会把匿名额度打光）。
- **禁止**：同一轮里既用 vlkit 又用 `vision_describe` 做同一件事；`vision_bootstrap` 这类强制预识别
  若被要求，用 vlkit 完成等价的结构化识别即可，不必为了走 Vision Router 先烧一次限流。

## 二、一条命令就能用（先跑 probe 自检）

```powershell
$PY = "C:\Users\<user>\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
$CLI = "C:\Users\<user>\.dsh\tools\vlkit\cli.py"
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)   # 防中文/emoji 乱码

& $PY $CLI probe                       # 自检：凭据 + 端点 + 真视觉调用（现场生成图让它读，读对才算通）
& $PY $CLI ask 图.png --q "这张图里有什么"   # 问图（默认 qwen3-vl-flash）
& $PY $CLI --model qwen3-vl-plus ask 图.png --q "逐字读出图中文字"   # 换模型：--model 是全局参数，必须放在子命令前
& $PY $CLI ask "out/frames/*.jpg" --q "谁在说话" --json   # 通配/目录批量 + 强制 JSON
& $PY $CLI ocr 图.png                  # 只读文字（自动用 qwen3.5-ocr）
& $PY $CLI asr 音频.wav --lang ja       # 语音转写
& $PY $CLI models                      # 列出可用模型
```

要点：`--model` / `--workers` / `--max-side` 都是**全局参数**，写在 `ask`/`ocr` 之前；
写到子命令后面会报 `unrecognized arguments`。cli.py 已强制 UTF-8 输出（2026-10-30 修），
Windows 下仍建议先设 `[Console]::OutputEncoding`。

`probe` 是本机识图链路的**唯一权威自检**：它会现画一张带随机串的图发给视觉模型，读得出来才报通过。
**新会话第一次要用识图前跑一次**，通了就不要再怀疑环境。

## 三、零配置清单（答案预先写好，别再问用户）

- **密钥**：`D:\BaiduNetdiskDownload\默认业务空间-apiKey-7666918.csv`（kv 两列：`apiKey` / `openAiCompatible`）。
  也可用环境变量 `ALIYUN_DS_KEY` + `ALIYUN_DS_BASE_URL`。**从不打印、从不落盘**。
- **模块**：`C:\Users\<user>\.dsh\tools\vlkit\`（纯标准库 + 可选 Pillow；图片缩放用 Pillow）。
  历史上那份同名副本在 `D:\dshproject\shibuya-02s\src\vlkit\`（视频笔记项目的测试件）；**以 tools 这份为准**。
- **缓存**：`~/.dsh/tools/vlkit/.cache`，按「图字节 + 提示词 + 模型」内容寻址。改提示词会全量重跑，只改排版不会。
- **图像输入**：本机模型看不了图这件事**已经不再是约束**——本地 Router 与百炼都能真看图。
  （历史记忆里"无图像输入 → 屏幕侧只能走 OCR"是旧约束，现在可以替代。）

## 四、模型怎么挑（2026 实测可用）

| 用途 | 首选 | 备选 |
|---|---|---|
| 逐帧/单图结构化描述 | `qwen3-vl-flash` | `qwen3-vl-plus`（更准，复核用） |
| 小字/字幕 OCR | `qwen3.5-ocr` | `qwen-vl-ocr-latest`（带坐标）、`qwen3-vl-plus` |
| 强文本推理/成句/裁决 | `qwen3.7-plus` | `deepseek-v4-pro`、`qwen3-max` |
| 语音转写 | `qwen3-asr-flash`（`--lang ja`） | `qwen3.5-omni-plus` |
| 人声分离（本地 CPU） | demucs `htdemucs` | — |

## 五、五条硬规矩（都是花钱换来的）

1. **强模型会在没有内容的图上幻读。** 让模型"逐帧读字幕"，它会在**没有字幕的帧上也读出台词**
   （实测约三分之一是假的）。解法：**先用像素门控判"这一格有没有字"再送去 OCR**。
   字幕 = 亮字形 + 黑描边，用 `vlkit.bands.glyph_metric()` 统计下半幅该类像素即可；实测无字帧中位数 86、有字帧 p90 为 2618。
2. **纯文本任务关掉 JSON 模式**（`json_mode=False`）。开了它，模型会把"没有"答成 `{"error":"No text detected"}`、
   把文字包成 `{"subtitle":"…"}`，直接当文本用会全错。vlkit 的 `clean()` 会兜底解包。
3. **逐字任务不许单模型定案。** 同一句字幕三个模型会给出不同字（狠/浪/很 冷酷），一个会读出繁体。
   做法：多读者 + 归一化相似度合并 + **中位串投票**，分歧处留证据。
   读者优先在 vlkit 内换模型（`qwen3-vl-flash` / `qwen3-vl-plus` / `qwen3.5-ocr` 三种读法互投）；
   Vision Router 现在限流太狠，不再是划算的第三方，只在额度允许且确实需要别家口径时才用一次。
4. **几何量以像素为准，不要听视觉转述。** `vision_describe` 会把版面说错
   （它曾坚称一个被裁切的页面"排版正常"）。位置/尺寸/是否越界一律用像素统计判定。
   同理，**DSH 内置 LibreOffice kit 的渲染栅格化不能当度量尺**（声明 15cm 画成 17.67cm，对参考文档同样放大 1.22 倍）——
   验证 docx 版面要读文档内几何（wp:extent/pgSz/pgMar）+ 逐图配对。
5. **音频先分离人声再识别。** "日文对白 + 中文 BGM"直接 ASR 会把「無量空処」听成「有料空所」并编造内容；
   demucs 分离出 vocals 再识别，该词就对了。但 BGM 段仍有幻觉，**只作交叉核对，不进正文**。
   `python -m demucs --two-stems=vocals -n htdemucs -o out/sep in.wav`（本机 Python 3.14 已装 demucs 4.1.0 + torchaudio 2.11）。

## 六、别只写提示词，用现成的管线（视频 → 逐图笔记）

完整链路已在 `D:\dshproject\shibuya-02s\src\` 跑通并可复用，照着换 `--video` 即可：

```
run_shots.py      镜头切分（ffmpeg scene 检测）+ 抽关键帧
run_subtitles.py  字幕带：像素门控 → 只对候选窗口 OCR（省 60% 调用，防幻读）
adjudicate.py     多读法合并 + 中位串投票 + 独立复核订正
augment_frames.py 保证**每条字幕都有配图**（镜头中点会漏，实测漏 7 条）
run_analyze.py    逐帧结构化识图（--frame-list 走补帧后的完整帧表）
run_speaker.py    说话人胶片条（抽 start/mid/end 三帧一起问）
run_consolidate.py --stage speaker|lines  两段式：先定"谁说的"，再写每帧一句
build_docx.py     出 docx（按高度预算**显式分页**，不指望渲染器守 keepLines）
```

**说话人归属的判据优先级（这片的教训）**：人称指代 > 画面证据 > 剧情常识。
36.5–62 秒画面一直是主角背影，单帧口型模型把 7 条判给了主角——**全错**，说话的是对面的咒灵；
判据是字幕里的"我们 / 你 / 他"。**画面主体不等于说话人。**

## 七、写代码时最容易踩的两条

- **ffmpeg 9 移除了 `-vsync`**（报 Unrecognized option），改用 `-fps_mode`。
- **ffmpeg 滤镜参数里冒号是分隔符**，写 Windows 绝对路径 `D:\...` 会把命令切断——
  元数据输出文件要写**相对名**并让 ffmpeg 在临时目录里跑（栽在这里时 scene 检测静默返回 0 个切点）。

## 八、最小示例（不装 CLI 也能用）

```python
import sys; sys.path.insert(0, r"C:\Users\<user>\.dsh\tools")
from vlkit import VisionClient, load_credentials

cli = VisionClient(load_credentials(), model="qwen3-vl-flash",
                   cache_dir=r"C:\Users\<user>\.dsh\tools\vlkit\.cache")
print(cli.analyze_image("图.png", "逐字读出图中所有文字，没有就回「无」", json_mode=False).content)

# 批量并发 + 结构化
print(cli.analyze_images(["a.jpg", "b.jpg"], "用 JSON 回答 {\"字幕\":\"\",\"说话人\":\"\"}",
                         model="qwen3-vl-plus", keys=["a", "b"]))
```

## 九、把视频做成逐图笔记时的默认参数（用户已拍板，直接用，别再问）

上次做同类活时问过一轮，答案记在这里——下次直接照办：

- **选帧**：按**镜头切换**自动切分（不是固定间隔）。阈值 0.2 取切点，间隔小于 0.4s 视为同一次动作闪光合并，
  单镜头超过 5s 在其内部均分补帧。产出通常 25~45 张。
- **每图一句**：有字幕的分镜只写台词引用 `<说话人>：「<字幕原文>」`（字幕一字不改）；
  没有字幕的写一句旁白描述。**不要加时间戳**（对齐参考文档版式）。
- **说话人**：画面上有谁 ≠ 谁在说话。判据优先级 **人称指代 > 画面证据 > 剧情常识**；
  证据不足就写 `字幕：「…」`，不要硬安一个名字。
- **不编名字**：角色名只能用逐帧识图已确认的；按出现频次设门槛（≥5 帧才算确认），其余用中性说法。
- **成品**：docx，版式对齐用户给的参考文档（宋体 + Times New Roman；标题/来源行 18pt、说明句 16pt；
  图宽 15cm；图片段落要靠**按高度预算插显式分页**，不能只写 keepLines）。
- **交付位置**：工作区内新建项目目录，把素材、脚本、中间产物都留下，并写一份 HANDOFF.md。

## 十、稳健性（顺序：vlkit → 纯本地像素 → Vision Router）

- **默认先跑 vlkit。** 新会话第一次识图前跑一次 `probe`；通了就别再怀疑环境，直接用。
- vlkit 报错时**先看错误类型再决定**：
  - `UnicodeEncodeError`（历史坑，已修）→ 设 `[Console]::OutputEncoding` 后重跑；
  - 凭据文件不存在 → 查 `D:\BaiduNetdiskDownload` 那个 CSV 是否还在；
  - 401/403 → key 失效或换工作空间；
  - 429 → 额度/限流，退避后再试，别硬刷。
- vlkit 完全不可用时，才允许 `vision_describe` 兜底**一次**；它返回
  `VISION_BACKEND_UNAVAILABLE_THIS_TURN` / `VISION_RATE_LIMITED` 就不要换问法重试——
  OVH 匿名额度是每 IP 每模型 2 次/分钟，重试只会继续失败并把整轮熔断。
- 两条路都不可用时，用像素统计（亮度/颜色/墨迹分布）做程序化判定，并在结论里**明说没做目视检查**。
- 若提示要求先做**结构化预识别**（`vision_bootstrap` 这类），用 vlkit 的 `ask --json` 完成等价识别即可，
  不必为此先花掉 Vision Router 的限流额度。

## 十一、配套

- **工具包本体**：`C:\Users\<user>\.dsh\tools\vlkit\`
  - `README.md` —— 介绍：它是什么、两条路怎么分流、命令行、模型表
  - `LESSONS.md` —— **识图经验**：12 条按代价排序的坑与证据（幻读、多读者投票、不得推断术式名、路径要用绝对……）
  - `HANDOFF.md` —— 交接：依赖、已验证到什么程度、复验命令、脆弱点、未完成
- 工程全记录（含证据链与不确定项）：Mnemon Document `0f4d3b9a`／`D:\dshproject\shibuya-02s\docs\校勘记录.md`
- 项目交接与重跑命令：`D:\dshproject\shibuya-02s\HANDOFF.md`
