# 03_分镜配图与SVG规范核心速查与引用

> **上游主规范**：
> - `E:\BaiduSyncdisk\WorkSpace\社交媒体\创作规范\短视频创作\2.4 短视频口播文案分镜配图规范_v*.md`（`scripts/spec_resolver.py --key 2.4`，当前最新 `v4.2`）
> - `E:\BaiduSyncdisk\WorkSpace\社交媒体\创作规范\短视频创作\2.4.1 短视频分镜视听与提示词审计规范_v*.md`（`scripts/spec_resolver.py --key 2.4.1`，当前最新 `v1.4`）

---

## 一、 刚性前置顺序与两步解耦（先录音转录 ➔ 2A 断句确认 ➔ 2B 备料）

1. **不支持未录音先分镜断句**：必须在创作者完成配音录制、跑完双模声学转录（并已按配音实录校准 `## 口播文案`）之后，方可进入分镜流程。
2. **明确拆分为前后两步，中间强制由创作者确认断句**：
   - **步骤 2A · 文案分镜断句**：只切分断句与划分素材形态，以**方案 A 纯净锚点版**写入主文档 `## 口播文案分镜设计`，**绝不写视觉设计构思文字，不生成 `.svg` 代码与生图/生视频 Prompt**；
   - **步骤 2B · 分镜与配乐素材准备**：等创作者在主文档审阅确认断句定稿后启动：查 `skill-short-video-asset-library` 复用元件与 BGM ➔ 故事图/关键帧/道具走 `skill-chatgpt-attach-image-gen v1.3` ➔ AI 视频走 `skill-short-video-ai-clip` 合成 `XX-Nv.mp4` ➔ SVG 走 `skill-short-video-svg-animator v2.2` ➔ 录屏按统一顺排命名挂接 `![[XX-Nrec.mp4]]` ➔ 配乐 `bgm_plan` 写入伴生 `.json`。

---

## 二、 两层文案分镜断句法则 & 方案 A 纯净格式（2A 阶段）

### 1. 两层断句顺序（不再对 SVG / 录屏卡死 35 字上限）
1. **第一层：先按「素材形态切换」断**
   - `故事图`、`AI 生成视频`、`SVG 动图`、`录屏` 四者之间只要切换载体形态，切换边界处必断镜。
2. **第二层：同一形态内，再按「是否连续画面」断**
   - **故事图 (`![[XX-N.png]]`)**：静态画面，**一句一画面**（原则 `15 ~ 35` 纯汉字 / `3 ~ 6` 秒，停留 $\le 8.0$ 秒）。
   - **AI 生成视频 (`![[XX-Nv.mp4]]`)**：单条物料为连续动态镜头，**原则上一镜对应一段连贯动态动作**，建议单镜 `15 ~ 35` 纯汉字（约 `3 ~ 7` 秒）；**文件采用 `v` 后缀，严禁使用 `d.mp4` 后缀**（防与动态 SVG 渲染产物冲突）。
   - **SVG 动图 (`![[XX-Nd.svg]]` / `![[XX-N.svg]]`)**：允许**同一张连续演进图示跨越多个句子不断开**（不受 35 字上限拘束，推荐 `12~20` 秒连续大镜，除独立道具包袱或片尾 CTA 外警惕切出 `4~6s` 半句碎镜）；仅在切换到另一张独立图解结构时断镜（局部合镜删减中间镜号可保留后续原文件名不顺移，需要重顺再调 `rebuild_storyboard.py`）。
   - **录屏 (`> [剪辑注开始_XX-Nrec]` ... `> [剪辑注结束_XX-Nrec]`)**：允许**同一段连贯实操画面跨越多个段落合在一个剪辑注内不断开**；当界面切换或长录屏拆段时按语义完整性断开并纳入全片统一顺排。

