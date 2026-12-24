#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTICE_FILES = ("LICENSE", "THIRD_PARTY_NOTICES.md", "THIRD_PARTY_LICENSES.txt")
BURN_IMAGES = ("nuttx_lfsc.bin", "nuttx_lfsd.bin", "nuttx_romfs.bin", "nuttx_lromfs.bin")

# The third field identifies a license comment in a source file. An empty field
# means the license is a standalone file.
COMMON_LICENSES = (
    ("LVGL", "lvgl/LICENCE.txt", None),
    ("cJSON", "thirdparty/cJSON/cJSON.h", "Copyright"),
    ("MPack", "thirdparty/mpack/mpack.h", "Copyright"),
    ("SheenBidi", "thirdparty/sheenbidi/LICENSE", None),
    ("SheenBidi copyright", "thirdparty/sheenbidi/Source/SheenBidi.c", "Copyright"),
    ("TJpgDec", "lvgl/src/libs/tjpgd/tjpgd.c", "Copyright"),
    ("Unicode data", "thirdparty/licenses/Unicode-3.0", None),
    ("HarfBuzz", "thirdparty/harfbuzz/COPYING", None),
    ("HarfBuzz Unicode functions", "thirdparty/harfbuzz/src/hb-ucd.cc", "Copyright"),
    ("HarfBuzz Unicode data attribution", "thirdparty/harfbuzz/src/hb-unicode-emoji-table.hh", "The following tables are generated"),
    ("HarfBuzz ms-use", "thirdparty/harfbuzz/src/ms-use/COPYING", None),
)

SIMULATOR_LICENSES = (
    ("SDL2", "thirdparty/SDL2/LICENSE.txt", None),
    ("SDL2 HIDAPI (BSD option)", "thirdparty/SDL2/src/hidapi/LICENSE-bsd.txt", None),
    ("SDL2 yuv2rgb", "thirdparty/SDL2/src/video/yuv2rgb/LICENSE", None),
    ("stb_truetype", "lvgl/src/libs/tiny_ttf/stb_truetype_htcw.h", "ALTERNATIVE A - MIT License"),
    ("stb_rect_pack", "lvgl/src/libs/tiny_ttf/stb_rect_pack.h", "ALTERNATIVE A - MIT License"),
    ("OFL font licenses and attributions", "thirdparty/fonts/OFL.md", None),
)


def license_text(source: str, anchor: str | None) -> str:
    text = (ROOT / source).read_text(encoding="utf-8")
    if anchor is not None:
        offset = text.index(anchor)
        start = text.rindex("/*", 0, offset)
        end = text.index("*/", offset) + 2
        text = text[start:end]
    return text.strip()


def generate_notices(output_dir: Path, target: str, winpthread: bool) -> None:
    licenses = list(COMMON_LICENSES)
    if target == "simulator":
        licenses.extend(SIMULATOR_LICENSES)
    if winpthread:
        licenses.append(("MinGW winpthreads", "thirdparty/licenses/Winpthreads-COPYING", None))

    font_notice = "romfs/system/font/font.LICENSE"
    if (ROOT / font_notice).is_file():
        licenses.append(("System font supplied by the packager", font_notice, None))

    sections = ["Third-party license texts and copyright notices"]
    for name, source, anchor in licenses:
        sections.append(f"{name}\n{'=' * len(name)}\n\n{license_text(source, anchor)}")

    files = {name: (ROOT / name).read_bytes() for name in NOTICE_FILES[:2]}
    files[NOTICE_FILES[2]] = ("\n\n".join(sections) + "\n").encode("utf-8")

    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".notices-", dir=output_dir) as staging:
        for name, contents in files.items():
            destination = output_dir / name
            if destination.is_file() and destination.read_bytes() == contents:
                continue
            temporary = Path(staging) / name
            temporary.write_bytes(contents)
            temporary.replace(destination)


def pack_burn_archive(archive: Path, seven_zip: str) -> None:
    archive = archive.resolve()
    build_dir = archive.parent
    inputs = [build_dir / name for name in BURN_IMAGES]
    inputs.append(ROOT / "burn_plan.ini")
    inputs.extend(build_dir / "release_notices" / name for name in NOTICE_FILES)
    for path in inputs:
        if not path.is_file():
            raise FileNotFoundError(f"Required burn file was not found: {path}")

    # Absolute input paths make 7-Zip store the filenames at the archive root.
    with tempfile.TemporaryDirectory(prefix=".burn-package-", dir=build_dir) as staging:
        temporary = Path(staging) / archive.name
        subprocess.run([seven_zip, "a", "-t7z", str(temporary), *map(str, inputs)], check=True)
        temporary.replace(archive)


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare jy_app release files.")
    commands = parser.add_subparsers(dest="command", required=True)
    notices = commands.add_parser("notices")
    notices.add_argument("--output-dir", type=Path, required=True)
    notices.add_argument("--target", choices=("arm", "simulator"), required=True)
    notices.add_argument("--winpthread", action="store_true")
    burn = commands.add_parser("burn-archive")
    burn.add_argument("--archive", type=Path, required=True)
    burn.add_argument("--seven-zip", required=True)

    args = parser.parse_args()
    try:
        if args.command == "notices":
            generate_notices(args.output_dir, args.target, args.winpthread)
        else:
            pack_burn_archive(args.archive, args.seven_zip)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Packaging failed: {error}\n")


if __name__ == "__main__":
    main()
