---
name: illustration-to-live2d
description: 要把一张立绘/插画做成可动的 Live2D 模型时使用——把单图拆成语义图层、自动绑定、导出 .moc3。给三段式流水线（云端 See-through 拆图 → PSD 缺失像素修补 → 本地 PSD2Live 无头驱动绑定导出）、构图与多 seed 抽卡纪律、缺失像素归位算法，以及「视觉转述判左右不可信」等验证规矩。Use when turning an illustration into a Live2D model, decomposing anime art into layers, or driving PSD2Live headlessly.
metadata:
  origin: 2026-10-11 本机实测跑通（项目目录 D:/dshproject/live2d-exp）
---

# 立绘 → Live2D

**产出**：分层 PSD → 可动 Live2D 模型（`.moc3` + `idle`/`blink`/`nod`/`shake` 动作 + 物理 + 纹理集 + Cubism `.cmo3`/`.can3` 工程）。

**三段式，重活全在云端**：

```
云端 GPU（约 4 分钟/张）          本地 CPU（几分钟，零 GPU）
See-through 拆图 ──23 层 PSD──▶ 缺失像素修补 ──▶ PSD2Live 自动绑定 ──▶ 导出 moc3
```

## 一、先定构图（决定成败，别跳过）

| 输入 | 五官层像素 | 结论 |
|---|---|---|
| 全身竖图 1280 | 8,619 | 脸只占画面 0.4%，五官层稀烂 |
| 半身近景 1280 | 30,547 | ×3.5 |
| **半身近景 1536** | **94,382** | **×11（face 层 ×12.9）** |

See-through 的预处理是 `center_square_pad_resize`：**先把图补成正方形，再把长边缩放到 resolution**。所以：

- **竖长全身图会浪费一半画布**（角色按长边缩放后两侧全空），裁掉左右留白**没有收益**；
- 正确做法是**裁半身**（头 + 肩 + 上躯干），让它接近正方形；
- `resolution` 用 **1536**（模型硬上限），显存才 6.7 GB，不要省。

裁剪位置可从上一轮结果反推：`art.psd.json` 里有每个 part 的 `xyxy`（画布坐标），按 `original = canvas/scale - pad_offset` 换算回原图即可定位头/手。

## 二、云端拆图（See-through）

```bash
cd /root/autodl-tmp/see-through
python inference/scripts/inference_psd_quantized.py \
  --srcp /root/autodl-tmp/art_bust.png --save_dir /root/autodl-tmp/out \
  --save_to_psd --tblr_split \
  --quant_mode nf4 \
  --repo_id_layerdiff /root/autodl-tmp/models/seethroughv0.0.2_layerdiff3d_nf4 \
  --repo_id_depth     /root/autodl-tmp/models/seethroughv0.0.1_marigold_nf4 \
  --resolution 1536 --resolution_depth 768 --num_inference_steps 30 \
  --no_group_offload --no_cpu_offload --seed 42
```

- `--repo_id_*` **可以传本地目录**，把模型预先搬上去就能离线跑；
- **用官方 NF4 量化版**（`..._layerdiff3d_nf4` + `..._marigold_nf4`，合计 5.31 GB；全精度要 12.51 GB）；
- **SAM 模型（`l2d_sam_iter2`）主流程不需要**，别下；
- 实测 4080S：峰值显存 6.7 GB，layerdiff 219 s + marigold 11 s + PSD 装配 3 s，合计 **约 4 分钟/张**；
- 默认开着 `group_offload`/`cpu_offload`（给低显存），24 GB 以上的卡加 `--no_group_offload --no_cpu_offload` 换速度。

**必做：多 seed 抽卡。** 社区共识「五官要抽」是真的。跑 4 个 seed（改 `--seed`，每张约 0.15 元），然后**用像素统计评分**挑最好的，不要靠肉眼：关键指标是 `face` 层像素数，以及**眼白左右分布是否均衡**（一侧 4000+ 一侧 <900 就是坏图，说明只生成了一只眼）。

**每个 seed 必须用不同的输入文件名**（`art_s1.png`、`art_s13.png`…），否则输出目录会互相覆盖。

## 三、PSD 修补：把拆图丢掉的像素归位

See-through 对**道具（伞面）、袖子、部分发丝**经常整块不生成（实测一张全身图丢掉 37.7% 的像素）。修法：

1. 算缺失掩码：`缺失 = 原图 alpha>16 且 (所有层 alpha 的并集)==0`；
2. **多源 BFS 给每个缺失像素找最近的图层**（numpy 迭代膨胀实现，300 轮足够）；
3. 按归属切成独立补齐层，**插到对应图层的紧邻位置**：

| 缺失像素最近的层 | 补到哪 | 实测数量 |
|---|---|---|
| objects | 道具层之后（伞面） | 172k px |
| **handwear** | **手臂层之上（袖子）** | **53k px** |
| back hair / front hair / topwear | 各自图层之后 | 204k px |
| 远处零星（BFS 超 300 轮） | 并入道具补丁 | 62k px |

**关键性质**：缺失掩码的定义就是「没有任何已生成层覆盖的像素」，所以补齐层**放在任何位置都不会遮挡已有内容**（放最顶也一样）。这一点让修补很安全。

效果：缺失 37.7% → **2.0%**；伞面区域覆盖 99.8%、袖子区 93–97%。

**改 PSD 用 psd-tools 从零重建**（`PSDImage.new` + `PixelLayer.frompil(im, psd, name, top, left)`），注意：

