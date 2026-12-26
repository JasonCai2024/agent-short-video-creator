#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Storyboard Rebuilder for Short Video Creator Agent (2.4 v4.0 Scheme-A compliant).

Deterministically parses and rebuilds `## 口播文案分镜设计` and its companion
UTF-8 (no BOM) `.json` from the authoritative `## 口播文案` section:

  * Supports all 4 Scheme-A carrier types:
      - `image`: single-sentence story image `![[XX-N.png]]` (15~35 Han chars budget)
      - `ai_video`: Gemini web-generated AI video `![[XX-Nv.mp4]]` (15~35 Han chars budget, non-`d.mp4`)
      - `dynamic_svg` / `static_svg`: continuous or per-cut SVG `![[XX-Nd.svg]]` / `![[XX-N.svg]]`
      - `black_note`: continuous or per-cut screen recording `> [剪辑注开始] ... > [剪辑注结束]`
  * Keeps main `.md` purely Scheme-A clean: NO visual design descriptions, NO ` ```prompt `
    code blocks written back into Markdown, and NO shooting notes inside `[剪辑注]`;
  * Preserves prompts / reference_image in companion JSON;
  * Verifies storyboard narration concatenates identically to `## 口播文案` (2.4 字画一致).

Usage:
  python rebuild_storyboard.py <episode_md> [--replacements <json_file>]
                               [--json-out <path>] [--dry-run]
