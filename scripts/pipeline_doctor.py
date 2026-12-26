#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pipeline Doctor for Short Video Creator Agent.
Scans an episode project folder, evaluates the completion of S0~S7 stages
(with explicit separation between 2A pure storyboard segmentation and 2B asset prep),
detects missing/inconsistent assets and Scheme-A purity violations across all 4 carrier
types (story image / AI video / SVG / screen recording), and recommends the next step.

Usage:
  python pipeline_doctor.py <episode_dir_or_md_file> [--json]
"""

import re
import sys
import json
import argparse
from pathlib import Path

try:
    from spec_resolver import resolve_all_specs
except ImportError:
    try:
        from .spec_resolver import resolve_all_specs
    except Exception:
        resolve_all_specs = None

SECTION_SCRIPT = "## 口播文案"
SECTION_STORYBOARD = "## 口播文案分镜设计"
WIKI_ASSET_RE = re.compile(r"!\[\[([^\]]+)\]\]")
REC_VIDEO_RE = re.compile(r"(?:^|[-_])rec[-_]?\d+|\d+[-_]\d+[a-z]?rec$|\d+[-_]\d+r$", re.IGNORECASE)
CUT_NOTE_START_RE = re.compile(r"^>\s*\[剪辑注开始(?:_[^\]]+)?\]")
CUT_NOTE_END_RE = re.compile(r"^>\s*\[剪辑注结束(?:_[^\]]+)?\]")
DESIGN_LEAK_RE = re.compile(
    r"(?:【\s*(?:动态\s*SVG|故事图|录屏|AI\s*视频)|目标画面\s*[:：]|视觉重点\s*[:：]|参考图\s*[:：]|\[录屏提示)",
    re.IGNORECASE,
)


def parse_episode_number(path: Path) -> str:
    """Extract episode number like '62' from folder name or file name."""
    for pat in (r"第\s*(\d+)\s*集", r"^(\d+)[-_]", r"(\d+)"):
        m = re.search(pat, path.name)
        if m:
            return m.group(1)
    return "XX"


def inspect_storyboard_section(lines: list[str]) -> dict:
    """Parse Scheme-A anchors and purity warnings inside `## 口播文案分镜设计`."""
    start = None
    for idx, line in enumerate(lines):
        if line.strip() == SECTION_STORYBOARD:
            start = idx + 1
            break
    if start is None:
        return {
            "has_section": False,
            "planned_images": [],
            "planned_ai_videos": [],
            "planned_rec_videos": [],
            "planned_svgs": [],
            "rec_blocks_count": 0,
            "warnings": [],
        }

    end = len(lines)
    for j in range(start, len(lines)):
        if lines[j].startswith("## "):
            end = j
            break

    planned_images: list[str] = []
    planned_ai_videos: list[str] = []
    planned_rec_videos: list[str] = []
    planned_svgs: list[str] = []
    rec_blocks_count = 0
    in_cut_note = False
    just_closed_cut_note = False
    has_code_block = False
    has_design_leak = False
    d_mp4_conflicts: list[str] = []

    for raw in lines[start:end]:
        st = raw.strip()
        if not st:
            continue
        if st.startswith("```"):
            has_code_block = True
            just_closed_cut_note = False
            continue
        if CUT_NOTE_START_RE.match(st):
            in_cut_note = True
            just_closed_cut_note = False
            continue
        if CUT_NOTE_END_RE.match(st):
            if in_cut_note:
                rec_blocks_count += 1
                just_closed_cut_note = True
            in_cut_note = False
            continue
        if DESIGN_LEAK_RE.search(st):
            has_design_leak = True
        if in_cut_note:
            continue

        matches = list(WIKI_ASSET_RE.finditer(st))
        if not matches:
            just_closed_cut_note = False
            continue

        for m in matches:
            fname = m.group(1).strip()
            ext = Path(fname).suffix.lower()
            stem_lower = Path(fname).stem.lower()
            if ext == ".svg":
                if fname not in planned_svgs:
                    planned_svgs.append(fname)
            elif ext in (".mp4", ".mov", ".mkv", ".webm"):
                if just_closed_cut_note or REC_VIDEO_RE.search(stem_lower):
                    if fname not in planned_rec_videos:
                        planned_rec_videos.append(fname)
                else:
                    if stem_lower.endswith("d"):
                        d_mp4_conflicts.append(fname)
                    if fname not in planned_ai_videos:
                        planned_ai_videos.append(fname)
            elif ext in (".png", ".jpg", ".jpeg", ".webp"):
                if fname not in planned_images:
                    planned_images.append(fname)
        just_closed_cut_note = False

    warnings: list[str] = []
    if has_code_block:
        warnings.append(
            "主文档分镜纯净度违例: `## 口播文案分镜设计` 中存在代码块（严禁在主文档残留生图/生视频 Prompt 或代码，请仅存入同名 .json）"
        )
    if has_design_leak:
        warnings.append(
            "方案 A 纯净度告警: `## 口播文案分镜设计` 中检测到视觉设计描述、参考图路径或录屏拍摄说明文字（主文档及 [剪辑注] 应只保留纯口播原话与机器锚点）"
        )
    if d_mp4_conflicts:
        warnings.append(
            f"AI 视频命名冲突告警: {', '.join(d_mp4_conflicts)} 使用了 `d.mp4` 后缀，会与动态 SVG 转码产物冲突；请改用 `{parse_suffix_hint(d_mp4_conflicts)}`（`v` 后缀如 `XX-Nv.mp4`）"
        )

    return {
        "has_section": True,
        "planned_images": planned_images,
        "planned_ai_videos": planned_ai_videos,
        "planned_rec_videos": planned_rec_videos,
        "planned_svgs": planned_svgs,
        "rec_blocks_count": rec_blocks_count,
        "warnings": warnings,
    }


def parse_suffix_hint(names: list[str]) -> str:
    return re.sub(r"d(\.\w+)$", r"v\1", names[0], flags=re.IGNORECASE)


def inspect_markdown_contract(md_file: Path | None, valid_mds: list[Path]) -> tuple[list[str], dict]:
    """Validate single-doc rule, required H2 anchors, and storyboard section purity."""
    warnings: list[str] = []
    if len(valid_mds) > 1:
        extra_names = ", ".join(f.name for f in sorted(valid_mds))
        warnings.append(
            f"多主文档违例: 根目录存在 {len(valid_mds)} 份口播主文档 ({extra_names}) -> 根目录仅允许保留 1 份，请将历史版本移入 backup/<原文件名>_<YYYYMMDDHHmm>.<扩展名>"
        )

    sb_info = {
        "has_section": False,
        "planned_images": [],
        "planned_ai_videos": [],
        "planned_rec_videos": [],
        "planned_svgs": [],
        "rec_blocks_count": 0,
        "warnings": [],
    }
    if not md_file or not md_file.exists():
        return warnings, sb_info

    try:
        lines = md_file.read_text(encoding="utf-8", errors="ignore").splitlines()
        has_script_sec = False
        for line in lines:
            s = line.strip()
            if s == SECTION_SCRIPT:
                has_script_sec = True
            elif s.startswith(SECTION_SCRIPT):
                allowed = (SECTION_STORYBOARD, "## 口播文案框架", "## 口播文案提纲")
                if not any(s.startswith(prefix) for prefix in allowed):
                    warnings.append(
                        f"违规H2标题: '{s}' -> 机器契约红线：必须严格全等为 '## 口播文案' (严禁括号/字数等修饰备注)"
                    )
            elif s.startswith(SECTION_STORYBOARD) and s != SECTION_STORYBOARD:
                warnings.append(
                    f"违规H2标题: '{s}' -> 机器契约红线：必须严格全等为 '## 口播文案分镜设计'"
                )
        if not has_script_sec:
            warnings.append(
                "缺失核心机器契约锚点: 未检测到严格全等的 '## 口播文案' 标题 (将导致下游 parse_storyboard_md 崩溃)"
            )
        sb_info = inspect_storyboard_section(lines)
        warnings.extend(sb_info["warnings"])
    except Exception as exc:
        warnings.append(f"读取 Markdown 文档失败: {exc}")

    return warnings, sb_info


def scan_attachments(attachments_dir: Path, ep_num: str) -> dict:
    """Inventory audio, word/semantic SRTs, images, AI videos, SVGs, and SVG MP4s."""
    data = {
        "audio_files": [],
        "word_srts": [],
        "semantic_srts": [],
        "unrenamed_images": [],
        "sequenced_images": [],
        "ai_videos": [],
        "rec_videos": [],
        "synced_rec_videos": [],
        "dynamic_svgs": [],
        "static_svgs": [],
        "dynamic_mp4s": [],
        "svg_preview_pngs": [],
        "white_placeholder": False,
    }
    if not attachments_dir.exists():
        return data

    for f in attachments_dir.iterdir():
        if not f.is_file():
            continue
        name_lower = f.name.lower()
        suffix_lower = f.suffix.lower()
        if suffix_lower in (".mp3", ".wav", ".m4a"):
            data["audio_files"].append(f)
        elif suffix_lower == ".srt":
            if "word" in name_lower or "字" in name_lower:
                data["word_srts"].append(f)
            else:
                data["semantic_srts"].append(f)
        elif suffix_lower in (".png", ".jpg", ".jpeg", ".webp"):
            if f.name in ("white_placeholder.png", "black_placeholder.png"):
                data["white_placeholder"] = True
            elif re.search(r"封面|cover", name_lower):
                pass
            elif re.match(rf"^(?:{ep_num}|\d+)[-_]\d+d\.(png|jpg|jpeg|webp)$", name_lower):
                data["svg_preview_pngs"].append(f)
            elif re.match(rf"^(?:{ep_num}|\d+)[-_]\d+\.(png|jpg|jpeg|webp)$", name_lower):
                data["sequenced_images"].append(f)
            else:
                data["unrenamed_images"].append(f)
        elif suffix_lower == ".svg":
            if f.stem.lower().endswith("d"):
                data["dynamic_svgs"].append(f)
            else:
                data["static_svgs"].append(f)
        elif suffix_lower in (".mp4", ".mov", ".mkv", ".webm"):
            if f.stem.lower().endswith("d"):
                data["dynamic_mp4s"].append(f)
            elif f.stem.lower().endswith("_synced") and REC_VIDEO_RE.search(f.stem):
                data["synced_rec_videos"].append(f)
            elif REC_VIDEO_RE.search(f.stem):
                data["rec_videos"].append(f)
            else:
                data["ai_videos"].append(f)

    def _idx_key(p: Path) -> int:
        m = re.search(r"\d+[-_](?:rec[-_])?(\d+)", p.name, re.IGNORECASE)
        return int(m.group(1)) if m else 9999

    data["sequenced_images"].sort(key=_idx_key)
    data["ai_videos"].sort(key=_idx_key)
    data["rec_videos"].sort(key=_idx_key)
    return data


def diagnose_project(target: Path) -> dict:
    if target.is_file():
        project_dir = target.parent
        md_candidates = [target]
    else:
        project_dir = target
        md_candidates = list(project_dir.glob("*.md"))

    ep_num = parse_episode_number(project_dir)
    non_script_pat = re.compile(
        r"^(?:0[0-3]_|audit_board|.*系列.*规划)|副本|backup|temp|参考|ima|note|评论区配套",
        re.IGNORECASE,
    )
    valid_mds = [f for f in md_candidates if not non_script_pat.search(f.name)]
    same_stem = [f for f in valid_mds if f.stem == project_dir.name]
    ep_mds = [f for f in valid_mds if re.search(rf"第\s*{ep_num}\s*集", f.name)]
    md_file = (same_stem or ep_mds or valid_mds or [None])[0]

    ep_num = parse_episode_number(md_file or project_dir)
    md_warnings, sb_info = inspect_markdown_contract(md_file, valid_mds)

    attachments_dir = project_dir / "attachments"
    if not attachments_dir.exists() and (project_dir / "Attachments").exists():
        attachments_dir = project_dir / "Attachments"

    json_companion = None
    json_shots = 0
    bgm_plan_segments = 0
    bgm_missing_files: list[str] = []
    if md_file:
        cand = md_file.with_suffix(".json")
        if cand.exists():
            json_companion = cand
        else:
            jsons = [f for f in project_dir.glob("*.json") if not re.search(r"副本|backup", f.name, re.IGNORECASE)]
            json_companion = jsons[0] if jsons else None
    if json_companion and json_companion.exists():
        try:
            jd = json.loads(json_companion.read_text(encoding="utf-8-sig"))
            json_shots = len(jd.get("scenes") or jd.get("items") or [])
            bgm_segs = (jd.get("bgm_plan") or {}).get("segments") or []
            bgm_plan_segments = len(bgm_segs)
            for seg in bgm_segs:
                sf = str(seg.get("source_file") or "").strip()
                if sf and not Path(sf).exists():
                    bgm_missing_files.append(sf)
        except Exception:
            pass

    inv = scan_attachments(attachments_dir, ep_num)
    audio_files = inv["audio_files"]
    word_srts = inv["word_srts"]
    semantic_srts = inv["semantic_srts"]
    sequenced_images = inv["sequenced_images"]
    unrenamed_images = inv["unrenamed_images"]
    ai_videos = inv["ai_videos"]
    rec_videos = inv["rec_videos"]
    dynamic_svgs = inv["dynamic_svgs"]

    planned_images = sb_info["planned_images"]
    planned_ai_videos = sb_info["planned_ai_videos"]
    planned_rec_videos = sb_info["planned_rec_videos"]
    planned_svgs = sb_info["planned_svgs"]
    planned_rec = max(sb_info["rec_blocks_count"], len(planned_rec_videos))
    md_shots = len(planned_images) + len(planned_ai_videos) + len(planned_svgs) + planned_rec
    total_shots = md_shots if sb_info["has_section"] and md_shots > 0 else json_shots

    if sb_info["has_section"] and json_shots > 0 and md_shots > 0 and md_shots != json_shots:
        md_warnings.append(
            f"分镜数量不一致: 主文档解析出 {md_shots} 镜 ({len(planned_images)}故事图+{len(planned_ai_videos)}AI视频+{len(planned_svgs)}SVG+{planned_rec}录屏)，伴生 JSON 为 {json_shots} 镜"
        )

    missing_svgs = [fn for fn in planned_svgs if not (attachments_dir / fn).exists()]
    missing_images = [fn for fn in planned_images if not (attachments_dir / fn).exists()]
    missing_ai_videos = [fn for fn in planned_ai_videos if not (attachments_dir / fn).exists()]
    missing_rec_videos = [fn for fn in planned_rec_videos if not (attachments_dir / fn).exists()]

    dyn_svg_paths = [
        attachments_dir / fn for fn in planned_svgs if Path(fn).stem.lower().endswith("d") and (attachments_dir / fn).exists()
    ] or dynamic_svgs
    missing_mp4s = [p.name for p in dyn_svg_paths if not p.with_suffix(".mp4").exists()]
    missing_static_pngs = [
        fn for fn in planned_svgs
        if not Path(fn).stem.lower().endswith("d")
        and (attachments_dir / fn).exists()
        and not (attachments_dir / fn).with_suffix(".png").exists()
    ]

    exported_mp4s = [f for f in project_dir.glob("*.mp4") if f.is_file()]
    has_retro = (project_dir / "03_数据复盘.md").exists()
    in_published_dir = project_dir.parent.name == "短视频"

    stage = "S0 (待创制)"
    stage_desc = "尚未生成唯一口播主文档 Markdown 文件"
    next_step = "职责一（阶段1~3）：确定选题、编制 02_设计文档 并由主智体直出唯一口播主文档"
    suggested_cmd = ""
    transcribe_script = r"E:\BaiduSyncdisk\WorkSpace\ForAgent\SKILLS-自媒体\skill-audio-transcriber\scripts\chunked_transcribe.py"
    jy_dir = r"E:\BaiduSyncdisk\WorkSpace\ForAgent\SKILLS-自媒体\skill-jianying-auto\scripts"
    direct_dir = r"E:\BaiduSyncdisk\WorkSpace\ForAgent\SKILLS-自媒体\skill-short-video-direct-compose\scripts"

    if md_file and md_file.exists():
        if not audio_files:
            stage = "S1 (文案定稿 · 待配音)"
            stage_desc = f"已存在口播文案: {md_file.name}"
            if sb_info["has_section"]:
                md_warnings.append(
                    "前置顺序告警: 尚未检测到配音音频即已写入分镜章节（规范要求先录音跑完字幕，再做文案分镜断句）"
                )
            next_step = "职责一（阶段4~5）完成后录制口播配音，并保存至 attachments/XX-配音.mp3（不支持未录音先分镜断句）"
        elif not word_srts and not semantic_srts:
            stage = "S2 (配音已录 · 待声学转录)"
            stage_desc = f"检测到录音文件: {audio_files[0].name}，尚未生成字幕 SRT"
            next_step = "职责二前置：调用 skill-audio-transcriber 提取字级/句级字幕，并按配音校准主文档 ## 口播文案"
            suggested_cmd = f'python "{transcribe_script}" "{audio_files[0]}" --srt-mode word'
        elif not sb_info["has_section"] and total_shots == 0:
            stage = "S3 (字幕就绪 · 待 2A 文案分镜断句)"
            srt_note = semantic_srts[0].name if semantic_srts else word_srts[0].name
            missing_word_note = "（注意：尚缺字级 _words.srt，如需做 SVG 动图请先补跑 --srt-mode word）" if not word_srts else ""
            stage_desc = f"配音与字幕已就绪 ({srt_note})，尚未切分分镜断句{missing_word_note}"
            next_step = "职责二 · 步骤 2A：依 2.4 v4.0 执行【文案分镜断句】（先按形态切换、再按连续画面；写入方案 A 纯净占位锚点，零设计描述/剪辑注仅原话/不出 SVG 与 Prompt）➔ 交创作者审阅确认"
        elif exported_mp4s or has_retro or in_published_dir:
            stage = "S7 (成片已交付)"
            img_cnt = len(sequenced_images)
            vid_cnt = len(ai_videos)
            svg_cnt = len(dynamic_svgs)
            if has_retro:
                stage_desc = f"成片已交付并完成数据复盘 ({img_cnt} 张故事图, {vid_cnt} 个AI视频, {svg_cnt} 个动态SVG, {planned_rec} 段录屏)"
                next_step = "全链路收官（若尚未归档本期宣发，可顺手按 06 卡生成评论区置顶与微信群转发文案并归档至 宣发文案/短视频/）"
            else:
                stage_desc = f"成片已交付/待宣发与复盘 ({img_cnt} 张故事图, {vid_cnt} 个AI视频, {svg_cnt} 个动态SVG, {planned_rec} 段录屏)"
                next_step = "可顺手生成评论区置顶与微信群转发文案并归档至 宣发文案/短视频/（按需迁入 短视频/ 与同步 ima）；发布 24h~7d 后接入职责三数据复盘"
        elif unrenamed_images:
            stage = "S5 (生图待重命名)"
            stage_desc = f"检测到 {len(unrenamed_images)} 张生图需要排序与标准化重命名"
            next_step = "步骤 2B：运行 batch_rename_storyboard_images.py 重命名故事图"
            suggested_cmd = f'python scripts/batch_rename_storyboard_images.py "{project_dir}" --apply'
        elif missing_svgs or missing_images or missing_ai_videos:
            stage = "S4 (分镜断句已落盘 · 待确认 / 2B 备料中)"
            parts = [f"{len(planned_images)} 张故事图" + (f"(缺{len(missing_images)}张)" if missing_images else "")]
            if planned_ai_videos:
                parts.append(f"{len(planned_ai_videos)} 个AI视频" + (f"(缺{len(missing_ai_videos)}个)" if missing_ai_videos else ""))
            if planned_svgs:
                parts.append(f"{len(planned_svgs)} 支SVG" + (f"(缺{len(missing_svgs)}支)" if missing_svgs else ""))
            if planned_rec:
                if planned_rec_videos and not missing_rec_videos:
                    parts.append(f"{planned_rec} 段录屏(已就位)")
                elif missing_rec_videos:
                    parts.append(f"{planned_rec} 段录屏(缺{len(missing_rec_videos)}个)")
                elif rec_videos:
                    parts.append(f"{planned_rec} 段录屏(已备 {len(rec_videos)} 个)")
                else:
                    parts.append(f"{planned_rec} 段录屏(用户自备)")
            stage_desc = f"方案 A 分镜断句共 {total_shots} 镜：" + " + ".join(parts)
            actions = []
            if missing_svgs:
                actions.append("对照字级 SRT 批量直出缺失 SVG")
            if missing_images:
                actions.append("为故事图写英文 Prompt 存 .json 并生图归拢")
            if missing_ai_videos:
                actions.append("为 AI 视频定名(XX-Nv.mp4)+配参考图+写动作 Prompt 存 .json 并交用户在 Gemini 网页生成后改名移入 attachments/")
            if missing_rec_videos or (planned_rec and len(rec_videos) < planned_rec):
                actions.append("录屏段由创作者自备真实录屏")
            next_step = (
                "⚡ 若断句尚未确认：请先在主文档审阅确认 2A 文案分镜断句；"
                "若断句已定稿：启动【步骤 2B 分镜素材准备】——" + "；".join(actions) + "。"
            )
        elif missing_mp4s or missing_static_pngs:
            stage = "S5 (素材就绪 · SVG 待转码)"
            need_cnt = len(missing_mp4s) + len(missing_static_pngs)
            stage_desc = f"分镜源码与外置素材已齐备，尚有 {need_cnt} 个 SVG 待离线转码"
            next_step = "运行 convert_svg_assets.py 将动态 SVG 离线渲染为 30fps CFR MP4（或静态 SVG 转 PNG）"
            suggested_cmd = f'python "{jy_dir}\\convert_svg_assets.py" --md-path "{md_file}"'
        else:
            stage = "S6 (剪辑素材就绪 · 双路径可选成片)"
            bgm_note = f", bgm_plan={bgm_plan_segments}乐章" if bgm_plan_segments else ", 待按需补 2B bgm_plan 配乐"
            stage_desc = (
                f"可进入 S6 剪辑阶段 ({len(sequenced_images)} 张故事图, {len(ai_videos)} 个AI视频, "
                f"{len(dynamic_svgs)} 个动态SVG, {len(inv['dynamic_mp4s'])} 个SVG-MP4, {planned_rec} 段录屏{bgm_note})"
            )
            next_step = (
                "可选两条共享同一输入的 S6 剪辑路径：① 直接成片（skill-short-video-direct-compose，自动录屏对齐+圆角字幕+sidechain配乐）；"
                "② 剪映草稿（skill-jianying-auto v1.4，支持录屏直入静音+bgm_plan配乐轨）；交付 S7 后顺手按 06 卡出宣发文案"
            )
            suggested_cmd = (
                f'路径二(直接成片): python "{direct_dir}\\run_direct_pipeline.py" --md-path "{md_file}" --audio-path "{audio_files[0]}"\n'
                f'   路径一(剪映草稿): python "{jy_dir}\\run_pipeline.py" --md-path "{md_file}" --audio-path "{audio_files[0]}" --template-id template3'
            )

    return {
        "project_dir": str(project_dir.resolve()),
        "episode": ep_num,
        "md_file": str(md_file.resolve()) if md_file else None,
        "json_companion": str(json_companion.resolve()) if json_companion else None,
        "total_shots": total_shots,
        "planned_images": planned_images,
        "planned_ai_videos": planned_ai_videos,
        "planned_rec_videos": planned_rec_videos,
        "planned_svgs": planned_svgs,
        "planned_rec_blocks": planned_rec,
        "missing_images": missing_images,
        "missing_ai_videos": missing_ai_videos,
        "missing_rec_videos": missing_rec_videos,
        "missing_svgs": missing_svgs,
        "missing_mp4s": missing_mp4s,
        "audio_files": [f.name for f in audio_files],
        "word_srts": [f.name for f in word_srts],
        "semantic_srts": [f.name for f in semantic_srts],
        "sequenced_images_count": len(sequenced_images),
        "ai_videos": [f.name for f in ai_videos],
        "rec_videos": [f.name for f in rec_videos],
        "synced_rec_videos": [f.name for f in inv["synced_rec_videos"]],
        "svg_preview_pngs_count": len(inv["svg_preview_pngs"]),
        "bgm_plan_segments": bgm_plan_segments,
        "bgm_missing_files": bgm_missing_files,
        "unrenamed_images_count": len(unrenamed_images),
        "dynamic_svgs": [f.name for f in dynamic_svgs],
        "dynamic_mp4s": [f.name for f in inv["dynamic_mp4s"]],
        "white_placeholder": inv["white_placeholder"],
        "md_heading_warnings": md_warnings,
        "stage": stage,
        "stage_desc": stage_desc,
        "next_step": next_step,
        "suggested_cmd": suggested_cmd,
    }


def print_report(info: dict):
    print("=" * 72)
    print(f"🎬 短视频全流程健康诊断报告 (Pipeline Doctor) - 第 {info['episode']} 集")
    print("=" * 72)
    print(f"📁 项目目录: {info['project_dir']}")
    print(f"📄 文案文档: {Path(info['md_file']).name if info['md_file'] else '❌ 未检测到 Markdown 文案'}")
    if info.get("md_heading_warnings"):
        print("🚨 主文档契约与方案 A 纯净度检查警报:")
        for w in info["md_heading_warnings"]:
            print(f"  ❌ {w}")
    json_label = Path(info["json_companion"]).name if info["json_companion"] else "⚠️ 未检测到伴生 JSON"
    print(
        f"📊 分镜概览: {json_label} (共 {info['total_shots']} 镜: "
        f"{len(info['planned_images'])} 故事图 + {len(info['planned_ai_videos'])} AI视频 + "
        f"{len(info['planned_svgs'])} SVG + {info['planned_rec_blocks']} 录屏)"
    )
    if resolve_all_specs:
        specs = resolve_all_specs()
        labels = []
        for k in ("2.1", "2.2", "2.3", "2.4", "2.4.1", "2.5"):
            p = specs.get(k)
            ver = p.stem.split("_")[-1] if p else "N/A"
            labels.append(f"{k}({ver})")
        print(f"📚 当前生效规范: {' | '.join(labels)}")
    print("-" * 72)
    print("📦 资产清单盘点:")
    print(f"  • 配音音频: {', '.join(info['audio_files']) if info['audio_files'] else '❌ 缺失'}")
    print(f"  • 字级字幕 (SVG专用): {', '.join(info['word_srts']) if info['word_srts'] else '⚠️ 未生成 (需 word 模式)'}")
    print(f"  • 句级字幕 (剪映专用): {', '.join(info['semantic_srts']) if info['semantic_srts'] else '⚠️ 未生成'}")
    print(f"  • 已归拢故事图: {info['sequenced_images_count']} 张" + (f" (尚缺 {len(info['missing_images'])} 张)" if info["missing_images"] else ""))
    if info["planned_ai_videos"] or info["ai_videos"]:
        ai_missing_note = f" | 待用户生成/改名 {len(info['missing_ai_videos'])} 个" if info["missing_ai_videos"] else ""
        print(f"  • AI生成视频: {len(info['ai_videos'])} 个 ({', '.join(info['ai_videos']) if info['ai_videos'] else '无'}{ai_missing_note})")
    if info["planned_rec_blocks"] or info["rec_videos"] or info["planned_rec_videos"]:
        rec_missing_note = f" | 尚缺 {len(info['missing_rec_videos'])} 个" if info.get("missing_rec_videos") else ""
        print(f"  • 实操录屏素材: {len(info['rec_videos'])} 个 ({', '.join(info['rec_videos']) if info['rec_videos'] else '无'}{rec_missing_note})")
    if info["unrenamed_images_count"] > 0:
        print(f"  • ⚠️ 待重命名生图: {info['unrenamed_images_count']} 张 (建议运行重命名工具)")
    svg_missing_note = f" | 待2B生成 {len(info['missing_svgs'])} 支" if info["missing_svgs"] else ""
    print(f"  • 动态SVG图示: {len(info['dynamic_svgs'])} 个 ({', '.join(info['dynamic_svgs']) if info['dynamic_svgs'] else '无'}{svg_missing_note})")
    print(f"  • 动态MP4伴生: {len(info['dynamic_mp4s'])} 个" + (f" (待转码 {len(info['missing_mp4s'])} 个)" if info["missing_mp4s"] else ""))
    bgm_cnt = info.get("bgm_plan_segments", 0)
    bgm_label = f"✅ 已配置 {bgm_cnt} 个乐章" if bgm_cnt else "⚠️ 尚未写入伴生 .json (2B 备料项)"
    bgm_miss = f" | ❌ 缺曲目 {len(info['bgm_missing_files'])} 首" if info.get("bgm_missing_files") else ""
    print(f"  • 伴生配乐方案 (bgm_plan): {bgm_label}{bgm_miss}")
    print(f"  • 白底占位图: {'✅ 存在' if info['white_placeholder'] else '⚠️ 未生成 (合成时将自动补全)'}")
    print("-" * 72)
    print(f"🎯 当前流水线阶段: 【{info['stage']}】")
    print(f"💡 状态说明: {info['stage_desc']}")
    print(f"🚀 下一步行动建议: {info['next_step']}")
    if info["suggested_cmd"]:
        print(f"💻 推荐执行命令:\n   {info['suggested_cmd']}")
    print("=" * 72)


def main():
    parser = argparse.ArgumentParser(description="Short Video Creation Pipeline Doctor")
    parser.add_argument("target", help="Episode directory or markdown file path")
    parser.add_argument("--json", action="store_true", help="Output raw json result")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    if not target.exists():
        print(f"Error: Target path does not exist: {target}", file=sys.stderr)
        return 1

    info = diagnose_project(target)
    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        print_report(info)
    return 0


if __name__ == "__main__":
    sys.exit(main())
