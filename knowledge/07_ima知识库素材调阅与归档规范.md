# 知识卡片 07：ima 知识库素材调阅与归档规范

> **知识定位**：本卡片为“短视频全流程创制专家”在上游选题调研、历史文案借鉴，以及下游成片文案与分镜资产一键归档至腾讯 ima 知识库时的指针路由卡。  
> **底层挂载技能 (Source of Skill)**：[`E:\BaiduSyncdisk\WorkSpace\ForAgent\SKILLS-办公技能\skill-ima-knowledge-base`](file:///E:/BaiduSyncdisk/WorkSpace/ForAgent/SKILLS-%E5%8A%9E%E5%85%AC%E6%8A%80%E8%83%BD/skill-ima-knowledge-base)

---

## 一、 核心价值与调度原则

1. **秒级直连，告别等待**：
   - 彻底废弃易导致进程长挂起的 stdio 守护进程，直接调用 `skill-ima-knowledge-base/scripts/ima_client.py` 纯 Python 脚本，以确定性命令行执行，耗时稳定在 **2~3 秒**；
2. **名称智能模糊寻址**：
   - 传参优先使用知识库中文名（如 `"自媒体创作"`、`"CC的工作笔记"`、`"CC的迭代笔记"`），无需两阶段查询转换 base64url ID；
3. **双向业务闭环**：
   - **上游（S0 选题与灵感）**：从知识库快速提取相关研究笔记、竞品拆解、工作复盘作为视频脚本素材；
   - **下游（S7 资产回流归档）**：文案定稿与成片后，一键生成 Markdown 笔记或上传本地文档归档入库。

---

## 二、 4 大高频实战调度命令

在智能体工作流中，通过 `run_command` 调度 `E:\BaiduSyncdisk\WorkSpace\ForAgent\SKILLS-办公技能\skill-ima-knowledge-base\scripts\ima_client.py`：

### 1. 检索知识库内相关主题笔记
```powershell
python E:\BaiduSyncdisk\WorkSpace\ForAgent\SKILLS-办公技能\skill-ima-knowledge-base\scripts\ima_client.py search "自媒体创作" "Agent"
```

### 2. 极速读取笔记完整正文（毫秒级提取）
```powershell
python E:\BaiduSyncdisk\WorkSpace\ForAgent\SKILLS-办公技能\skill-ima-knowledge-base\scripts\ima_client.py read "<media_id>"
```

### 3. 将新定稿的短视频文案归档为 ima 笔记
```powershell
# 1. 创建笔记
python E:\BaiduSyncdisk\WorkSpace\ForAgent\SKILLS-办公技能\skill-ima-knowledge-base\scripts\ima_client.py create-note "第xx集：标题" "E:\Path\To\第xx集.md"

# 2. 归档到指定知识库
python E:\BaiduSyncdisk\WorkSpace\ForAgent\SKILLS-办公技能\skill-ima-knowledge-base\scripts\ima_client.py add-note "自媒体创作" "<返回的note_id>" "第xx集：标题"
```

### 4. 上传定稿文档/附件到知识库
```powershell
python E:\BaiduSyncdisk\WorkSpace\ForAgent\SKILLS-办公技能\skill-ima-knowledge-base\scripts\ima_client.py upload "自媒体创作" "E:\Path\To\第xx集.md"
```
