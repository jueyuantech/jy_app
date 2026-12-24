# -*- coding: utf-8 -*-
"""将 TTF 矢量字库转换为点阵字库二进制文件。

用法:
    python generate_bitmap_font.py --font font.ttf --output font.bin \
        --size 32 --bpp 8

输出二进制格式 (小端):
    Header (32 字节):
        magic[4]      = "JYBF"
        version       uint8   = 1
        bpp           uint8   (1/2/4/8)
        base_size     uint8   (基准字号, 像素)
        line_height   uint8   (基准字号下的行高, 像素)
        base_line     uint8   (基准字号下的基线距底部, 像素)
        glyph_count   uint32
        reserved[3]
        layout_magic[4]  = "SHAP"
        layout_offset uint32  排版表在文件中的起始偏移
        layout_size   uint32  排版表字节数
        padding[4]

    Glyph table (按索引键升序, 每项 24 字节):
        unicode       uint32  Unicode 码点，或 0x110000 + 原字体 glyph ID
        adv_w         uint32  (基准字号下的 advance width, 像素)
        box_w         uint16  (字形包围盒宽度)
        box_h         uint16  (字形包围盒高度)
        ofs_x         int16   (左侧 bearing, 原点向右为正)
        ofs_y         int16   (LVGL 约定: bitmap_top - box_h,
                               bitmap_top 为字形顶部到基线的距离, 向上为正)
        bitmap_offset uint32  (位图在文件中的起始偏移)
        bitmap_size   uint32  (位图字节数)

    Bitmap data:
        按 bpp 打包的灰度位图, 逐行存储, MSB 优先。
        每个 glyph ID 只渲染一次，Unicode 和 glyph ID 索引共享位图和度量。
        位图区之后按 4 字节对齐追加 SFNT 排版表。
"""
from __future__ import annotations

import argparse
import io
import struct
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from fontTools.ttLib import TTFont
from fontTools.ttLib.sfnt import SFNTWriter
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

if TYPE_CHECKING:
    from PIL import ImageFont

HEADER_MAGIC = b"JYBF"
HEADER_SIZE = 32
GLYPH_ENTRY_SIZE = 24
GLYPH_ID_BASE = 0x110000
PILLOW_VERSION = "11.3.0"
FREETYPE_VERSION = "2.13.3"


def prepare_rasterizer() -> None:
    """固定光栅化版本，避免不同宿主生成不同的字形边界和灰度。"""
    # CMake 在构建目录中运行脚本。依赖独立于系统 Python，也不会进入 ROMFS。
    tag = sysconfig.get_config_var("SOABI") or sys.implementation.cache_tag
    cache = Path.cwd() / ".cache" / f"pillow-{PILLOW_VERSION}-{tag}"
    if not cache.is_dir():
        # 在子进程检查宿主，避免提前加载另一版本的 PIL 原生模块。
        probe = subprocess.run(
            [sys.executable, "-c", "from PIL import __version__, features; "
             "print(__version__, features.version('freetype2'))"],
            capture_output=True, text=True,
        )
        if probe.returncode == 0 and probe.stdout.strip() == f"{PILLOW_VERSION} {FREETYPE_VERSION}":
            return

        print(f"[INFO] Installing Pillow=={PILLOW_VERSION} into {cache}", file=sys.stderr)
        cache.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=cache.parent) as tmp:
            target = Path(tmp) / "pillow"
            subprocess.run([
                sys.executable, "-m", "pip", "install", "--disable-pip-version-check",
                "--only-binary=:all:", "--no-deps", "--target", str(target),
                f"Pillow=={PILLOW_VERSION}",
            ], check=True)
            try:
                target.rename(cache)
            except OSError:
                if not cache.is_dir():  # 并行构建可能已先完成安装。
                    raise
    sys.path.insert(0, str(cache))

    from PIL import __version__, features

    if __version__ != PILLOW_VERSION or features.version("freetype2") != FREETYPE_VERSION:
        raise RuntimeError(f"点阵生成需要 Pillow {PILLOW_VERSION} 和 FreeType {FREETYPE_VERSION}")