### 2. 方案 A 主文档契约、全载体统一顺排编号与“两绝不写”红线
* **全载体按文案顺序统一顺排 `1..M`**（不再把录屏与 SVG/故事图分开独立编号）：
  - **故事图**：口播断句原话 + `![[XX-N.png]]`
  - **AI 生成视频**：口播断句原话 + `![[XX-Nv.mp4]]`（严禁 `d.mp4`）
  - **SVG 动图**：口播断句原话（单句或多句连续） + `![[XX-Nd.svg]]`
  - **录屏**：`> [剪辑注开始_XX-Nrec]` + 纯口播断句原话（可多段） + `> [剪辑注结束_XX-Nrec]`（2B 录屏就位后在下一行挂接 `![[XX-Nrec.mp4]]`）
* 🔴 **绝不写视觉设计描述**：主文档 `## 口播文案分镜设计` 内严禁出现“顶部常驻……”等视觉构思文字、参考图路径与英文 `prompt` 代码块。
* 🔴 **剪辑注绝不写要拍什么**：`> [剪辑注开始_XX-Nrec]` ... `> [剪辑注结束_XX-Nrec]` 内只放纯口播断句原话本身，**不用写 `[录屏提示：...]`、目标画面或视觉重点等拍摄说明**。

---

## 三、 2B 分镜素材准备与四大支柱分流标准

