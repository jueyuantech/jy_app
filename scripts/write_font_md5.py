#!/usr/bin/env python3
"""计算源 TTF 的 MD5，写入 ROMFS 的 font.md5；点阵和 TTF 产品使用同一口径。"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path


def calculate_md5(path: Path) -> str:
    """分块计算源 TTF 的 MD5，避免将整个字库加载到内存。"""
    digest = hashlib.md5()
    with path.open("rb") as font_file:
        for chunk in iter(lambda: font_file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--font",
        required=True,
        type=Path,
        help="用于生成系统字库的源 TTF 路径",
    )
    parser.add_argument("--output", type=Path, help="输出摘要路径，默认源 TTF 同目录 font.md5")
    return parser.parse_args()


def main() -> int:
    """生成源 TTF 摘要文件。"""
    args = parse_args()
    font_path = args.font.resolve()
    if not font_path.is_file():
        raise FileNotFoundError(f"font file not found: {font_path}")

    output_path = args.output.resolve() if args.output else font_path.with_name("font.md5")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = output_path.with_name(f"{output_path.name}.tmp")
    temporary_path.write_text(calculate_md5(font_path), encoding="ascii")
    temporary_path.replace(output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
