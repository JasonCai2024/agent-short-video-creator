#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Batch Storyboard Images Renaming Tool.
Matches timestamped raw images from ChatGPT/Midjourney against storyboard scenes
in Markdown/JSON, providing preview and safe batch renaming to {ep}-{index}.png.

Usage:
  python batch_rename_storyboard_images.py <project_dir_or_md> [--apply]
"""

import os
import sys
import re
import json
import argparse
from pathlib import Path
from PIL import Image


def parse_episode_number(path: Path) -> str:
    m = re.search(r"第\s*(\d+)\s*集", path.name)
    if m:
        return m.group(1)
    m = re.search(r"^(\d+)[-_]", path.name)
    if m:
        return m.group(1)
    m = re.search(r"(\d+)", path.name)
    return m.group(1) if m else "01"


def ensure_white_placeholder(attachments_dir: Path, width: int = 1920, height: int = 1080) -> Path:
    attachments_dir.mkdir(parents=True, exist_ok=True)
    ph = attachments_dir / "white_placeholder.png"
    if not ph.exists():
        img = Image.new("RGB", (width, height), color=(255, 255, 255))
        img.save(ph, format="PNG")
        print(f"[Placeholder] Created pure white placeholder: {ph.name}")
    return ph


def extract_timestamp_key(p: Path) -> tuple:
    """Extract chronological sorting key from filename or file mtime."""
    # 1. Search for ISO timestamp or full date-time in filename
    m = re.search(r"(\d{4})[-_](\d{2})[-_](\d{2})[-_\s](\d{2})[-_.:](\d{2})[-_.:](\d{2})", p.name)
    if m:
        return (0, "".join(m.groups()))
    # 2. Search for epoch timestamp in ms (e.g. 1788960880820)
    m2 = re.search(r"(\d{10,13})", p.name)
    if m2:
        return (1, int(m2.group(1)))
    # 3. Fallback to file creation / modification time
    stat = p.stat()
    return (2, stat.st_mtime)


def get_expected_image_slots(project_dir: Path, ep_num: str) -> list[dict]:
    """Parse JSON or MD to get the list of required image slots in order."""
    slots = []
    # 1. Check JSON companion
    jsons = [f for f in project_dir.glob("*.json") if not re.search(r"副本|backup", f.name, re.IGNORECASE)]
    if jsons:
        try:
            with open(jsons[0], "r", encoding="utf-8") as f:
                d = json.load(f)
                scenes = d.get("scenes") or d.get("items") or []
                for sc in scenes:
                    idx = sc.get("index")
                    asset_type = sc.get("asset_type") or ("dynamic_svg" if sc.get("is_svg") else "image")
                    # If this scene is a dynamic svg and already has an svg file, skip image slot
                    fn = sc.get("asset_filename") or sc.get("image_name") or f"{ep_num}-{idx}.png"
                    is_svg = asset_type in ["dynamic_svg", "svg"] or str(fn).endswith(".svg")
                    slots.append({
                        "index": idx,
                        "is_svg": is_svg,
                        "target_filename": f"{ep_num}-{idx}.png" if not is_svg else str(fn),
                        "narration": (sc.get("narration") or "")[:20] + "...",
                    })
                return slots
        except Exception:
            pass

    # 2. Fallback: Check Markdown table
    mds = [f for f in project_dir.glob("*.md") if not re.search(r"副本|backup", f.name, re.IGNORECASE)]
    if mds:
        content = mds[0].read_text(encoding="utf-8", errors="ignore")
        # Find markdown images like ![56-1.png](...) or | 56-1.png |
        matches = re.findall(rf"({ep_num}[-_](\d+)(?:d)?\.(?:png|svg))", content)
        seen = set()
        for fn, idx_str in matches:
            idx = int(idx_str)
            if idx in seen:
                continue
            seen.add(idx)
            is_svg = fn.endswith(".svg")
            slots.append({
                "index": idx,
                "is_svg": is_svg,
                "target_filename": f"{ep_num}-{idx}.png" if not is_svg else fn,
                "narration": f"分镜 {idx}",
            })
        slots.sort(key=lambda x: x["index"])
    return slots


def main():
    parser = argparse.ArgumentParser(description="Batch rename storyboard images by timestamp")
    parser.add_argument("target", help="Episode directory or markdown file")
    parser.add_argument("--apply", action="store_true", help="Execute renaming (default is preview only)")
    parser.add_argument("--attachments-name", default="attachments", help="Attachments dir name")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    project_dir = target if target.is_dir() else target.parent
    attachments_dir = project_dir / args.attachments_name
    if not attachments_dir.exists():
        fallback = project_dir / "Attachments"
        if fallback.exists():
            attachments_dir = fallback
        else:
            print(f"Error: Attachments dir not found in {project_dir}", file=sys.stderr)
            return 1

    ep_num = parse_episode_number(project_dir)
    ensure_white_placeholder(attachments_dir)

    slots = get_expected_image_slots(project_dir, ep_num)
    # Filter slots that need an image (not dynamic svg)
    image_slots = [s for s in slots if not s["is_svg"]]
    if not image_slots:
        # If no storyboard json found, assume slots 1 to N
        pass

    # Find unrenamed images
    raw_images = []
    already_renamed = []
    for f in attachments_dir.iterdir():
        if not f.is_file():
            continue
        if f.suffix.lower() not in [".png", ".jpg", ".jpeg", ".webp"]:
            continue
        if f.name == "white_placeholder.png":
            continue
        if re.match(rf"^{ep_num}[-_]\d+d?\.", f.name, re.IGNORECASE):
            already_renamed.append(f)
        else:
            raw_images.append(f)

    if not raw_images:
        print(f"✅ 未检测到待重命名生图。当前已有 {len(already_renamed)} 张已归拢图片。")
        return 0

    # Sort raw images chronologically
    raw_images.sort(key=extract_timestamp_key)

    print("=" * 72)
    print(f"📸 故事图批量重命名计划 - 第 {ep_num} 集")
    print(f"📁 目标目录: {attachments_dir}")
    print(f"🔍 待重命名生图: {len(raw_images)} 张 | 目标需求分镜槽位: {len(image_slots)} 个")
    print("-" * 72)

    plan = []
    for i, raw_f in enumerate(raw_images):
        if i < len(image_slots):
            target_name = image_slots[i]["target_filename"]
            desc = image_slots[i]["narration"]
        else:
            target_name = f"{ep_num}-{i+1}.png"
            desc = "超出预期槽位"
        plan.append((raw_f, target_name, desc))
        print(f"  [{i+1:02d}] {raw_f.name[:32]:<32} ➔ {target_name:<16} ({desc})")

    print("-" * 72)
    if not args.apply:
        print("💡 当前为【预览模式】。如需正式重命名，请附加参数: --apply")
        print(f"   命令示例: python scripts/batch_rename_storyboard_images.py \"{project_dir}\" --apply")
    else:
        print("🚀 正在执行批量重命名...")
        success = 0
        for raw_f, target_name, _ in plan:
            target_path = attachments_dir / target_name
            if target_path.exists():
                print(f"  ⚠️ 目标文件已存在，跳过: {target_name}")
                continue
            raw_f.rename(target_path)
            success += 1
        print(f"✅ 成功重命名 {success}/{len(plan)} 张故事图！")

    print("=" * 72)
    return 0


if __name__ == "__main__":
    sys.exit(main())
