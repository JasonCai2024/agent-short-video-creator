#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Specification Resolver for Short Video Creator Agent.
Dynamically resolves the latest version of creation specifications in:
E:\\BaiduSyncdisk\\WorkSpace\\社交媒体\\创作规范\\
Uses semantic version parsing (e.g., v2.15 > v2.2, v6.1 > v5.9) to guarantee
referencing the newest standard without breaking on version bumps.

Usage:
  python spec_resolver.py [--key 2.1] [--all]
"""

import re
import sys
import argparse
from pathlib import Path

SPEC_DIR = Path(r"E:\BaiduSyncdisk\WorkSpace\社交媒体\创作规范")

SPEC_PREFIX_MAP = {
    "2.1": "2.1 短视频口播文案写作规范",
    "2.1.1": "2.1.1 短视频口播文案个人风格与语感基准",
    "2.2": "2.2 短视频口播文案",
    "2.3": "2.3 短视频标题话题及封面设计规范",
    "2.4": "2.4 短视频口播文案分镜配图规范",
    "2.4.1": "2.4.1 短视频分镜视听与提示词审计规范",
    "2.5": "2.5 短视频AI背景音乐与情绪流设计规范",
    "2.6": "2.6 短视频发布数据复盘与迭代规范",
    "1.0": "1.0 业务体系与个人品牌战略",
    "1.1": "1.1 账号定位与内容运营规范",
    "1.2": "1.2 短视频选题与内容矩阵运营规范",
}


def parse_version_tuple(filename: str) -> tuple:
    """Extract version numbers like 'v2.15' -> (2, 15), 'v6.1' -> (6, 1)."""
    m = re.search(r"_v?(\d+(?:\.\d+)+)", filename)
    if m:
        parts = m.group(1).split(".")
        try:
            return tuple(int(x) for x in parts)
        except ValueError:
            pass
    m_single = re.search(r"_v?(\d+)", filename)
    if m_single:
        try:
            return (int(m_single.group(1)), 0)
        except ValueError:
            pass
    return (0, 0)


def resolve_spec(prefix_or_key: str, spec_dir: Path = SPEC_DIR) -> Path | None:
    """
    Find the newest version of a specification by prefix or key.
    E.g., resolve_spec('2.1') -> Path('.../短视频创作/2.1 短视频口播文案写作规范_v6.1.md')
    Searches in 短视频创作/ subfolder first, then falls back to root spec_dir.
    """
    prefix = SPEC_PREFIX_MAP.get(prefix_or_key, prefix_or_key)
    if not spec_dir.exists():
        return None

    # Search in 短视频创作/ subfolder, root spec_dir, and fallback 待迁移/
    search_dirs = [spec_dir / "短视频创作", spec_dir, spec_dir / "待迁移"]

    candidates = []
    for d in search_dirs:
        if not d.exists():
            continue
        for f in d.glob("*.md"):
            if f.name.startswith(prefix) and not re.search(r"副本|backup", f.name, re.IGNORECASE):
                ver = parse_version_tuple(f.name)
                candidates.append((ver, f.stat().st_mtime, f))

    if not candidates:
        return None

    # Sort descending by semantic version tuple, then by mtime
    candidates.sort(key=lambda x: (x[0], x[1]), reverse=True)
    return candidates[0][2]


def resolve_all_specs(spec_dir: Path = SPEC_DIR) -> dict[str, Path | None]:
    """Resolve all known core specifications to their latest files."""
    return {k: resolve_spec(k, spec_dir) for k in SPEC_PREFIX_MAP}


def main():
    parser = argparse.ArgumentParser(description="Resolve latest creation specification files")
    parser.add_argument("--key", default="", help="Spec key (e.g. 2.1, 2.2, 2.3)")
    parser.add_argument("--all", action="store_true", help="Print all resolved specs")
    parser.add_argument("--dir", default=str(SPEC_DIR), help="Specification directory")
    args = parser.parse_args()

    sdir = Path(args.dir)
    if args.key:
        res = resolve_spec(args.key, sdir)
        if res:
            print(f"[{args.key}] Latest: {res.name}")
            print(f"       Path: {res.resolve()}")
            return 0
        else:
            print(f"Error: Specification for '{args.key}' not found in {sdir}", file=sys.stderr)
            return 1

    print("=" * 72)
    print("📚 自媒体创作规范动态版本解析 (Dynamic Spec Resolver)")
    print(f"📁 规范目录: {sdir}")
    print("-" * 72)
    all_res = resolve_all_specs(sdir)
    for k, p in all_res.items():
        desc = SPEC_PREFIX_MAP[k]
        if p and p.exists():
            v = parse_version_tuple(p.name)
            v_str = ".".join(str(x) for x in v)
            print(f"  ✅ [{k}] {p.name:<42} (版本: v{v_str})")
        else:
            print(f"  ❌ [{k}] {desc:<42} (未找到匹配文件)")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    sys.exit(main())
