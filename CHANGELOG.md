# Changelog

All notable changes to the `agent-short-video-creator` agent will be documented in this file.

## [1.5.5] - 2026-12-15

### ✨ 同步上游 `2.3 v2.19` 双比例封面标准与视频号 `4:3` 安全区规范
- **联动上游规范升版**：[`2.3 短视频标题话题及封面设计规范_v2.19.md`](file:///E:/ObsidianVault/WorkSpace/社交媒体/创作规范/短视频创作/2.3%20短视频标题话题及封面设计规范_v2.19.md)（旧版已备份至 `创作规范/短视频创作/backup/2.3 短视频标题话题及封面设计规范_v2.18_20261215_backup.md`）。
- **同步更新**：`knowledge/02_标题话题封面规范引用.md` 与 `configs/platform_rules.json`——每集默认交付「`3:4` 竖版主封面 + 视频号 `4:3` 横版封面（双行标题水平居中收于中央 `60%` 安全区、左右各留 `≥20%` 净空防截断，ChatGPT 同会话编辑模式一键延展）」。

---

## [1.5.4] - 2026-12-15

### ✨ 新增挂载录屏型短视频两阶段直剪技能 (`skill-screencast-video-compose v1.0.0`)
- **接入 [`skill-screencast-video-compose` (`v1.0.0`)](file:///E:/BaiduSyncdisk/WorkSpace/ForAgent/SKILLS-自媒体/skill-screencast-video-compose/SKILL.md)**：
  - 专为「以多段自带原声录屏素材为核心、局部穿插外配音动态 SVG / 故事图」的实操教程中长视频设计，与口播总配音驱动的 `skill-short-video-direct-compose`、剪映草稿 `skill-jianying-auto` 组成 S6 三路剪辑矩阵；
  - 确立**两阶段解耦架构**：**阶段 1（核心剪辑合成）**完成多载体原生音画整数帧零漂移直拼、`48kHz stereo` 声道统一、分段字级 ASR 强制对齐定稿正文生成零错字 Template-3 圆角字幕（默认关闭真实录屏片头 AI 免责条）、单首主 BGM `acrossfade` 无缝循环 + 侧链人声避让（`-c:v copy` 秒级重混音），并落盘 `timeline_manifest.json` 坐标底座；**阶段 2（剪辑包装）**预留音效点缀、重点花字与视觉包装扩展接口。
- **同步更新**：`AGENT.md`（原版备份至 `backup/AGENT_202612152025.md`）、`README.md`。

---

## [1.5.3] - 2026-12-13

### ✨ 新增挂载音色克隆与多引擎智能配音技能
- **接入 [`skill-voice-clone-dubbing` (`v1.2.2`)](file:///E:/BaiduSyncdisk/WorkSpace/ForAgent/SKILLS-自媒体/skill-voice-clone-dubbing/SKILL.md)**：
  - 经实测盲听定型：默认采用音色最贴近真人的 **阿里云百炼 `cosyvoice-v3.5-flash`（`1.0` 倍速 + 必做前置文案标点断句预处理）**，同时完整保留 **`MiniMax speech-2.8-turbo`（切回自动沿用 `1.1` 倍速）**、**`MiniMax speech-2.8-hd`** 与 **百炼 `cosyvoice-v3.5-plus`** 四款核心模型随时切换；
  - 固化纯文本标点断句预处理规则（长句逻辑停顿点逗号改句号，拒绝高成本手写 SSML），内置统一别名表（`voices_registry.json`）与 `-14.0 LUFS` 广播级后处理（对齐 `skill-video-jumpcut-cleaner` 真人录屏标准）。
- **同步更新**：`AGENT.md`（职责二技能矩阵、System Prompt 底层技能表、第六章意图速查表）。

---

## [1.5.2] - 2026-12-12

### ✨ 新增挂载两项解耦独立技能（录屏板书绘制 + 原始口播去气口去口误精剪）
- **接入 [`skill-excalidraw-sketch-illustrator` (`v1.1.2`)](file:///E:/BaiduSyncdisk/WorkSpace/ForAgent/SKILLS-自媒体/skill-excalidraw-sketch-illustrator/SKILL.md)**：
  - 专职生成 16:9（及 4:3 / 3:4 / 1:1）纯白底 Excalidraw 手绘白板静态 PNG 插图，固化黑体 `0.13em` 居中标题、单框最多 2 行、PowerPoint“有力的点”、底部 `y ≤ 880` 字幕安全区与纯图 `演讲素材.md` 交付纪律。
- **接入 [`skill-video-jumpcut-cleaner` (`v1.0.0`)](file:///E:/BaiduSyncdisk/WorkSpace/ForAgent/SKILLS-自媒体/skill-video-jumpcut-cleaner/SKILL.md)**：
  - 专职处理 `input/` 原始带音录屏/口播素材：先自动检测原始响度（`< -20 LUFS` 时先导出时间戳零漂移 `-14 LUFS` 放大 WAV 再调 `skill-audio-transcriber --srt-mode word` 防小音量误识），再结合 10ms 声学包络与口误重说留尾法则输出 `cut_plan.json`，由 `render_jumpcut.py` 帧级无漂移拼接（12ms 防爆音微淡入淡出）并标准化至 `-14 LUFS` 输出到 `output/`。
- **同步更新**：`AGENT.md`（职责二技能矩阵、System Prompt 底层技能表、第六章意图速查表）与 `knowledge/04_阶段流转与断点接替SOP.md`（新增场景 6 弹性切入说明）。

---

## [1.5.1] - 2026-12-09

### ✨ 同步上游 `2.5 v2.0` 配乐极简排版与 `2.6 v1.1` 五章数据复盘规范
- **职责三（数据复盘）流程全面升版（联动 `2.6 v1.1`、`Templates/03_数据复盘模板.md`、`任务提示词.md` 7.1）**：
  - `AGENT.md`、`README.md`、`knowledge/04_阶段流转与断点接替SOP.md`（增补场景 5）、`knowledge/05_全流程质量自检核验表.md`（增补模块七 39~42 项）及 `knowledge/10_短视频发布数据复盘与迭代规范引用.md` 全面同步；
  - 确立五章标准结构：`2 秒跳出率` ➔ `5 秒完播率`（含 `2~5s` 二段流失）➔ `回看率`（多峰拆解与高回看共性）➔ `完播与观众画像`（纯罗列播放、完播估算感兴趣人数、赞藏享评与画像，不放平均时长与对比诊断）➔ `改进建议`（简短 1～2 段文字不用清单）；并固化七条极简写作与三方校准红线。
- **职责二（2B 配乐）主文档排版精简（联动 `2.5 v2.0`、`knowledge/04/09`）**：
  - 主文档二级标题统一简化为 `## 配乐设计`，废除冗余总览表格、固定界面参数框与末尾重复转场清单，只保留极简分乐章列表。

---

## [1.5.0] - 2026-12-06

### 🚀 全链路架构固化：双剪辑引擎统一契约 + 三大新技能接入 + 上游规范升版
- **联动上游规范升版（旧版归档入 `创作规范/短视频创作/backup/`）**：
  - `2.4 短视频口播文案分镜配图规范` ➔ **`v4.0`**（正式确立 `[剪辑注结束]+![[XX-rec-N.mp4]]` 录屏锚点与声学分词同步、AI 首尾帧四段式闭环、2B `bgm_plan` 及 S6 双剪辑路径）；
  - `2.4.1 短视频分镜视听与提示词审计规范` ➔ **`v1.3`**；
  - `2.5 短视频AI背景音乐与情绪流设计规范` ➔ **`v2.0`**（划入 2B 备料、接入资产库与 5s 能量分析、定义 `bgm_plan` Schema 与 sidechain 基准）。
- **接入 3 条新建技能 + 3 条升级技能**：
  - 新建 **`skill-short-video-asset-library v1.0`**（双域 JSON 主账 + 自动渲染 Markdown 手册 + 检索/BGM能量分析/白底抠图，解耦 SVG 与配乐素材复用）；
  - 新建 **`skill-short-video-ai-clip v1.0`**（SRT 拆段 ➔ ChatGPT 连续关键帧 ➔ Gemini 首尾帧引导 ➔ FFmpeg 变速叠化去声合成 `XX-Nv.mp4`）；
  - 新建 **`skill-short-video-direct-compose v1.0`**（与剪映共享统一输入的无剪映直出成片管线：录屏 ASR 同步 + 整数帧拼接 + Pillow Template-3 圆角字幕/免责 + sidechain 配乐混音）；
  - 升级 **`skill-chatgpt-attach-image-gen v1.3`**（扩展支持 `image_tasks[]` / `ai_keyframe` / `prop_cutout`）、**`skill-short-video-svg-animator v2.1`**（瘦身对接资产库）、**`skill-jianying-auto v1.4`**（录屏静音直入 + `bgm_plan` 独立配乐轨）。
- **中枢文档与配置全面同步**：
  - `AGENT.md`、`README.md`、`configs/default_template.json`（默认升至 `template3` / `1.0` 满屏）及 `knowledge/03, 04, 05, 09` 全面同步至 `2.4 v4.0` / `2.4.1 v1.3` / `2.5 v2.0` 与双路径架构；
  - `scripts/pipeline_doctor.py`：修复第 245 行正则误将 `convert_svg_assets.py` 导出的 `*d.png` SVG 预览图计入 `sequenced_images` 故事图的 Bug；新增 `bgm_plan` 乐章与文件存在性核验；S6 行动建议并行展示直出与剪映双路径指令；
  - `scripts/rebuild_storyboard.py`：重建伴生 `.json` 时无损保留顶层 `bgm_plan`、`cover` 与单镜 `keyframes[]`。

---

## [1.4.6] - 2026-12-04

### ✨ 增补第 62 集 `62-3d` 合镜延展与 `62-6d` 打磨实证规则
- **联动 `skill-short-video-svg-animator v2.0.1` 与 `2.4 v3.9` / `2.4.1 v1.2` 增补**：
  - `knowledge/03`、`04`、`05` 同步增补：**两条视觉减法铁律**（主体已演清禁顶部叠重复文字条、禁轨道外悬空未接线小零件）、**高阶剧场范式**（主角居中退泊 + 空间关卡替代 `if/else` 流程图）、**跨边界动态道具置于卡片 `<clipPath>` 外**与 `>= 12px` 碰撞光环净距、`p(t_sec)` 参数化算时；
  - 明确精细连续场景推荐 **“单镜打样 ➔ 逐镜精做过 `svg_qc` 再推下一支”**（延展已满意短镜时做好前段像素回归保护）；在 2A / 2.4.1 / 03 中补充 **警惕 `4~6s` 半句话碎片过渡 SVG** 及 **局部合镜保号不盲目全集顺移改名** 说明。

---

## [1.4.5] - 2026-12-03

### 🎬 对齐 2.4 v3.9 与 `skill-short-video-svg-animator v2.0` SVG 实战经验
- **上游规范与技能同步升级**：联动将《2.4 短视频口播文案分镜配图规范》升级至 `v3.9`（`_v3.8` 移入 `backup/`）、《任务提示词.md》升级至 `v3.3`，并将 [`skill-short-video-svg-animator`](../skill-short-video-svg-animator/SKILL.md) 升级至 `v2.0.0`（固化 `srt_timeline_calculator.py` 连续短语对齐、`cutout_white_bg.py` 本地去白底抠图与 `svg_qc.py` Chrome 真机抽帧质检）。
- **智能体文档与脚本轻量化对齐（更新 `AGENT.md`、`README.md`、`knowledge/03`、`knowledge/04`、`knowledge/05`）**：
  - 明确 SVG 设计遵循「去流程图动作叙事 + 删字检验 + 物理拆层防偷跑 + 首帧不剧透 + 底部 `y <= 455` 字幕区 + `animation_cycle_seconds` 双端循环截断兼容 + 新风格先单镜打样确认」；
  - 补充 2B 道具抠图入库 `素材库/配图元素/` 及 Base64 内嵌边界，明确 `svg_qc.py` 临时图严禁提前放入 `attachments/`（防污染 `pipeline_doctor.py`）；
  - `scripts/pipeline_doctor.py` 同步 `2.4 v3.9` 提示口径；`scripts/rebuild_storyboard.py` 新增对已有 `.json` 中 `animation_cycle_seconds` 字段的无损保留继承。

---

## [1.4.4] - 2026-12-03

### ✂️ 职责二分镜流程重构：「先录音转录 ➔ 2A 文案分镜断句（方案 A）➔ 确认 ➔ 2B 分镜素材准备」
- **上游规范同步升级**：联动创作规范库将《2.4 短视频口播文案分镜配图规范》升级至 `v3.8`、《2.4.1 分镜审计规范》升级至 `v1.2`、《任务提示词.md》升级至 `v3.2`（旧版移入 `backup/`）。
- **明确前置顺序与两步不抢跑边界（升级 `AGENT.md`、`README.md`、`knowledge/03`、`knowledge/04`、`knowledge/05`）**：
  - **不支持未录音先分镜断句**：必须先完成配音录制与双模声学转录（并校准 `## 口播文案`）；
  - **步骤 2A「文案分镜断句」**：支持 **故事图 / AI 生成视频 / SVG 动图 / 录屏** 四种素材形态——先按形态切换断开，同形态内故事图坚持一句一画面（15~35 字），AI 生成视频单镜连贯动作（15~35 字），而连续演进的 SVG 动图与连贯操作的录屏可合镜不断；主文档采用**方案 A 纯净锚点写法**（`![[XX-N.png]]` / `![[XX-Nv.mp4]]` / `![[XX-Nd.svg]]` / `> [剪辑注开始] ... > [剪辑注结束]`），**主文档零视觉设计描述文字、录屏 `[剪辑注]` 内只保留纯口播原话不写要拍什么、且创作者确认前严禁提前生成 SVG 代码或 Prompt**；
  - **步骤 2B「分镜素材准备」**：创作者确认断句定稿后启动，故事图写英文 Prompt 存 `.json` 并重命名、AI 生成视频由智能体定名 `XX-Nv.mp4` + 指定参考图路径 + 写英文动作 Prompt 存 `.json` 并列对话清单供创作者于 Gemini 网页生成后下载改名入 `attachments/`、SVG 对照字级 SRT 批量直出 `attachments/*.svg`、录屏由创作者自备；
  - 自检清单 `knowledge/05` 扩展至 **38 项**，解除“非故事图一律按 35 字卡死”和“2A 阶段要求资产物理落盘”的冲突约束。
- **脚本同步加固**：
  - `scripts/spec_resolver.py`：新增 `2.4.1` 动态版本解析键；
  - `scripts/pipeline_doctor.py`：理顺 `S1(待配音) ➔ S2(待转录) ➔ S3(待2A断句) ➔ S4(2A断句已落盘·待确认/2B备料中) ➔ S5(待重命名/待转码) ➔ S6(可合成template3草稿) ➔ S7(成片已交付)` 状态机，增加主文档方案 A 纯净度与 AI 视频 `d.mp4` 冲突告警，支持 `ai_video` 槽位及 **0 故事图** 集数识别；
  - `scripts/rebuild_storyboard.py`：全面适配方案 A 四载体结构（支持 `![[XX-Nv.mp4]]` AI 生成视频与 `[剪辑注]` 录屏块），保留 `.json` 中的 `reference_image` / `prompt`，不再向主文档写入 ```` ```prompt ```` 代码块，且仅对故事图与 AI 视频应用 `15~35` 字区间检查。

---

## [1.4.3] - 2026-12-03

### 📣 S7 宣发配文与方案 A 归档闭环接入 + 过期规范指针清理
- **升级 [`knowledge/06_短视频评论区与社群发问流规范.md`](knowledge/06_短视频评论区与社群发问流规范.md)**：
  - 明确触发时机：S7 成片剪辑交付或准备投稿时，顺手按《短视频评论区与微信群话术设计规范_v2.4.md》输出「公域置顶评论 + 2~3 选 1 微信群极简两段式发问流文案（50~80 字、呼吸留白、裸链接）」；
  - 明确方案 A 归档红线：严禁将群推/评论区宣发文案作为第二份正文 `.md` 写入单集根目录，守护根目录唯一口播主文档铁律；确认发布与选定方案后按序完成「单集迁入 `短视频/`（按需存 ima）➔ 宣发按 `YYYYMMDD_第XX集_<主题>_宣发物料.md`（使用 `## 📱 微信群`、`## 📌 评论区`、按需 `## 🌐 朋友圈` 分节）归档至 `社群运营/宣发文案/短视频/` ➔ 同步更新 `社群运营/宣发文案/README.md` 与 `社群运营/CHANGELOG.md` ➔ 24h~7d 后衔接职责三数据复盘」。
- **补全 `AGENT.md` 与关联工程件**：
  - 在 `AGENT.md` 核心知识路由卡补回此前漏接的 `knowledge/06`，并更新职责矩阵、Mermaid 流程图、System Prompt 与常用意图速查表，贯通 S7 宣发、方案 A 归档与职责三复盘衔接；
  - 同步升级 `README.md`、`knowledge/04_阶段流转与断点接替SOP.md`、`knowledge/05_全流程质量自检核验表.md`（理顺条目连续编号并新增模块六共 37 项）；
  - 升级 `scripts/pipeline_doctor.py` 新增 S7 成片态识别，并在 S6/S7 行动建议中附带 S7 顺手出置顶评论与群转发文案并归档至 `宣发文案/短视频/` 的标准提示。
- **修复上游规范库过期指针与知识卡断链**：
  - 将 `E:\BaiduSyncdisk\WorkSpace\社交媒体\创作规范\README.md` 第 90 行的 `v2.3` 链接修正为 `../社群运营/docs/短视频评论区与微信群话术设计规范_v2.4.md`，并同步其第 2 节与第 4 节全流程导览；
  - 顺带修正 `AGENT.md`、`knowledge/07_ima知识库素材调阅与归档规范.md` 及本日志历史条目中指向 `skill-ima-knowledge-base`（`SKILLS-编程基础` ➔ `SKILLS-办公技能`）及 `knowledge/11` 的 0 断链校验修复。

---

## [1.4.2] - 2026-12-01

### 🔄 阶段 4 改为手动上传外审（单代码块固化提词）+ 单集唯一主文档 `backup` 归档规范
- **职责一阶段 4 取消自动浏览器上传，改为人机协同手动上传闭环**：
  - 实测内置浏览器受 Google 域策略拦截且网页端部分模型对 `.md` 附件易卡顿，`agent-short-video-creator` 不再于阶段 4 自动调用 `skill-gemini-browser-copywriter`；
  - 每次外审前在本地跑完 `scripts/audit_spoken_script.ps1` 后，智能体明确告知创作者**上传文件清单（完整路径）**并输出已填好本期前提的**固化提示词（首轮 A / 多轮复审 B）**；
  - 固化提示词强制要求网页版 Gemini 将整份审稿报告包裹在**唯一一个 `markdown` 代码块中**（内部禁止嵌套三反引号），方便创作者一键复制回传。
- **确立单集文件夹唯一主文档与 `backup/` 12 位时间戳归档规范**：
  - 规定每集短视频文件夹根目录仅保留 **1 份**现役口播文案主文档；
  - 迭代、修订、定稿改名产生的所有历史版本（含旧版 `.audit.txt` / `.json`）一律移入单集 `backup/` 子目录，命名固定为 **`<原文件名>_<YYYYMMDDHHmm>.<扩展名>`**（12 位年月日时分时间戳）。
- **工具与文档同步**：更新 `AGENT.md`、`README.md`、`knowledge/01`、`04`、`05`、`08` 及 `scripts/pipeline_doctor.py`（增加单集根目录下多口播主文档违例提醒并精准过滤非正文的策划笔记）。

---

## [1.4.1] - 2026-12-01

### ✍️ 写稿风格圣经升级：2.1.1 个人写作风格与语感基准 v2.0
- 配合规范库将 `2.1.1` 升级为纯个性化风格指南（与选题、结构彻底解耦）：实证提炼自第 54~62 集定稿口播与真实随笔的高频口癖指纹、实操动词库、生活降维比喻体系与 6 段原声 Few-shot 声音样张库。
- 同步更新 `knowledge/01_口播文案写作规范引用.md` 指针至 `_v2.0.md`，确保阶段 3 写稿先对齐声音样张再落笔。

---

## [1.4.0] - 2026-11-29

### ✂️ 职责一五阶段重构、瘦身简化与网页 Gemini Neon 写审分离闭环
- **重构职责一为极简五阶段模型**：`AGENT.md`、`README.md` 与 `knowledge/04`、`05`、`08` 同步改为清晰五阶段（`1. 确定选题` ➔ `2. 确定内容结构` ➔ `3. 写稿` ➔ `4. 审稿与改稿` ➔ `5. 标题封面包装`），每个阶段显式标注“核心目的 / 输入 / 执行方式 / 输出”。
- **废除前端外部多模型赛马与本地双代理对抗**：
  - 确定选题与写稿收归本地主智能体直接完成，废弃 `suggestions/`、`drafts/` 与双看板 `audit_board` 流程；
  - 将 `scripts/run_copy_audit.py` 移出有效流转并归档至 `backup/run_copy_audit_20261129_archived.py`。
- **确立“脚本查形 + 网页 Gemini Neon 固化多轮审义”机制**：
  - 送审前运行 `scripts/audit_spoken_script.ps1` 清零字数、分句超长、词频与敏感词等“形”指标；
  - 挂载 `skill-gemini-browser-copywriter`（升级为 **Neon 模型 · 高思考强度**），仅上传《2.2 短视频口播文案审稿规范 v3.0》与待审文稿，采用固化提示词（首轮初审 A / 同会话多轮复审 B）多轮复审直至 Gemini 明确签署 `PASS`。
- **规范同步解析**：配合规范库升级至 `2.1 v8.0` 与 `2.2 v3.0`。

---

## [1.3.5] - 2026-11-29

### 🔎 根因库扩充 R16 与因果归属复核 (Root Cause R16 & Causality-Ownership Review)
- **新增根因 R16「因果句的逻辑归属（主体／客体）必须由创作者拍板；诊断对不等于改法对」**：第 62 集第 4 段第 3 句"用好智能体其实是有门槛的"存在两种读法——门槛落在"智能体的结构和原理"（客体）或落在"你是否理解它的结构和原理"（主体）。第 16 轮改稿选了客体，且在"统一主语"时把智能体提到句首，造出"智能体不懂原理"的主谓病句；第 17 轮创作者指正："门槛不在于智能体的结构和原理，门槛就在于'你对它的结构和原理是否理解，如果不理解，你是不知道怎么向智能体提问的'"。固化规避动作——门槛／原因／责任句派单时必须写明归属主体还是客体；复核时逐条核"改后逻辑方向与创作者要的方向是否一致"，不能只看病灶是否消除；以"统一主语"为名的改写须回头检查新句每个分句的主语；因果落点必须能被后文回答。
- **自检清单升级**：《口播文案反馈复盘与自检清单.md》根因库由 R1~R15 扩为 **R1~R16**；「写稿中 12 条」→**13 条**、「成稿后 7 步」→**8 步**（新增因果归属复核）；来源更新为第 62 集 17 轮讨论、11 轮共 24 条反馈记录。同步更新知识卡 `knowledge/11_短视频口播文案反馈复盘与自检清单.md` 与 `AGENT.md` 知识路由卡。
- **逐期记录补录**：第 62 集复盘记录新增第 17 轮条目（第 4 段门槛归属与主谓错位、连续两轮提出但未采纳的第 19 段"配好 Chrome"建议），含创作者原话逐字引用、Gemini 回复原文、核查依据、核查结论、处置动作与落点。

---

## [1.3.4] - 2026-11-29

### 🧭 根因库扩充 R15 与称呼回代扫描 (Root Cause R15 & Naming Back-Reference Scan)
- **新增根因 R15「改稿新造的称呼必须回代全篇唯一所指」**：第 62 集第 15 轮把第 4 段首句主语由"这套工具"改为"这种智能体"，改后该词全文仅 1 次且与第 1、3、5 段称呼脱钩，第 16 轮创作者反馈"前后术语不统一问题，但是不通顺啊"。固化规避动作——改稿后把本轮新造或被替换掉的指代词逐个列出回代全文，**全文只出现 1 次的称呼必须补先行词或改回**；派单给的"待核查术语词对"清单须覆盖改稿可能新造的称呼，不只列原稿已有的。
- **自检清单升级**：《口播文案反馈复盘与自检清单.md》根因库由 R1~R14 扩为 **R1~R15**；「写稿中 11 条」→**12 条**、「成稿后 6 步」→**7 步**（新增称呼回代扫描）；来源更新为第 62 集 16 轮讨论、10 轮共 22 条反馈记录。同步更新知识卡 `knowledge/11_短视频口播文案反馈复盘与自检清单.md` 与 `AGENT.md` 知识路由卡。
- **逐期记录补录**：第 62 集复盘记录新增第 16 轮条目（第 4 段称呼脱钩与不通顺的重写、第 5 段称呼与第 13/19 段统一），含 Gemini 逐条诊断原文引用、核查依据、核查结论、处置动作与落点。

---

## [1.3.3] - 2026-11-29

### 🧠 根因库扩充 R13/R14 与自检清单升级 (Root Causes R13–R14 & Checklist Upgrade)
- **新增根因 R13「定位标签属于创作者资产，不交给改稿方评估」**：第 62 集第 7 轮创作者亲自选定的方法论身份"这套工具的上手说明书 + 防踩坑指南"，在第 13、14、15 轮被反复建议删除或改写；固化规避动作——定位标签每期写进定位卡并列入派单的"不得改动"段，改稿方再提删除时只取其技术性部分，标签本身保留创作者拍板的那一版，且每次不采纳都要在逐期记录留痕。
- **新增根因 R14「术语统一与受保护原话冲突时，用显性桥接句解决」**：受保护原话内的旧简称不可改，不得在原话里做统一；改在原话之后第一个可改位置加显性纠偏句，此后全文只用全称，并以正则负向后顾做裸简称扫描（如 `(?<!智能体)定义文件夹`）确认正文残留为 0。
- **自检清单升级**：《口播文案反馈复盘与自检清单.md》根因库由 R1~R11 扩为 **R1~R14**；「写稿前 3 问」→**4 问**（新增定位标签保留卡）、「写稿中 9 条」→**11 条**、「成稿后 5 步」→**6 步**（新增裸简称扫描）；来源更新为第 62 集 15 轮讨论、9 轮共 20 条反馈记录。
- **同步更新知识卡** [`knowledge/11_短视频口播文案反馈复盘与自检清单.md`](file:///E:/BaiduSyncdisk/WorkSpace/ForAgent/SKILLS-%E8%87%AA%E5%AA%92%E4%BD%93/agent-short-video-creator/knowledge/11_%E7%9F%AD%E8%A7%86%E9%A2%91%E5%8F%A3%E6%92%AD%E6%96%87%E6%A1%88%E5%8F%8D%E9%A6%88%E5%A4%8D%E7%9B%98%E4%B8%8E%E8%87%AA%E6%A3%80%E6%B8%85%E5%8D%95.md)，并订正其"脚本查 7 项"为**实际 8 项**（含平台敏感词扫描）。
- **逐期记录补录**：第 62 集复盘记录新增第 15 轮条目（后半段四维体检：逻辑跳脱 4 处、术语不统一 4 组词、重心错位 2 处、冗余重复 5 处），含 Gemini 逐段体检表原文引用、核查依据、核查结论、处置动作与落点。

---

## [1.3.2] - 2026-11-29

### 🧾 创作者反馈复盘库与口播稿自检脚本 (Feedback Retrospective Library & Spoken-Script Auditor)
- **建立跨期次复盘库** `E:\BaiduSyncdisk\WorkSpace\社交媒体\创作规范\短视频创作\reviews\`：
  - 《口播文案反馈复盘与自检清单.md》——把第 62 集 12 轮讨论、15 条创作者反馈归纳为根因 **R1~R11**（听觉线性媒介 vs 阅读式标准、段落职责单一化、概念首次出现自解释、参数归位、价值锚点不可误删、素材外延、剪辑锚点、讨论式协作、听觉体感校验、规范与定位冲突留痕），并给出「写稿前 3 问 / 写稿中 9 条 / 成稿后 5 步」可执行清单与**复盘记录规范**（命名 `第xx集_YYYYMMDD.md`、必填字段、写入规则、只记客观事实不写分析）；
  - `第62集_20261129.md`——首期客观记录：创作者反馈逐字引用、每条反馈的核查方式与可核验依据（随笔原文行号、技能包实测事实、脚本输出数字、Gemini 回复文件）、核查结论、处置动作与落点、连带修改前后对照、产出物清单、遗留待办；不含根因分析与评价性表述。
- **新增知识卡** [`knowledge/11_短视频口播文案反馈复盘与自检清单.md`](file:///E:/BaiduSyncdisk/WorkSpace/ForAgent/SKILLS-%E8%87%AA%E5%AA%92%E4%BD%93/agent-short-video-creator/knowledge/11_%E7%9F%AD%E8%A7%86%E9%A2%91%E5%8F%A3%E6%92%AD%E6%96%87%E6%A1%88%E5%8F%8D%E9%A6%88%E5%A4%8D%E7%9B%98%E4%B8%8E%E8%87%AA%E6%A3%80%E6%B8%85%E5%8D%95.md)，并在 `AGENT.md` 核心知识路由卡与专属脚本清单中正式注册。
- **新增可复用脚本** [`scripts/audit_spoken_script.ps1`](file:///E:/BaiduSyncdisk/WorkSpace/ForAgent/SKILLS-%E8%87%AA%E5%AA%92%E4%BD%93/agent-short-video-creator/scripts/audit_spoken_script.ps1)：对任意一期口播稿做 7 项机械自检（篇幅与时长、段落句数分布、超 22 汉字分句、复现词 Top N、回扣链、禁词与硬约束、段落职责标签）；受保护原话内部的括号与超长分句不计违规，复现词采用子串全量计数 + 包含关系过滤以消除中文碎片误报。

---

## [1.3.1] - 2026-11-03

### 🎬 剪映草稿默认模板升级为 template3 (Default Template Upgraded to template3)
- **全面启用 template3 作为标准剪辑草稿工程默认模板**：
  - 画面全量升级为 **100% 全画幅满屏无黑边**（`scale_x=1.0, scale_y=1.0`）；
  - 字幕样式全面升级为 **新青年体白字黑边 + 70% 不透明度黑色圆角背景框**（`background_style=1, background_color="#000000", background_alpha=0.7, background_round_radius=0.15`）；
  - 保留 6 秒片头合规免责声明角标；
  - 同步更新智能体架构文档 [`AGENT.md`](file:///E:/BaiduSyncdisk/WorkSpace/ForAgent/SKILLS-自媒体/agent-short-video-creator/AGENT.md) 与质量自检表 [`knowledge/05_全流程质量自检核验表.md`](file:///E:/BaiduSyncdisk/WorkSpace/ForAgent/SKILLS-自媒体/agent-short-video-creator/knowledge/05_全流程质量自检核验表.md)。

---

## [1.3.0] - 2026-11-02

### 🎨 挂载短视频动态 SVG 动画生成器技能 (Dynamic SVG Animation Engine)
- **挂载标准技能 `skill-short-video-svg-animator`**：
  - 将第 57 集与第 59 集实战沉淀的“纯白明亮、叙事型随声逐项登场、防墨染文字隔离、移动端超大字阶梯（$\ge 20\text{px}$）”动态矢量图示方法论固化为标准化技能；
  - 在 [`AGENT.md`](file:///E:/BaiduSyncdisk/WorkSpace/ForAgent/SKILLS-自媒体/agent-short-video-creator/AGENT.md) 技能与规范矩阵及工作流第二段中正式注册挂载；
  - 更新核心指针卡 [`knowledge/03_分镜配图与SVG规范引用.md`](file:///E:/BaiduSyncdisk/WorkSpace/ForAgent/SKILLS-自媒体/agent-short-video-creator/knowledge/03_分镜配图与SVG规范引用.md)，全面将动态 SVG（`d.svg`）设计调度导向该技能；
  - 确立配音音频/字级 SRT 刚性前置闭环：若字级 SRT 缺失，全自动触发 `skill-audio-transcriber --srt-mode word` 生成，杜绝盲猜时间戳与黑屏死链。

---

## [1.2.0] - 2026-09-26

### ⚡ 效率与知识库资产双向互通 (Fast Retrieval & Bidirectional Asset Sync)
- **挂载腾讯 ima.copilot 知识库管家技能**：
  - 接入 [`skill-ima-knowledge-base`](file:///E:/BaiduSyncdisk/WorkSpace/ForAgent/SKILLS-%E5%8A%9E%E5%85%AC%E6%8A%80%E8%83%BD/skill-ima-knowledge-base)，替代存在超时挂起风险的 MCP stdio 管道连接；
  - 建立 [`knowledge/07_ima知识库素材调阅与归档规范.md`](knowledge/07_ima知识库素材调阅与归档规范.md) 指针卡；
  - 实现从「自媒体创作」、「CC的工作笔记」等知识库**秒级检索与调阅灵感笔记**（响应时间由分钟级降至 2~3 秒）；
  - 支持短视频定稿文案与分镜资产**一键自动归档回传**至 ima 知识库，打通从灵感到资产库沉淀的双向闭环。

---

## [1.1.0] - 2026-09-12

### 🚀 业务与包装能力升维 (Enhanced & Packaging)
- **纳编公域评论区置顶与微信社群发问流规范**：
  - 从 `agent-community-crm-specialist` 处正式接收短视频发布配套文案创制职责；
  - 建立 [`knowledge/06_短视频评论区与社群发问流规范.md`](knowledge/06_短视频评论区与社群发问流规范.md)，动态链接《短视频评论区与微信群话术设计规范_v2.3》；
  - 短视频创制流程全面覆盖“口播文案 ➔ 标题封面 ➔ 剪辑成片 ➔ **公域置顶评论与社群思考发问流**”的全链路交付，实现成片即配齐宣发物料。

---

## [1.0.0] - 2026-09-11

### 🎉 初始发布 (Initial Release)
- **智能体定位与标准建立**：
  - 严格遵循 `ClaudeCode标准智能体定义规范.md` 构建标准智能体包（Agent Package）；
  - 挂载并解耦引用自媒体三大创作规范（2.1 文案写作 v6.1、2.2 标题封面 v2.15、2.3 分镜配图 v3.4）；
  - 调度底层成熟技能 `skill-audio-transcriber`（字字幕与语义句字幕双模转录）与 `skill-jianying-auto`（剪映全自动五轨合成）。
- **全生命周期阶段编排与断点支持**：
  - 明确自媒体短视频 7 大创制阶段；
  - 制定《04_阶段流转与断点接替SOP》，全面支持从零起步、文案定稿、音频录制、生图归拢或一键剪辑等任意阶段弹性切入。
- **专属诊断与批处理工具集**：
  - 推出 `pipeline_doctor.py`：自动扫描项目目录指纹，诊断资产完备性并推荐下一步行动；
  - 推出 `spec_resolver.py`：动态解析 `创作规范/` 下 2.1、2.2、2.3 等规范的最新语义版本，根除版本号变更带来的死链与维护成本；
  - 推出 `batch_rename_storyboard_images.py`：智能解析 ChatGPT/Midjourney 生图时间戳，与分镜序号 1:1 映射并标准化重命名为 `{ep}-{index}.png`。
- **配置与质检清单沉淀**：
  - 沉淀 `default_template.json` 与 `platform_rules.json`；
  - 沉淀涵盖 28 项交付自检标准的《全流程质量自检核验表》。
