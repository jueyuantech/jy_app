"""Embed the product's screen-off image so the last frame needs no file I/O."""

import sys
from pathlib import Path

from PIL import Image


def generate(source: Path, header: Path) -> None:
    with Image.open(source) as image:
        pixels = image.convert("L")
    header.parent.mkdir(parents=True, exist_ok=True)
    data = pixels.tobytes()
    rows = [", ".join(map(str, data[i:i + 16])) for i in range(0, len(data), 16)]
    header.write_text(
        '#pragma once\n#include <lvgl/lvgl.h>\n\n'
        'static const uint8_t screen_off_pixels[] = {\n    '
        + ',\n    '.join(rows)
        + '\n};\nstatic const lv_image_dsc_t screen_off_image = {\n'
        '    .header = { .magic = LV_IMAGE_HEADER_MAGIC, .cf = LV_COLOR_FORMAT_L8,\n'
        f'                .w = {pixels.width}, .h = {pixels.height}, .stride = {pixels.width} }},\n'
        '    .data = screen_off_pixels, .data_size = sizeof(screen_off_pixels)\n};\n',
        encoding="utf-8",
    )


if __name__ == "__main__":
    generate(Path(sys.argv[1]), Path(sys.argv[2]))
