---
name: ai-image-generation
description: 要批量生成插画/场景图/立绘时使用（阿里云百炼 DashScope wan2.2-t2i / text2image）——尤其是需要「能抠图的白底立绘」「跨章风格统一」「断点重跑不重复花钱」的场合。给出提示词三段式、强隔离措辞、角点亮度门控、抠图反预乘，以及什么时候该改用代码画几何。Use when batch-generating illustrations or scene art via DashScope/Bailian text2image, especially when images must be cut out, style-matched across chapters, or re-run idempotently.
---

# 批量生图（百炼 wan2.2-t2i）

**完整版（含实测数字与失败模式表）**：`D:\dshproject\university-film\docs\生图经验.md`
**现成代码**：`D:\dshproject\university-film\art\` —— `gen.py`（调度/限流/幂等）、`stylelib.py`（风格口径库）、`cutout2.py`（抠图去毛边）、`gen_chNN.py`（按章的场景清单）

## 五条铁律

1. **提示词三段式**：`BASE`（全片共用的质感 + 反向词）`+ STYLE`（每章一个媒介口径）`+ SCENE`（这场戏）。写到 **500–700 字**。风格词必须落在**媒介**上（木刻/彩饰/水墨/铜版），不要写"史诗感/电影感"。
2. **并发 ≤ 3**。实测 6 并发时 6 张里 3 张 `Throttling.RateQuota`(429)；429/500 用指数退避（3+3k 秒），限流是常态。
3. **幂等**：目标文件已存在且 >20KB 就跳过；每张落 `manifest.jsonl`（含 prompt / prompt_sha1 / url / ts）。断了重跑不重复花钱。
4. **要抠图就写强隔离句**，并做**角点门控**：四角各 24×24 的中位 L < 230 或 std > 6 → 直接重生，不要修。
   ```
   SINGLE isolated figure only on a completely plain flat pure white background #FFFFFF,
   studio cutout, absolutely no scenery, no architecture, no ground, no shadow, no gradient,
   centered, generous white margin
   ```
   （只写 `on a white background` 会得到整幅场景，实测角点 L≈95；加上这句后 242–254。）
5. **抠图必须反预乘**：四角取底色 → 颜色距离分割 → **alpha 腐蚀 1px** → 羽化 → `c' = (c - (1-a)·bg)/a` → 只按 alpha>40 算 bbox。跳过这步就会有一圈白边，人眼一眼看出"贴纸感"。

## 什么时候别生图

需要**精确**的东西一律代码画：几何（等分/对称/数量）、图表、数据条、UI、公式、时间轴。
生成图做不到精确：角度会偏、对称会破、纯色区有噪声、边缘过渡 3–6px（矢量渲染是 1–2px）。
判别法：看纯色区色数、高频残差、边缘过渡宽度。

## 落地

```python
from stylelib import style
from gen import generate
generate([{"name": "ch04_tavern",
           "prompt": ("a night tavern outside Paris in 1200: students and a tavern keeper arguing over a bill, "
                      "candlelight, wooden tables, ") + style("gothic")}],
         outdir=r"...\art\ch04", manifest_path=r"...\art\ch04\manifest.jsonl")
```

用户口径（2026-10）：**"不必太细，抽象一点没问题"** —— 大色块、强剪影、留白多，比精细写实更快、更统一，也给代码动效腾出画面位置。