def scale_metric(value: int, size: int, units: int) -> int:
    """从 TTF 原始度量作整数四舍五入，与 host SDK 点阵基准度量一致。"""
    return (value * size + units // 2) // units


def render_glyph(font: ImageFont.FreeTypeFont, ch: str, advance: int):
    """渲染单个字符，返回 (adv_w, box_w, box_h, ofs_x, ofs_y, pixels_bytes)。

    使用 L 模式 (8 位灰度) 渲染后按 bpp 打包。

    LVGL ofs_y 约定 (来自 lv_freetype_glyph.c):
        ofs_y = bitmap_top - box_h
    其中 bitmap_top 是字形顶部到基线的距离 (向上为正)。
    LVGL 定位: y1_top = baseline_y - box_h - ofs_y = baseline_y - bitmap_top。

    使用 anchor="ls" (left-baseline) 获取相对基线的 bbox:
        y0 = 字形顶部相对基线 (向上为负)
        y1 = 字形底部相对基线 (向下为正)
        bitmap_top = -y0
        ofs_y = bitmap_top - box_h = -y0 - (y1 - y0) = -y1
    """
    try:
        bbox = font.getbbox(ch, anchor="ls")
    except Exception:
        bbox = None
    if bbox is None:
        return None

    x0, y0, x1, y1 = bbox
    box_w = x1 - x0
    box_h = y1 - y0
    if box_w <= 0 or box_h <= 0:
        # 空格等不可见字符：仍记录 advance，无位图
        return (advance, 0, 0, 0, 0, b"")

    # 渲染到与字形包围盒等大的画布
    from PIL import Image, ImageDraw

    img = Image.new("L", (box_w, box_h), 0)
    draw = ImageDraw.Draw(img)
    draw.text((-x0, -y0), ch, font=font, fill=255, anchor="ls")
    pixels = img.tobytes()

    # ofs_x = x0 (左侧 bearing), ofs_y = -y1 (LVGL 约定: bitmap_top - box_h)
    return (advance, box_w, box_h, x0, -y1, pixels)


def pack_pixels(raw: bytes, bpp: int) -> bytes:
    """将 8bpp 灰度按目标 bpp 打包。"""
    if bpp == 8:
        return raw
    if bpp == 1:
        out = bytearray()
        for i in range(0, len(raw), 8):
            byte = 0
            for j in range(8):
                if i + j < len(raw) and raw[i + j] >= 128:
                    byte |= 1 << (7 - j)
            out.append(byte)
        return bytes(out)
    if bpp == 2:
        out = bytearray()
        for i in range(0, len(raw), 4):
            byte = 0
            for j in range(4):
                v = raw[i + j] if i + j < len(raw) else 0
                v = min(3, v >> 6)
                byte |= v << (6 - j * 2)
            out.append(byte)
        return bytes(out)
    if bpp == 4:
        out = bytearray()
        for i in range(0, len(raw), 2):
            hi = min(15, raw[i] >> 4)
            lo = min(15, raw[i + 1] >> 4) if i + 1 < len(raw) else 0
            out.append((hi << 4) | lo)
        return bytes(out)
    raise ValueError(f"unsupported bpp: {bpp}")


def compute_line_metrics(ttf: TTFont, size: int):
    """根据 TTF 的 hhea/ascent/descent 计算行高和基线。"""
    hhea = ttf["hhea"]
    upem = ttf["head"].unitsPerEm
    ascent = hhea.ascent
    descent = hhea.descent
    line_gap = getattr(hhea, "lineGap", 0)
    line_height = scale_metric(ascent - descent + line_gap, size, upem)
    # base_line: 基线距行底部的距离 = descent 的绝对值 (向下为正)
    base_line = scale_metric(-descent, size, upem)
    return line_height, base_line


def shaping_tables(ttf: TTFont) -> bytes:
    """Build a read-only SFNT with original glyph IDs and OpenType layout tables."""
    tags = [tag for tag in ("head", "maxp", "hhea", "hmtx", "cmap", "GDEF",
                            "GSUB", "GPOS", "kern", "BASE", "OS/2") if tag in ttf]
    stream = io.BytesIO()
    writer = SFNTWriter(stream, len(tags), ttf.sfntVersion)
    for tag in tags:
        writer[tag] = ttf.reader[tag]
    writer.close()
    return stream.getvalue()


def render_glyphs(path: Path, size: int, bpp: int):
    """按原始 glyph ID 顺序渲染，包括只在 GSUB 替换后出现的字形。"""
    prepare_rasterizer()
    from PIL import ImageFont

    with TTFont(path, recalcBBoxes=False, recalcTimestamp=False) as ttf:
        order = ttf.getGlyphOrder()
        units = ttf["head"].unitsPerEm
        advances = ttf["hmtx"].metrics
        # 保留原映射供 FreeType 识别文字类别，另用空闲的私用码点直接访问字形。
        cmap = CmapSubtable.newSubtable(12)
        cmap.platformID, cmap.platEncID, cmap.language = 3, 10, 0
        cmap.cmap = ttf.getBestCmap().copy()
        aliases = []
        codepoint = 0xF0000
        for name in order:
            while codepoint in cmap.cmap or codepoint in (0xFFFFE, 0xFFFFF):
                codepoint += 1
            if codepoint > 0x10FFFD:
                raise ValueError("点阵字库缺少可用的私用码点")
            cmap.cmap[codepoint] = name
            aliases.append(chr(codepoint))
            codepoint += 1
        ttf["cmap"].tables = [cmap]
        stream = io.BytesIO()
        ttf.save(stream)
    stream.seek(0)
    font = ImageFont.truetype(stream, size, layout_engine=ImageFont.Layout.BASIC)
    for gid, name in enumerate(order):
        advance = scale_metric(advances[name][0], size, units)
        metrics = render_glyph(font, aliases[gid], advance)
        if metrics is None:
            raise ValueError(f"could not rasterize glyph {gid} ({name})")
        adv, w, h, x, y, raw = metrics
        yield (adv, w, h, x, y, pack_pixels(raw, bpp))
        if (gid + 1) % 5000 == 0:
            print(f"  rendered {gid + 1}/{len(order)} glyphs...", file=sys.stderr)


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert TTF to bitmap font binary")
    parser.add_argument("--font", type=Path, required=True, help="输入 TTF 文件")
    parser.add_argument("--output", type=Path, required=True, help="输出点阵字库 bin 文件")
    parser.add_argument("--size", type=int, default=32, help="基准字号 (像素)")
    parser.add_argument("--bpp", type=int, default=8, choices=[1, 2, 4, 8], help="位深")
    args = parser.parse_args()
    if not 1 <= args.size <= 255:
        parser.error("基准字号必须在 1–255 之间")

    if not args.font.exists():
        print(f"[ERROR] font not found: {args.font}", file=sys.stderr)
        return 1

    ttf = TTFont(args.font)
    cmap = ttf.getBestCmap()
    line_height, base_line = compute_line_metrics(ttf, args.size)
    if not 1 <= line_height <= 255 or not 0 <= base_line <= 255:
        parser.error("基准字号对应的行高或基线超出点阵文件格式范围")

    # 两种索引按键升序写入，均指向同一份字形，避免宿主排版差异导致重复打包。
    glyphs = list(render_glyphs(args.font, args.size, args.bpp))
    entries = [(cp, ttf.getGlyphID(name)) for cp, name in sorted(cmap.items()) if cp < GLYPH_ID_BASE]
    entries.extend((GLYPH_ID_BASE + gid, gid) for gid in range(len(glyphs)))
    glyph_count = len(entries)
    data_offset = HEADER_SIZE + glyph_count * GLYPH_ENTRY_SIZE

    # 写 header
    out = bytearray()
    out += HEADER_MAGIC
    out += struct.pack("<BBB", 1, args.bpp, args.size)
    out += struct.pack("<BB", line_height & 0xFF, base_line & 0xFF)
    out += struct.pack("<I", glyph_count)
    out += b"\x00" * (HEADER_SIZE - len(out))  # 在偏移 16 回填排版表信息。

    # 不同 glyph ID 也可能有完全相同的像素。
    pixels = bytearray()
    offsets = {}
    for key, gid in entries:
        adv_w, box_w, box_h, ofs_x, ofs_y, packed = glyphs[gid]
        offset = offsets.get(packed)
        if offset is None:
            offset = data_offset + len(pixels)
            pixels.extend(packed)
            offsets[packed] = offset
        out.extend(struct.pack("<IIHHhhII", key, adv_w, box_w, box_h, ofs_x,
                               ofs_y, offset, len(packed)))
    out.extend(pixels)
    out.extend(bytes(-len(out) % 4))
    layout = shaping_tables(ttf)
    struct.pack_into("<4sII", out, 16, b"SHAP", len(out), len(layout))
    out.extend(layout)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(out)

    total_size = len(out)
    print(
        f"[OK] bitmap font generated: {args.output}  "
        f"glyphs={glyph_count}  size={args.size}px  bpp={args.bpp}  "
        f"line_height={line_height}  base_line={base_line}  "
        f"Pillow={PILLOW_VERSION}  FreeType={FREETYPE_VERSION}  "
        f"total={total_size} bytes ({total_size / 1024 / 1024:.2f} MB)",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