"""

import argparse
import json
import re
import sys
from pathlib import Path

SECTION_SCRIPT = "## 口播文案"
SECTION_STORYBOARD = "## 口播文案分镜设计"
IMAGE_RE = re.compile(r"!\[\[([^\]]+)\]\]")
HAN_RE = re.compile(r"[\u4e00-\u9fff]")
MIN_CLIP_HAN = 15
MAX_CLIP_HAN = 35
MAX_AI_CLIP_HAN = 90
VIDEO_EXTS = (".mp4", ".mov", ".mkv", ".webm")


def split_sections(lines: list[str]):
    """Return (prefix_lines, script_lines, storyboard_block, suffix_lines)."""
    idx_script = idx_sb = None
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s == SECTION_SCRIPT and idx_script is None:
            idx_script = i
        elif s == SECTION_STORYBOARD and idx_sb is None:
            idx_sb = i
    if idx_script is None or idx_sb is None or idx_sb <= idx_script:
        raise SystemExit("ERROR: required H2 anchors not found or out of order")

    s_end = len(lines)
    for j in range(idx_script + 1, len(lines)):
        if lines[j].startswith("## "):
            s_end = j
            break
    b_end = len(lines)
    for j in range(idx_sb + 1, len(lines)):
        if lines[j].startswith("## "):
            b_end = j
            break
    return (
        lines[:idx_script + 1],
        lines[idx_script + 1:s_end],
        lines[idx_sb + 1:b_end],
        lines[b_end:],
    )


def parse_script(script_lines: list[str]) -> list[str]:
    return [ln.strip() for ln in script_lines if ln.strip() and not ln.strip().startswith("#")]


def parse_shots(block_lines: list[str]) -> list[dict]:
    """Parse Scheme-A storyboard (plus legacy code-block prompts if present)."""
    shots: list[dict] = []
    cur: list[str] = []
    cut_note_lines: list[str] = []
    in_code = False
    in_cut_note = False
    pending_prompt: list[str] = []
    just_closed_cut_note = False

    def _attach_pending_prompt():
        if shots and pending_prompt and shots[-1]["visual_type"] in ("image", "ai_video"):
            if not shots[-1].get("prompt"):
                shots[-1]["prompt"] = "\n".join(pending_prompt).strip()
        pending_prompt.clear()

    for raw in block_lines:
        st = raw.strip()
        if not st:
            continue
        if re.match(r"^>\s*\[剪辑注开始(?:_[^\]]+)?\]", st):
            in_cut_note = True
            just_closed_cut_note = False
            cut_note_lines = []
            cur = []
            continue
        if re.match(r"^>\s*\[剪辑注结束(?:_[^\]]+)?\]", st):
            in_cut_note = False
            narr_parts = [ln for ln in cut_note_lines if ln]
            if narr_parts:
                shots.append({
                    "narration": "\n".join(narr_parts),
                    "filename": "",
                    "visual_type": "black_note",
                })
                just_closed_cut_note = True
            cut_note_lines = []
            continue
        if in_cut_note:
            content = st.lstrip(">").strip()
            if content:
                cut_note_lines.append(content)
            continue

        if st.startswith("```"):
            if in_code:
                _attach_pending_prompt()
            in_code = not in_code
            continue
        if in_code:
            pending_prompt.append(raw)
            continue

        m = IMAGE_RE.search(st)
        if m:
            fname = m.group(1).strip()
            if just_closed_cut_note and not cur and shots and shots[-1]["visual_type"] == "black_note":
                shots[-1]["filename"] = fname
                just_closed_cut_note = False
                continue
            just_closed_cut_note = False
            ext = Path(fname).suffix.lower()
            stem = Path(fname).stem.lower()
            if ext == ".svg":
                vtype = "dynamic_svg" if stem.endswith("d") else "static_svg"
            elif ext in VIDEO_EXTS:
                vtype = "ai_video"
            else:
                vtype = "image"
            shot = {
                "narration": " ".join(p for p in cur if p),
                "filename": fname,
                "visual_type": vtype,
            }
            if vtype in ("image", "ai_video"):
                shot["prompt"] = ""
            if vtype == "ai_video":
                shot["reference_image"] = ""
            shots.append(shot)
            cur = []
            continue

        just_closed_cut_note = False
        cur.append(st)

    _attach_pending_prompt()
    return shots


def renumber(shots: list[dict], episode: str) -> list[dict]:
    """Re-index ALL asset types (story/AI/SVG/recording) in one unified 1..M sequence."""
    for i, shot in enumerate(shots, start=1):
        vtype = shot["visual_type"]
        if vtype == "black_note":
            shot["shot_id"] = f"{episode}-{i}rec"
            if shot.get("filename"):
                ext = Path(shot["filename"]).suffix or ".mp4"
                shot["filename"] = f"{episode}-{i}rec{ext}"
            else:
                shot["filename"] = ""
        elif vtype == "ai_video":
            shot["shot_id"] = f"{episode}-{i}v"
            shot["filename"] = f"{episode}-{i}v.mp4"
        elif vtype == "dynamic_svg":
            shot["shot_id"] = f"{episode}-{i}d"
            shot["filename"] = f"{episode}-{i}d.svg"
        elif vtype == "static_svg":
            shot["shot_id"] = f"{episode}-{i}"
            shot["filename"] = f"{episode}-{i}.svg"
        else:
            shot["shot_id"] = f"{episode}-{i}"
            shot["filename"] = f"{episode}-{i}.png"
    return shots


def render_storyboard(shots: list[dict]) -> list[str]:
    """Render clean Scheme-A markdown without prompts or shooting/design descriptions."""
    out: list[str] = []
    for shot in shots:
        if shot["visual_type"] == "black_note":
            tag_suffix = ""
            if shot.get("shot_id"):
                tag_suffix = f"_{shot['shot_id']}"
            elif shot.get("filename"):
                tag_suffix = f"_{Path(shot['filename']).stem}"
            out.append(f"> [剪辑注开始{tag_suffix}]")
            for para in shot["narration"].splitlines():
                out.append(f"> {para}")
                out.append(">")
            if out[-1] == ">":
                out.pop()
            out.append(f"> [剪辑注结束{tag_suffix}]")
            out.append("")
            if shot.get("filename"):
                out.append(f"![[{shot['filename']}]]")
                out.append("")
        else:
            out.append(shot["narration"])
            out.append("")
            out.append(f"![[{shot['filename']}]]")
            out.append("")
    return out


def _norm_narration(text: str) -> str:
    return re.sub(r"\s+", "", text)


def _merge_existing_metadata(shots: list[dict], json_path: Path | None):
    if not json_path or not json_path.exists():
        return
    try:
        old = json.loads(json_path.read_text(encoding="utf-8"))
        by_key = {
            _norm_narration(sc.get("narration", "")): sc
            for sc in old.get("scenes", [])
            if sc.get("narration")
        }
        for s in shots:
            prev = by_key.get(_norm_narration(s["narration"]))
            if not prev:
                continue
            if s["visual_type"] in ("image", "ai_video") and not s.get("prompt"):
                s["prompt"] = prev.get("prompt", "")
            if s["visual_type"] == "ai_video" and not s.get("reference_image"):
                s["reference_image"] = prev.get("reference_image", "")
            if s["visual_type"] in ("dynamic_svg", "static_svg") and prev.get("animation_cycle_seconds") and not s.get("animation_cycle_seconds"):
                s["animation_cycle_seconds"] = prev.get("animation_cycle_seconds")
    except Exception:
        pass


def main() -> int:
    ap = argparse.ArgumentParser(description="Rebuild Scheme-A storyboard section and companion JSON")
    ap.add_argument("md", help="Episode markdown file")
    ap.add_argument("--replacements", help="JSON file: {old_text: new_text, ...}")
    ap.add_argument("--json-out", help="Companion JSON output path")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    md_path = Path(args.md).resolve()
    text = md_path.read_text(encoding="utf-8")

    if args.replacements:
        repl = json.loads(Path(args.replacements).read_text(encoding="utf-8"))
        for old, new in repl.items():
            if old not in text:
                print(f"[WARN] replacement source not found: {old[:40]}...", file=sys.stderr)
                continue
            text = text.replace(old, new)

    lines = text.splitlines()
    prefix, script_lines, block, suffix = split_sections(lines)
    script = parse_script(script_lines)
    shots = parse_shots(block)

    ep_m = re.search(r"第\s*(\d+)\s*集", md_path.stem)
    ep_num = ep_m.group(1) if ep_m else "XX"
    shots = renumber(shots, episode=ep_num)

    json_path = Path(args.json_out).resolve() if args.json_out else md_path.with_suffix(".json")
    _merge_existing_metadata(shots, json_path if json_path.exists() else None)

    script_join = "\n".join(script)
    shot_join = "\n".join(s["narration"] for s in shots)
    aligned = _norm_narration(script_join) == _norm_narration(shot_join)

    han_total = len(HAN_RE.findall(script_join))
    clip_out_of_range = []
    for i, s in enumerate(shots):
        n = len(HAN_RE.findall(s["narration"]))
        vt = s["visual_type"]
        if vt == "image" and not (MIN_CLIP_HAN <= n <= MAX_CLIP_HAN):
            clip_out_of_range.append((i + 1, vt, n, s["narration"]))
        elif vt == "ai_video" and not (MIN_CLIP_HAN <= n <= MAX_AI_CLIP_HAN):
            clip_out_of_range.append((i + 1, vt, n, s["narration"]))
    print(f"[i] total shots: {len(shots)} (故事图/AI视频单镜汉字上限: 故事图={MAX_CLIP_HAN}, AI多段首尾帧={MAX_AI_CLIP_HAN})")

    counts = {
        k: sum(1 for s in shots if s["visual_type"] == k)
        for k in ("image", "ai_video", "dynamic_svg", "static_svg", "black_note")
    }
    print(
        f"[i] total shots: {len(shots)} "
        f"(故事图 {counts['image']} | AI视频 {counts['ai_video']} | 动态SVG {counts['dynamic_svg']} | "
        f"静态SVG {counts['static_svg']} | 录屏 {counts['black_note']})"
    )
    print(f"[i] script 汉字: {han_total}")
    print(f"[i] 字画一致: {'PASS' if aligned else 'FAIL'}")
    print(f"[i] 故事图(15~35字)/AI视频(15~90字)单镜越界: {len(clip_out_of_range)}")
    for idx, vt, n, nar in clip_out_of_range:
        label = "AI视频" if vt == "ai_video" else "故事图"
        print(f"    {label}镜{idx} [{n}字]: {nar}")

    if args.dry_run:
        return 0 if (aligned and not clip_out_of_range) else 1

    new_block = render_storyboard(shots)
    new_lines = prefix + script_lines + [SECTION_STORYBOARD, ""] + new_block + suffix
    md_path.write_text("\n".join(new_lines).rstrip() + "\n", encoding="utf-8")

    existing_top: dict = {}
    if json_path.exists():
        try:
            old_data = json.loads(json_path.read_text(encoding="utf-8-sig"))
            for preserve_key in ("bgm_plan", "cover", "spec_version"):
                if preserve_key in old_data:
                    existing_top[preserve_key] = old_data[preserve_key]
        except Exception:
            pass

    scenes = []
    for i, s in enumerate(shots, start=1):
        entry = {
            "scene_index": i,
            "shot_id": s["shot_id"],
            "filename": s["filename"],
            "visual_type": s["visual_type"],
            "narration": s["narration"],
        }
        if s["visual_type"] == "ai_video":
            entry["reference_image"] = s.get("reference_image", "")
            entry["prompt"] = s.get("prompt", "")
            if s.get("keyframes"):
                entry["keyframes"] = s["keyframes"]
        elif s["visual_type"] == "image":
            entry["prompt"] = s.get("prompt", "")
        elif s["visual_type"] in ("dynamic_svg", "static_svg") and s.get("animation_cycle_seconds"):
            entry["animation_cycle_seconds"] = s["animation_cycle_seconds"]
        scenes.append(entry)

    payload = {
        "project": md_path.stem.split("：")[0],
        "episode": ep_num,
        "script_han_char_count": han_total,
        "shot_count": len(shots),
        **existing_top,
        "scenes": scenes,
    }
    json_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"[i] companion JSON written: {json_path}")
    return 0 if (aligned and not clip_out_of_range) else 1


if __name__ == "__main__":
    sys.exit(main())
