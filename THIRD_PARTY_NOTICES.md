# Third-party licenses and notices

The [project license](LICENSE) covers project code that JYTek has the right to license. Third-party code, fonts, and other assets are governed by their respective terms. Keep the notices and license texts that apply to the files and binaries you distribute.

Simulator installations and burn packages include `THIRD_PARTY_LICENSES.txt` alongside this notice. It contains the applicable runtime license texts and the local system font notice when the packager supplies one. Relative source links below identify files in the source repository.

## Runtime components

| Component | Where used | License and copyright notices |
| --- | --- | --- |
| LVGL 9.2.1 with local changes | ARM `uimain` and desktop simulator | MIT. [LVGL license](lvgl/LICENCE.txt) |
| cJSON 1.7.19 | ARM `uimain` and desktop simulator | MIT. Copyright (c) 2009–2017 Dave Gamble and cJSON contributors. [License in the source](thirdparty/cJSON/cJSON.h#L1-L21) |
| MPack 1.1.1 | ARM `uimain` and desktop simulator | MIT. Copyright (c) 2015–2021 Nicholas Fraser and the MPack authors. [License in the source](thirdparty/mpack/mpack.h#L1-L21) |
| SheenBidi 3.0.0 with local changes | Bidirectional text in ARM `uimain` and the desktop simulator | Apache-2.0. Copyright Muhammad Tayyab Akram, as identified in each source file. [License](thirdparty/sheenbidi/LICENSE) · [Local changes](thirdparty/sheenbidi/VENDORED.md) |
| HarfBuzz 14.2.1 with local changes | Text shaping in ARM `uimain` and the desktop simulator | Old MIT and applicable file-level notices. [COPYING](thirdparty/harfbuzz/COPYING) · [Microsoft MIT notice for `ms-use`](thirdparty/harfbuzz/src/ms-use/COPYING) · [Local changes](thirdparty/harfbuzz/VENDORED.md) |
| SDL2 2.32.10 | Statically linked into the desktop simulator | zlib. Copyright (C) 1997–2025 Sam Lantinga. [License](thirdparty/SDL2/LICENSE.txt) · [Source version](thirdparty/SDL2/JY_APP_SOURCE.md) |
| HIDAPI and yuv2rgb | Included in the SDL2 source tree | HIDAPI offers alternative licenses, including BSD-3-Clause. yuv2rgb is BSD-3-Clause. [HIDAPI license options](thirdparty/SDL2/src/hidapi/LICENSE.txt) · [HIDAPI BSD license](thirdparty/SDL2/src/hidapi/LICENSE-bsd.txt) · [yuv2rgb license](thirdparty/SDL2/src/video/yuv2rgb/LICENSE) |
| TJpgDec R0.03 | LVGL JPEG decoder enabled for ARM and the desktop simulator | ChaN's license permits use, modification, and redistribution and requires retaining the copyright notice in source distributions. [License in the source](lvgl/src/libs/tjpgd/tjpgd.c#L1-L12) |
| Tiny TTF / stb | LVGL font engine enabled for the desktop simulator | `stb_truetype` and `stb_rect_pack` offer MIT or public-domain terms. [stb_truetype license](lvgl/src/libs/tiny_ttf/stb_truetype_htcw.h#L5555) · [stb_rect_pack license](lvgl/src/libs/tiny_ttf/stb_rect_pack.h#L594) |

HarfBuzz includes generated tables based on Unicode data. Retain the [data attribution in the source](thirdparty/harfbuzz/src/hb-unicode-emoji-table.hh#L1-L17) and the [Unicode data license](thirdparty/licenses/Unicode-3.0) when distributing covered data. [Unicode license source](https://www.unicode.org/license.txt)

The vendored source trees also contain optional components and examples. Their file-level terms apply when those files are redistributed, including when they are excluded from the build.

- LVGL includes [LZ4 (BSD-2-Clause)](lvgl/src/libs/lz4/LICENSE), [TLSF (BSD-3-Clause)](lvgl/src/stdlib/builtin/lv_tlsf.h#L18-L38), [LodePNG (zlib)](lvgl/src/libs/lodepng/lodepng.c#L1-L23), [QR Code generator (MIT)](lvgl/src/libs/qrcode/qrcodegen.c#L1-L24), [ThorVG (MIT)](lvgl/src/libs/thorvg/tvgPaint.h#L1-L20), [RapidJSON (MIT and file-level terms)](lvgl/src/libs/thorvg/rapidjson/rapidjson.h#L1-L16), and a [FreeType configuration header](lvgl/src/libs/freetype/ftoption.h#L1-L14) covered by the [FreeType Project License](https://freetype.org/license.html).
- SDL2 includes [test programs in the public domain](thirdparty/SDL2/test/COPYING), the separate [Unifont license](thirdparty/SDL2/test/unifont-13.0.06-license.txt), [visual test tools (zlib)](thirdparty/SDL2/visualtest/COPYING.txt), and a [bitmap font example license](thirdparty/SDL2/Xcode-iOS/Demos/data/bitmapfont/license.txt).

## Fonts

- The system font is supplied locally at `romfs/system/font/font.ttf`. Distributing the input font or a firmware or simulator build that includes it requires compliance with that font's terms. [System font setup](docs/readme.md#supply-a-system-font)
- The [SIL Open Font License 1.1 and font copyright notices](thirdparty/fonts/OFL.md) cover the Noto originals, the Khmer, Lao, and Tamil Noto subsets from Google Fonts, and the listed OFL fonts in LVGL. The OFL permits bundling covered fonts with software. Preserve the font copyright notices and OFL text, keep derivatives under the OFL, and respect declared Reserved Font Names. See the [Noto source inventory](thirdparty/fonts/README.md) and [subset provenance](thirdparty/fonts/asean/sources.json).
- The desktop simulator enables LVGL's generated Montserrat fonts, which include Font Awesome Free symbol glyphs. The font portions are under OFL-1.1. Font Awesome Free applies different terms to icons supplied as SVG or JavaScript and retains its trademark rules. [Font Awesome Free license](https://fontawesome.com/license/free) · [LVGL simulator font configuration](cmake/SimulatorCommon.cmake#L41-L44)
- The Unscii-8 font and LVGL's generated Unscii-8 font use the public-domain variant identified by the author. [Unscii upstream terms](https://viznut.fi/unscii/) · [LVGL Unscii-8](lvgl/src/font/lv_font_unscii_8.c)
- The LVGL source tree includes DejaVu Sans, whose Bitstream Vera and Arev notices are in the font metadata and in the [DejaVu license](https://dejavu-fonts.github.io/License.html). The Ubuntu Medium example font identifies the [Ubuntu Font Licence 1.0](https://canonical.com/legal/font-licence) in its metadata.

## External SDK and build tools

ARM builds use an external `jy_os_sdk` archive or a local SDK cache. The archive's NuttX, BES, and other vendor components are governed by the terms supplied with the specific SDK. [SDK configuration](cmake/OsSdk.cmake#L41-L106) · [NuttX licensing](https://nuttx.apache.org/docs/latest/introduction/licensing.html)

The build also uses separately installed tools such as Python, Pillow, fontTools, littlefs-python, and 7-Zip. If an installer bundles those tools, include the notices for the versions actually shipped. The simulator package includes the [winpthreads notice](thirdparty/licenses/Winpthreads-COPYING) when it installs `libwinpthread-1.dll`. [Winpthreads upstream notice](https://github.com/mingw-w64/mingw-w64/blob/master/mingw-w64-libraries/winpthreads/COPYING)

## Commercially licensed KWS binaries

JYTek has confirmed that it purchased the rights to use the wake-word firmware and model in the default left-side ROMFS. Public distribution of these binaries, either as standalone files or in a ROMFS image, is governed by the applicable purchase and license terms. [KWS firmware](left_romfs/kws/kws_firmware.bin) · [KWS model](left_romfs/kws/kws_model.bin) · [ROMFS configuration](cmake/TargetConfig.cmake#L12-L21)

## Assets and code with unverified redistribution rights

Inclusion in this repository does not grant redistribution rights for the following items. Confirm permission or replace or omit the files before making a public source or binary distribution that contains them.

| Item | What to verify |
| --- | --- |
| [`thirdparty/i18n`](thirdparty/i18n) | This code is compiled into both targets and has no identified upstream or license notice. Confirm provenance and licensing before including it in a public distribution. |
| Product logos, images, and audio, and remaining vendored sample assets such as the [HarfBuzz WASM test font](thirdparty/harfbuzz/src/wasm/sample/c/test.ttf) | Confirm provenance and reuse rights for the specific assets shipped. Product names, logos, and trademarks are subject to their own terms. |
