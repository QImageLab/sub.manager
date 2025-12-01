#!/usr/bin/env python3
"""
clash2autoproxy.py
~~~~~~~~~~~~~~~~~~
Convert Clash rule files (*.list / *.txt) to AutoProxy / AutoProxyLite format.

Usage examples:
    # 合并多个文件到同一个输出
    python clash2autoproxy.py gfwlist_proxy.list QR_ipv6.list -o merged.txt

    # 使用通配符合并所有 .list 文件
    python clash2autoproxy.py *.list -o merged.txt

    # 递归整个目录并合并
    python clash2autoproxy.py rule/clash/ -o merged.ap.txt

    # 不指定 -o，则每个文件各出一个 *.autoproxy
    python clash2autoproxy.py rule/clash/gfwlist_proxy.list rule/clash/QR_google.list
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Iterable, Iterator, List, Set


# ---------- 核心转换逻辑 ---------- #
def clash_line_to_autoproxy(line: str) -> str | None:
    """Convert a single line of Clash rule to AutoProxy. Return None to skip."""
    line = line.strip()

    # NEW 👉 去掉 YAML 列表符号
    if line.startswith("- "):
        line = line[2:].lstrip()

    if not line or line.startswith(("#", ";", "//")):
        return None  # Ignore comments / blank lines

    # Pure domain (no rule type prefix)
    if re.fullmatch(r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}", line):
        return f"||{line}"

    fields = [f.strip() for f in line.split(",")]
    if len(fields) < 2:
        return None

    rule_type, value = fields[0].upper(), fields[1]

    match rule_type:
        case "DOMAIN-SUFFIX" | "DOMAIN":
            return f"||{value}"
        case "DOMAIN-KEYWORD":
            return f"*.{value}.*"
        case "IP-CIDR" | "IP-CIDR6":
            return value  # Keep CIDR as-is (AutoProxy doesn't fully support)
        case _:
            return f"! skipped: {line}"  # Comment out unsupported rule types


def convert_lines(lines: Iterable[str]) -> Iterator[str]:
    for ln in lines:
        converted = clash_line_to_autoproxy(ln)
        if converted is not None:
            yield converted


# ---------- 文件处理 ---------- #
def process_file(src: Path) -> List[str]:
    """Read a Clash rule file and return a list of converted lines."""
    with src.open(encoding="utf-8") as fin:
        return list(convert_lines(fin))


def walk_dir(folder: Path) -> List[Path]:
    """Return all *.list / *.txt files under folder (non‑recursive)."""
    return [p for p in folder.glob("*") if p.suffix in {".list", ".txt"}]


# ---------- CLI ---------- #
def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Convert Clash rule files or directories to AutoProxy format."
    )
    parser.add_argument(
        "paths",
        nargs="+",
        help="One or more rule files / directories. Directories will scan *.list & *.txt",
    )
    parser.add_argument(
        "-o",
        "--output",
        metavar="FILE",
        help="Merge all inputs into FILE. If omitted, each input file outputs its own *.autoproxy",
    )
    args = parser.parse_args()

    # Gather all rule files
    files: List[Path] = []
    for target_str in args.paths:
        target = Path(target_str).expanduser()
        if target.is_file():
            files.append(target)
        elif target.is_dir():
            files.extend(walk_dir(target))
        else:
            print(f"Warning: {target} not found, skipped.", file=sys.stderr)

    if not files:
        sys.exit("No valid input files found.")

    if args.output:
        # ---- Merge mode ----
        merged: Set[str] = set()
        for f in files:
            merged.update(process_file(f))
        out_lines = sorted(merged)  # Optional: sort for neatness
        out_path = Path(args.output).expanduser()
        out_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
        print(f"[OK] Merged {len(files)} files -> {out_path}")
    else:
        # ---- Individual output mode ----
        for f in files:
            converted = process_file(f)
            out_file = f.with_suffix(f.suffix + ".autoproxy")
            out_file.write_text("\n".join(converted) + "\n", encoding="utf-8")
            print(f"[OK] {f} -> {out_file}")


if __name__ == "__main__":
    main()