| 支柱类别 | 形式与交付 | 2B 备料职责与核心规范 |
| :--- | :--- | :--- |
| **1. 真实证据素材（录屏）** | `> [剪辑注开始_XX-Nrec]` ... `> [剪辑注结束_XX-Nrec]` + `![[XX-Nrec.mp4]]` | 纳入全集统一顺排编号 `XX-Nrec.mp4` 并与剪辑注序号 1:1 匹配；主文档 `[剪辑注]` 不写拍摄说明；**高密度实证录屏用静止页且单页 $\ge 1.5\text{s}$、克制画重点；实操录屏按结构选局部放大镜或整体聚焦缩放、手绘板书零推拉缩放、30fps 逐帧像素判别 + 像素标尺实测坐标 + 广播响度对齐** |
| **2. 2D 场景故事图 / 贴片原图** | 16:9 整图或 1:1 角色道具白底原图 PNG | 英文 Prompt 存同名 `.json`（零文字），**必经 `chatgpt-attach-image-gen v1.3` 挂 `CC_2D扁平人物设定_白底.png` 高档位生成**；3.5~6s 单调静图优先拆贴片升格为 `XX-Nd.svg`；**相邻镜禁重复主图，新图与抠图必当场入库 `素材库/`** |
| **3. AI 生成视频** | `{ep}-{idx}v.mp4`（**非 `d.mp4`**） | 调用 `skill-short-video-ai-clip`：按 `*_words.srt` 拆段 ➔ ChatGPT 出 `references/*_kf*.png` ➔ 用户于 Gemini 首尾帧生成 raw MP4 ➔ `stitch_ai_clip.py` 变速叠化去声交付 `attachments/XX-Nv.mp4` |
| **4. 矢量 SVG 图示** | 16:9 源码直出 `attachments/*.svg`（动态带 `d` 后缀，静态无 `d`） | 仅在 **2B 阶段**物理落盘；调用 [`skill-short-video-svg-animator`](file:///E:/BaiduSyncdisk/WorkSpace/ForAgent/SKILLS-自媒体/skill-short-video-svg-animator)（`v2.2`）对齐 `*_words.srt` 去流程图生成（**优先融合手绘角色与道具真透明贴片**，先查 `asset-library` 缺口再经 ChatGPT 挂母图生图抠图入库；逐镜精做过 `svg_qc`） |

---

## 四、 动态 SVG 核心红线速查（2B 阶段适用）

1. **画幅、纯白底与字幕安全区**：`width="960" height="540" viewBox="0 0 960 540"`，底色严格 `#FFFFFF`，$\le 2$ 个主色系；适配 `template3` 黑底字幕区，**全图 `<text>` 必须 `y <= 455`**。
2. **去流程图、剧场范式与两条减法铁律**：先定动作看点并通过「删字检验」，善用**主角居中退泊**与**空间关卡机关**（替代 `if/else` 流程图），物理拆层按口播词序亮灯（防偷跑）；`0%` 首帧不空白、不摆空框，禁在首帧顶栏剧透后文问句；**主体已演清禁顶部叠重复文字条、禁悬空未接线孤立零件**。
3. **超大字阶梯、裁剪/间距与防墨染**：
   - 全片大标 **$36 \sim 46\text{px}$**（`900`）；核心模块 **$28 \sim 36\text{px}$**（`800`）；胶囊横条 **$22 \sim 26\text{px}$**；辅助指标 **$20 \sim 24\text{px}$**；
   - 🔴 **全图严禁出现 `< 20px` 的文字**、禁对横排中文用横向 `clip-path` 切字、**剪刀/斜劈等跨边界道具置于卡片 `<clipPath>` 外防裁手**、碰撞环预留 **`>= 12px`** 净距、禁 `pathLength` / `clip-path + marker-end`、禁 `<filter>` 挂 `<g>`（矮胶囊给足 `y="-60%" height="240%"`）、禁源码/注释裸 `&` 与 `<style>` 内未转义 `<`，且必须声明：
     ```css
     text { stroke: none !important; stroke-width: 0 !important; filter: none !important; }
     ```
4. **双端循环、逐镜精做与质检隔离**：用 `p(t_sec)` 按 `T_loop = D_shot + hold + reset` 设为 `infinite`（末段 `.loop-stage` 原地淡隐），伴生 `.json` 必写 **`animation_cycle_seconds: D_shot`**；精细场景推荐**逐镜精做并逐支过 `svg_qc.py`（输出存 `scratch/`，禁入 `attachments/`）**，若延展已满意短镜需做前段像素回归保护。
5. **原子落盘门槛**：**2A 断句阶段允许 `.svg`/`.png` 尚未落盘**；进入 **2B 备料交付**后，主文档规划的所有 `.svg` 源码必须 100% 全量写入 `attachments/`（0 空引用死链）。

---

## 五、 同名伴生 JSON 分镜元数据规范（2B 阶段输出）

每个分镜在进入 2B 备料后生成同名伴生 `.json`（UTF-8 无 BOM，如 `第62集：....json`）：

```json
{
  "project": "第62集",
  "episode": "62",
  "scenes": [
    {
      "scene_index": 1,
      "shot_id": "62-1d",
      "filename": "62-1d.svg",
      "visual_type": "dynamic_svg",
      "animation_cycle_seconds": 9.24,
      "narration": "做自媒体找热点、拆对标……"
    },
    {
      "scene_index": 2,
      "shot_id": "62-2.png",
      "filename": "62-2.png",
      "visual_type": "image",
      "narration": "单句故事图台词...",
      "prompt": "16:9 widescreen modern 2D tech explainer illustration, pure white background, no visible text..."
    },
    {
      "scene_index": 3,
      "shot_id": "62-3v",
      "filename": "62-3v.mp4",
      "visual_type": "ai_video",
      "narration": "AI 视频镜头台词...",
      "reference_image": "E:\\BaiduSyncdisk\\WorkSpace\\社交媒体\\素材库\\角色设定\\CC_2D扁平人物设定_白底.png",
      "keyframes": [
        { "task_id": "62_3v_kf1", "filename": "62_3v_kf1.png", "aspect_ratio": "16:9", "prompt": "..." }
      ],
      "prompt": "Two-clip start/end-frame chain, no visible text, no speech..."
    },
    {
      "scene_index": 4,
      "shot_id": "62-4rec",
      "filename": "62-4rec.mp4",
      "visual_type": "black_note",
      "narration": "连续录屏段落台词..."
    }
  ],
  "bgm_plan": {
    "voiceover_mean_dbfs": -20.8,
    "ducking": { "mode": "sidechaincompress", "threshold": 0.06, "ratio": 1.6, "attack_ms": 45, "release_ms": 360, "makeup": 1.0 },
    "segments": [
      {
        "movement_id": "M1",
        "target_window_sec": [0.0, 84.1],
        "source_file": "E:/BaiduSyncdisk/WorkSpace/社交媒体/素材库/BGM/Gemini纯音乐库/Coffee_on_the_Glass.mp3",
        "source_excerpt_sec": [0.0, 84.1],
        "base_gain_db": -17.0,
        "transition_gap_before_sec": 0.0
      }
    ]
  }
}
```
