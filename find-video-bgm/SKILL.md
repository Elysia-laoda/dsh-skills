---
name: find-video-bgm
description: 查"视频里那段音乐是什么"时使用——识别未知 BGM/纯音乐、扒 B站或 YouTube 音频、判断两段录音是不是同一份、按实测参数复刻音色或续写。给工具链、相似度判据表（含必须同时成立的三条）、以及 Shazam／音频比对／MusicGen 各自踩过的坑。Use when identifying unknown background music, comparing two recordings, or resynthesising a piece.
metadata:
  origin: ZCode 会话交接（find-bgm 案 2026-10-03/04 结案）＋ 2026-10-10 迁移到 DSH 后复算通过
---

# 视频里的纯音乐是什么

工具目录：`C:\\Users\\<user>\\.dsh\\tools\\find-bgm`（原 ZCode `D:\ZCodeprojecttt\find-bgm`，路径已改指向、已复算）。

## 一、流程

1. **取音频**：`python bili_audio.py BV... [--out x.wav]`（扒 B站 DASH 最高码率音轨 → PyAV 解码 → 单声道 WAV）；YouTube 用 `yt_search.py` / `verify_yt.py`（yt_dlp）。
2. **先问 Shazam**：`python shazam_core_id.py <音频>`；管道自检用 `shazam_control.py`（拿知名曲做正对照，必须返回该曲）。
3. **Shazam 全灭≠找不到**：未商业发行、只在书附 CD 之类的曲子，指纹库里根本没有，要靠**音频比对**。
4. **比对**：`python bgm_match.py A B`（A=短片段，B=可疑长录音）。
5. **复刻/续写**（可选）：`analyze_timbre.py` 量音色 → `render_v3b.py` 按实测参数渲染 → 用同一套测量验收。

## 二、相似度判据（**任何"匹配成功"必须三条同时成立**）

| 情形 | 典型分数 |
|---|---|
| 自匹配 | **1.000** |
| 同曲 1.1× 变速 | 0.87 |
| 无关曲目 | 0.20 |
| 时序打乱 | 0.04 |
| 倒放 | 0.17 |
| 同一段音乐但叠了旁白/被处理 | ≈0.55（**孤立尖峰 + 单位变换**） |

三条硬条件：①峰值远超曲线背景（`bgm_match.py` 直接给 σ，本案 39.4σ）；②最优解落在**平凡变换**（ratio≈1、key=0）；③结构被破坏的自身（打乱/倒放）分数显著更低。
`bgm_match.py` 会把三条打成一行 VERDICT —— **别只看分数**。

## 三、踩过的坑

- **遮罩小样本会退化**：曾做"高音稳定帧遮罩"版，对**无关曲目**也打 0.968、对只有 1 帧参与的对齐打 0.992。**只保留全帧指标**（`compare_masked.py` 是反面教材）。
- **归一化互相关必须除以残差能量**（`num/sqrt(eA*eB)`）；只减均值不归一化会让**自匹配只有 0.036**。
- **同长度对齐没有背景分布**：A 与 B 等长时只有 1 个窗口，σ 规则不适用（脚本会写明 `n/a (no background)`），此时看分数 + 两个对照。
- **Shazam 只装 `shazamio-core==1.2.0`**，别装 `shazamio` 高层封装（pydantic/dataclass-factory/pyaudioop 依赖在 3.14 上崩）。管道：指纹 → POST `amp.shazam.com/discovery/v5/.../tag/{u1}/{u2}?sync=true&webv3=true`，体含 `{timezone,signature:{uri,samplems},timestamp,context:{},geolocation:{}}`，头 `X-Shazam-Platform: IPHONE`。
- **管风琴泛音造成八度/五度幻听**：强泛音权重会把 3 次泛音报成"高八度+五度"，必须用强/弱两套泛音权重对比。
- **MIDI 时间轴**：ticks = Δt(s) × 480 × BPM/60；写完回读 `MidiFile(...).length` 校验。
- **MusicGen（CPU）**：解码器上下文共 30 s（前缀+生成），10 s 前缀 + 19 s 生成是可行解；必须以 `input_values` 传原始波形（只给文本会跑成另一首曲子，低频多 30~39 dB）；续写精度不如按实测参数手工拟合（八度带偏差 10.8 dB vs ±2.2 dB）。
- **听感先翻译成可测量**："空洞"=40-90 Hz 被切、重心 180-1400 Hz；"像哈利波特"=金属铃类分音 1/1.49/2/3/4/4.47 + T60≈7 s + 平顶包络 —— 再让渲染去拟合，**并用同一套测量验收**。

## 四、已结案的案例（BV18Djs6AEw7）

谜题 BGM = Pala 解出的"《最后的晚餐》隐藏音乐"《La Musica Celata》≈40 秒安魂曲式圣咏、3/4 慢板；**流媒体平台没有**（从未商业发行），YouTube 上有多个版本（`T82nL-DOHSg` 与用户片段 0.987）。复算：对 AP Archive 新闻片 = **0.548**（39.4σ、单位变换，偏低是旁白盖在上面）。对照文件 `news_intro_30s.wav`、`news_audio.wav` 已随工具搬到 DSH 侧。

## 五、边界

- ZCode 记忆库原文**只读、不得再分发**：`C:\Users\<user>\.zcode\cli\memories\projects\zcodeprojecttt-7e10024bb12e1e12\memory\unknown-bgm-identification-toolkit.md`
- 音频识别这类需求**当前不是重点**（用户 2026-10-10 明确：新任务不需要音频识别）——留着备用，别主动扩大验证范围。