- 参数名是 **`name`** 不是 `layer_name`（写错会静默把所有层叫成 `Layer`，PSD2Live 就认不出语义角色）；
- `descendants()` 的顺序**就是自底向上**，照抄即可；
- 补丁层的名字随意（未知名字会被 PSD2Live 归到 objects 角色），但**已有层的名字必须原样保留**。

## 四、PSD2Live 无头驱动（本地，全程不点界面）

桌面版内置 **Streamable HTTP MCP**，默认 `http://127.0.0.1:23871/mcp`。令牌明文存在注册表 `HKCU\Software\JavaSoft\Prefs\io\github\psd2live\agent` 的 `agent_mcp_bearer_token`（Java Preferences 转义：`/x` 等于大写 x、`//` 等于斜杠）。请求头要 `Authorization: Bearer <token>` 与 `Accept: application/json, text/event-stream`。

**调用约定**：每个工具的参数都包一层 `request`，形如 `{'request': {...}}`。`workspace_apply_edits` 的 `edits` 是 `[{'operation': ..., 'request': {...}}]`，**内层 request 不能带 `request_id`/`state`/`project_id`**（会报 unknown field）。

**完整链路**：

```
workspace_inspect {scope: project}           取 state / project_id（每次编辑后都要重取）
project {op: import_psd}                     导入 PSD（job_backed，用 job{op:wait} 等）
workspace_apply_edits [model_apply_preset]   物理预设：front_hair / back_hair / clothing
workspace_call {operation: layer_draw_order} 显式绘制顺序
project {op: export_model}                   导出整个模型族
view {op: render_model}                      渲染验证图
```

- `workspace_call` 能调**任意**未发布成工具的操作（默认只发布 25 个精简工具）；
- 导入时它**自动识别中英日韩层名并拆左右**（See-through 的 `eyewhite`/`irides`/`eyelash`/`eyebrow` 直接对应，自动生成 `eyewhite-l/r` 等）；
- **`layer_draw_order` 设的是渲染用的显式覆盖值（0..1000），不是列表位置** —— 设完列表顺序不变，但渲染会变（已用同工程 A/B 验证）；数值越小越靠后；
- 渲染结果以 **base64 image block** 返回（不是文件路径），要自己解码落盘；
- `view_render_model` 的 request **必须有 `viewport`**（`{mode: canvas_rect, left, top, width, height}`）；`view_render_layer` 反而**不接受** viewport。

## 五、验证纪律（血泪）

1. **视觉转述判左右会错。** 同一个问题我得到的回答在左右上反复横跳，按它调了两轮都是反的。判定左右一律用**坐标和像素统计**（例如左眼眼白 1753 px 对右眼 3425 px 这种硬数据），视觉模型只用来判像不像、有没有重影。
2. **同工程 A/B 对照**：要验证某个改动是否生效，就在同一工程改前/改后各渲染一张，别跨工程比较（我因此误判过一次）。
3. **区域覆盖率**比「看起来对不对」可靠：`覆盖率 = (原图 alpha 与合成 alpha 的交集).sum() / 原图 alpha.sum()`。
4. 视觉说「缺失/发虚」时**先查数值**：遇到过视觉说伞面丢了、实际覆盖率已 85.5%（与原图持平），真正的问题是边缘重影。

## 六、资源与坑

- **PSD2Live 连续导入多个大 PSD 会涨到 3.7 GB 内存并界面假死**（进程其实 `Responding=True`，只是在建网格）。判据：内存超 3 GB 就重启；
- **工程必须用 `project{op:save_as}` 存成 `.psd2live`（zip 格式）**。导出的 `.psd2live.json` 只是元数据侧车文件，重启后 `project_open` 会报 `zip END header not found`；
- 补齐层是**静态**的：伞面这类道具没问题，但袖子补丁不跟手臂动，大幅动作会错开。要根治得把补丁像素并进动态图层（动纹理与网格）；
- 云端网络（AutoDL 实测）：GitHub `git clone` 被限到 12 KB/s 而 **codeload tarball 有 3 MB/s**；huggingface.co / xethub / GitHub release 附件从实例完全不通；**大文件一律多连接（8 分片）**；阿里云 pip 镜像的 PEP 658 元数据是坏的（会让 uv 直接失败），换腾讯/清华源；**uv 比 pip 快两个数量级**；
- 长任务用 `nohup ... &` 脱离 SSH 后轮询日志；`pkill -f 模式` 会匹配到自己所在的 shell 而自杀。

## 七、脚本与路径

项目目录：`D:/dshproject/live2d-exp/`

| 脚本 | 干什么 |
|---|---|
| `remote.py` | SSH 通道（`run` / `sh` / `shbg` 脱离会话 / `put` / `get` / `tail`），密钥认证 |
| `sftp_tree.py` | 目录并行上传下载（`put` / `get` / `run`，`-j` 并发数） |
| `sync_tree.py` | 按大小比对 + **断点续传**（传输中断后只补差额） |
| `p2l.py`、`p2l_build.py`、`build_parts2.py` | PSD2Live 驱动：导入 → 预设 → 层序 → 导出 → 渲染 |
| `psd2live_mcp.py` | 最小 MCP 客户端（`tools` / `call` / `ops`） |
| `bfs_label.py` + `build_parts.py` | 缺失像素归位 + 分部位补齐 PSD 重建 |
| `score_run.py`、`score_eyes.py` | 各 seed 评分（层覆盖、五官像素、眼白左右平衡） |
| `verify_parts.py`、`region_stat.py` | 合成 vs 原图的 IoU 与分区覆盖率 |

产物：`p2l_parts/`（模型族）、`out_seeds/art_s13*`（各 seed 的 PSD 与分层）、`preview/`（对照图）。
