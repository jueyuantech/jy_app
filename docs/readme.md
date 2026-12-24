<div align="center">
  <a href="https://www.floatairos.com">
    <img src="images/logo.png" alt="JYtek" width="120">
  </a>
  <br>
  <a href="https://www.floatairos.com">
    <img src="images/floatair.png" alt="Floatair" width="320">
  </a>

  <h1>Floatair</h1>

  <p><strong>Firmware Application Layer for JY Smart Glasses</strong></p>
  <p>Protocol Runtime · System Services · UI Infrastructure · Simulator · Firmware Delivery</p>

  <p>
    <a href="readme_cn.md">中文</a> ·
    <a href="datapath_v3_protocol.md">Protocol</a> ·
    <a href="FloatairBoard.md">Board Setup</a> ·
    <a href="FloatairSimulator.md">Desktop Simulator</a>
  </p>
</div>

## What is Floatair?

Floatair's firmware application layer connects phone-side protocols, the glasses system runtime, and LVGL UI. `jy_app` is the engineering implementation of that layer, covering business pages, system-service adapters, shared UI infrastructure, desktop simulation, ARM builds, and burn-package delivery.

## Licensing and commercial use

Project code that JYTek has the right to license is available under the [PolyForm Noncommercial License 1.0.0](../LICENSE). You may use, modify, and redistribute that code free of charge for noncommercial purposes permitted by the license.

Before using the project code or a modified version commercially, individuals and companies must contact JYTek and sign a separate license agreement. Examples of commercial use include integrating the code into glasses or firmware sold to customers and using it to provide paid services to other users. [Commercial licensing contact](mailto:service@jytekai.com)

Third-party components and assets are governed by their respective terms. See the [third-party notices](../THIRD_PARTY_NOTICES.md) for licenses, attributions, and assets with unverified redistribution rights.

## Supply a system font

Both the ARM app and the desktop simulator require a locally supplied font at `romfs/system/font/font.ttf`. Choose a static TrueType `.ttf` font you have permission to use and that covers your target languages. Run these commands from the repository root.

```sh
mkdir -p romfs/system/font
cp /path/to/your-font.ttf romfs/system/font/font.ttf
```

On Windows, use PowerShell.

```powershell
New-Item -ItemType Directory -Force romfs/system/font | Out-Null
Copy-Item -Force 'C:/path/to/your-font.ttf' 'romfs/system/font/font.ttf'
```

For a build check, you can copy the OFL-licensed test fixture at `lvgl/tests/src/test_files/fonts/noto/NotoSansSC-Regular.ttf`. Follow the font's license when distributing it or any build that contains it.

To include the locally supplied font's copyright and license text in `THIRD_PARTY_LICENSES.txt`, save those terms as a UTF-8 file at `romfs/system/font/font.LICENSE` before building the release.

To change fonts, overwrite the local file and rebuild. The default `jytek` product converts it to `font.bin` using `Pillow` and `fontTools` in the build's Python environment. Products using TTF mode copy the TTF into the output. The build also updates `font.md5`. Restart the simulator after rebuilding. For a device, rebuild the burn package and flash the updated `nuttx_romfs.bin`. The font partition is limited to 16 MiB. [Board setup](FloatairBoard.md) · [Desktop simulator](FloatairSimulator.md)

## Capabilities

| Capability | Description |
| --- | --- |
| Protocol Runtime | Parse Datapath V3 app-layer messages, dispatch business commands, and send unified ACK / NACK replies |
| System Services | Handle device info, system config, runtime state, notifications, files, and popup messages |
| UI Infrastructure | Provide page framework, routing, shared widgets, status bar, toast, overlay, and roller primitives |
| Application Modules | Host Transcribe, Translate, AI, Prompter, Gallery, power on/off, and language selection pages |
| Simulator Workflow | Support desktop simulator, event panel, and ADB forwarding workflows |
| Firmware Delivery | Manage ARM firmware target, resource packaging, OS SDK cache, and `.7z` burn-package generation |

## From Development to Delivery

| Stage | Entry | Result |
| --- | --- | --- |
| Protocol integration | [datapath_v3_protocol.md](datapath_v3_protocol.md) | Host-to-glasses commands, fields, return values, and error codes |
| Page development | `apps/<app_name>/` + `common/widgets/` | Business pages, message handlers, and reusable UI interactions |
| Simulator validation | [FloatairSimulator.md](FloatairSimulator.md) | Local validation for pages, events, and integration flows |
| ARM build | `scripts/develop.sh` / `scripts/develop.bat` | Firmware app-layer ELF and resource images |
| Release packaging | `scripts/package.sh` / `scripts/package.bat` | `build/H6_APP_<tag>-<count>-g<hash>.7z` burn package |

## Preview

Floatair includes a desktop simulator for page development, state validation, and input-event debugging. The simulator covers typical glasses UI surfaces such as language selection, app entry, and AI conversation pages.

<p align="center">
  <img src="images/simulator-language.png" alt="Floatair language selection page" width="31%">
  <img src="images/simulator-home.png" alt="Floatair app entry page" width="31%">
  <img src="images/simulator-ai.png" alt="Floatair AI page" width="31%">
</p>

The event pad simulates system inputs such as Host connection, battery, wear state, touch gestures, IMU events, time sync, and phone state.

<p align="center">
  <img src="images/simulator-event-pad.png" alt="Floatair OS event pad" width="520">
</p>

The `.7z` burn package generated by `scripts/package.*` can be loaded directly by JY Burn Tool:

- Load the `.7z` firmware package, refresh serial ports, and select the matching COM port in the left or right device panel.
- Confirm that the left and right ports are not reversed before burning; reversed ports make the glasses show `LR ERROR`.
- Use the panel log, progress bar, and `Retry` / `Interrupt` buttons to monitor or recover the flow; click `Instructions` to view the full instructions.

<p align="center">
  <img src="images/jy_burn.png" alt="JY Burn Tool" width="640">
</p>

## Documentation

| Document | Purpose |
| --- | --- |
| [datapath_v3_protocol.md](datapath_v3_protocol.md) | Datapath V3 protocol fields, commands, return values, and error codes |
| [FloatairBoard.md](FloatairBoard.md) | Board environment, toolchain, and build prerequisites |
| [FloatairSimulator.md](FloatairSimulator.md) | Desktop simulator build, run, ADB forwarding, and event panel debugging |

## Community

Please follow the [Code of Conduct](../CODE_OF_CONDUCT.md) when participating in issues, pull requests, and discussions. Before submitting changes, read the [Contributing Guide](../CONTRIBUTING.md).

<details>
<summary>Show detailed engineering reference</summary>

## Project Structure

| Directory / File | Description |
| --- | --- |
| `CMakeLists.txt` | Top-level build entry. It wires together platform detection, OS SDK preparation, product overlay, source collection, target creation, and target configuration. |
| `cmake/` | CMake modules for platform detection, OS SDK archive/cache handling, product overlay, common simulator settings, platform-specific options, and target build/install rules |
| `apps/` | Business app pages and their message handlers, such as Transcribe, Translate, AI, Prompter, and Gallery |
| `system/` | System status, system config, notifications, files, runtime input, popups, and system message dispatch |
| `common/` | Shared framework, message wrappers, widgets, and base adapter interfaces |
| `common/widgets/` | UI widget wrappers that page development should reuse first |
| `products/` | Product overlay. The default product is `jytek`. |
| `bes28/` | ARM firmware-side platform adapter entry |
| `simulator/FloatairSimulator/` | Desktop simulator platform adapters, build scripts, and run entry |
| `scripts/` | Filesystem image, resource generation, string pool, and release scripts |
| `lfsd/` | Writable resource directory used by the simulator and packaging flow |
| `romfs/` | System TTF font directory |
| `lvgl/` | LVGL graphics library |
| `thirdparty/` | Third-party libraries, such as `mpack`, `cJSON`, and `i18n` |
| `images/` | LVGL image resource source files |
| `StringPool.csv` | Multi-language string pool input |
| `.config` / `Kconfig` | Project configuration entry |
| `.os_sdk_cache/` | Local ignored cache for extracted OS SDK archives. Created by CMake when `JY_APP_OS_SDK_ARCHIVE` is provided. |

## Architecture Layers

### Common Layer

`common/` provides shared app-layer capabilities:

- `message.c` / `message.h` parse MsgPack application-layer messages, send ACK/NACK replies, and send data to the host channel.
- `floatair_run.c` connects application initialization and the main loop.
- `common/app_framework/` provides page, route, and app framework capabilities.
- `common/widgets/` provides button, container, image, label, message box, overlay, paged text, roller, status bar, and toast widgets.

Business pages reuse `common/widgets/` widgets and existing interaction patterns to keep page behavior and implementation boundaries consistent.

### System Layer

`system/` owns runtime capabilities and the System protocol:

- `system_msg_dispatch.c` dispatches the System protocol by `payload.biz`.
- `system_msg_devinfo.c`, `system_msg_sysconfig.c`, `system_msg_sysstatus.c`, `system_msg_syscontrol.c`, `system_msg_sysind.c`, and `system_msg_file.c` handle device information, configuration, status, control, indication, and file commands.
- `system_notification.c` handles notification add, update, and remove.
- `system_runtime_*` synchronizes input, state, UI, and miscellaneous runtime behavior.
- `system/popups/` contains system popups, such as Assistant.
- `stt_common.c` / `stt_common.h` centralize text protocol parsing used by Transcribe, Translate, AI, and Assistant.

System protocol fields are defined by the Datapath V3 protocol document.

### App Layer

Each directory under `apps/` corresponds to an app or page module. A typical module contains page implementation, message handling, resource references, and app configuration.

Common apps in the current project include:

- `home`
- `transcribe`
- `translate`
- `ai`
- `prompter`
- `gallery`
- `langselection`
- `poweron`
- `poweroff`

Other directories may host extension pages, experimental pages, or product-overlay modules.

### Platform Layer

The project supports two target families:

- `arm`: firmware app-layer target, using the `bes28/` platform adapter and ARM toolchain.
- `linux` / `macos` / `mingw` / `msvc`: desktop simulator targets, using `simulator/FloatairSimulator/` platform adapters and SDL2.

`CMakeLists.txt` uses `cmake/TargetPlatform.cmake` to detect the target platform and load the matching platform configuration.

Build modules are split by responsibility:

- `cmake/OsSdk.cmake`: resolves the OS SDK archive/cache and exposes `floatair`, `nuttx`, and `vendor` include roots.
- `cmake/ProductOverlay.cmake`: applies `JY_APP_PRODUCT`.
- `cmake/SimulatorCommon.cmake`: defines shared simulator sources, include directories, and LVGL compile definitions.
- `cmake/Platform*.cmake`: keeps platform-specific compiler, linker, SDL2, and runtime settings.
- `cmake/TargetConfig.cmake`: configures target compile/link options, post-build resource packaging, simulator install rules, and runtime DLL copying.

### Product Overlay

`JY_APP_PRODUCT` selects the product overlay. The default value is `jytek`. During CMake configuration, the overlay is cleaned first and then the selected product overlay is applied.

Base products provide a complete LFSD input in `products/<product>/lfsd/`. The repository-root `lfsd/` directory is a Git-ignored build working copy. Synchronization clears the working copy, then copies each product's files in inheritance order. A derived product's file takes precedence at the same relative path.

Each logical Speech App owns its configuration at `products/<product>/lfsd/apps/<app>/config.json`; do not add a shared `apps/speech/config.json` for multiple Speech entries.
The `borderedstt` setting controls whether STT text uses bordered bubbles aligned left or right by message `area`; an absent or `false` value keeps the unbordered layout.

Each `products/<product>/product.json` is an allowlist of compiled App modules and declares logical App names, message IDs, common roles, and capabilities. The build collects only the selected `apps/<app>/` directories and generates the identity definitions and registration table in the build directory.

`apps/common/` contains shared App-layer implementations without product identities, and each product selects the required shared submodules through `common_modules`. Logical entries that reuse those runtimes export static profile descriptors, so private entry directories can be removed without duplicating Speech or STT view code.

#### `product.json` Fields

Set `from` to inherit from a sibling product. A derived manifest declares its own `schema_version` and `product`, plus any additions and overrides. This example inherits `jytek` and appends font size 36.

```json
{
  "schema_version": 1,
  "product": "jytek_large_font",
  "from": "jytek",
  "font_sizes.append": [36]
}
```

Objects merge recursively. Arrays and scalar values replace inherited values. Use `<field>.append` to extend existing top-level arrays and `null` to remove inherited fields. Derived products can supply images, audio, LFSD files, `StringPool.csv`, and `apps/home/home_cfg.c` at the same relative paths. The closest product with a left ROMFS directory supplies the entire directory.

A derived product can add strings with `StringPool.append.csv`. Use the same locale columns as the inherited `StringPool.csv` and give each added string a new `StringID`.

Every manifest must declare `schema_version` and `product`. Other required fields may come from a base product.

| Field | Required | Meaning |
| --- | --- | --- |
| `schema_version` | Yes | Manifest format version. Only `1` is currently supported. |
| `product` | Yes | Product name. It must exactly match the `products/<product>/` directory name and may contain only letters, digits, underscores, and hyphens. |
| `from` | No | Name of the base product. |
| `<field>.append` | No | Entries to append to a top-level array, for example `apps.append`, `modules.append`, or `font_sizes.append`. |
| `status_bar_headset` | No | Enables headset attachment status in the status bar. Defaults to `false`. The `classic` status bar shows separate left, right, and dual-headset states. |
| `bt_disconnect_policy` | No | Bluetooth waiting scope: `global` (default, global overlay) or `app` (only Apps declaring `requires_phone`). Independent of `system_bt_disconnect_overlay`, which selects the overlay layout. |
| `requires_phone_apps` | No | App keys that receive the `requires_phone` capability. A derived product can use this field to apply the requirement to inherited Apps. |
| `home_view` | No | Home menu transition: omitted, `1`, or `"1"` uses static switching; `2` or `"2"` slides the icons. Only `jytek` enables sliding; menu, routing, and onboarding logic remain shared. |
| `home_status_bar_position` | No | Home status bar position: `bottom` (default) or `top`. |
| `home_guide_step2_mode` | No | Home boot-guide Step 2 demo App and language bar: `translate` (default, translation with two languages), `transcribe` (transcription with one language), or `hidden` (translation with no language bar). |
| `common_modules` | No | Allowlist of shared implementation directories under `apps/common/<module>/`. Defaults to an empty list. |
| `modules` | Yes | Non-empty allowlist of App modules compiled and registered at startup, corresponding to `apps/<directory>/`. |
| `apps` | Yes | Non-empty list of logical Apps known to the product. It generates App names, message IDs, and capability metadata. |
| `roles` | Yes | Mapping from roles required by common logic to `apps[].key`. Every defined role must be present. |

The module shorthand `"home"` is equivalent to:

```json
{"directory": "home", "api": "home", "registration": "function", "symbol": "home_app_register"}
```

Module object fields:

| Field | Required | Meaning |
| --- | --- | --- |
| `directory` | Yes | App source directory under `apps/<directory>/`; it determines whether that directory is compiled. |
| `api` | No | Module API name, defaulting to `directory`. The required header is `apps/<directory>/<api>.h`. Use it when the directory and public API differ, for example `{"directory": "prompter_pro", "api": "prompter"}`. |
| `registration` | No | Registration mode. `function` (default) calls a registration function; `descriptor` uses a static profile descriptor backed by a shared runtime. |
| `runtime` | Conditional | Required for `descriptor` and must name a runtime selected by `common_modules`, such as `speech` or `phone`. It is forbidden for `function` modules. This validates the dependency; `common_modules` is what adds the shared sources to the build. |
| `symbol` | No | Custom registration symbol. The default is `<api>_app_register` for `function` or `<api>_app_module` for `descriptor`. |

Fields of each `apps` entry:

| Field | Required | Meaning |
| --- | --- | --- |
| `key` | Yes | Stable manifest-local identifier referenced by `roles`; it must be unique within the product. |
| `macro` | Yes | Uppercase C macro suffix. For example, `TRANSCRIBE` generates `APP_NAME_TRANSCRIBE` and, when applicable, `APP_MSG_ID_TRANSCRIBE`. |
| `module` | No | Selected module directory that implements the logical App; it must occur in `modules`. Omit it for an identity without a separately registered business module, such as the system-provided Assistant. |
| `name` | Yes | Actual runtime/protocol App name. It must be unique and shorter than 32 bytes when UTF-8 encoded. |
| `msg_id` | No | App protocol message ID from `1` through `0xFFFFFFFF`; it must be unique within the product. Omit it when the logical entry has no independent business message ID. |
| `home_action` | No | Action used when the App is activated from Home: `set_view` (default) routes to the App, while `open_assistant` opens the Assistant popup on the current page. |
| `capabilities` | No | Capabilities queried by common logic. Defaults to an empty list. |

Supported capabilities:

| Value | Meaning |
| --- | --- |
| `requires_phone` | Requires a phone connection. With `bt_disconnect_policy=app`, the waiting overlay appears until Bluetooth is connected and platform configuration (including the product default) is available. Apps without this capability can work offline. |
| `upload_progress` | Supports upload-progress display. |
| `assistant_open_blocked` | Prevents Assistant from opening over this App. |
| `display_position` | Moves both the App page and its `app_float` layer with the configured display position. |
| `display_position_float` | Moves only the App's `app_float` layer while keeping the App page fixed. |
| `guide` | Identifies an App that provides the onboarding guide. |
| `guide_simple` | Uses the self-contained lightweight onboarding flow. |
| `stt_question_no_skip` | STT question-area updates must not be dropped. |

`roles` must contain every field below, with each value referencing an existing `apps[].key`:

| Role | Meaning |
| --- | --- |
| `home` | Default home App. |
| `langselection` | Language-selection App. |
| `watch_home` | Home App used for the watch-connection scenario. |
| `guide` | Onboarding guide App. |
| `assistant` | App identity used by Assistant configuration. |

In short, `modules` controls which sources are compiled and how they register, `apps` defines the product's logical identities and protocol IDs, and `roles` tells common code which logical App to use. Before deleting a private App directory, remove or replace its references in `modules`, `apps`, and `roles` for every product that remains.

`JY_APP_PRODUCT=clean` only removes overlay files and cannot produce a build. Use an actual product name for builds.

## Build Overview

### ARM Firmware Target

The ARM target builds the firmware app-layer ELF and runs the resource packaging flow after build:

1. Copy `romfs/` into the build-directory staging area.
2. Run `scripts/fs_img.py`.
3. Generate littlefs images.

ARM builds require the matching firmware toolchain and configuration environment. After changing `.config` or Kconfig options, rerun the full CMake configure step.

ARM and simulator builds also consume an OS SDK archive exported from the OS repository. When calling CMake directly, pass it once with `-DJY_APP_OS_SDK_ARCHIVE=<path-to-jy_os_sdk_..._dev.7z>`. `scripts/develop.*` and the interactive simulator scripts prompt for the OS SDK archive path after product selection; press Enter to use the newest cache. CMake extracts the archive into `.os_sdk_cache/<short-sha256>/os_sdk/` and reuses that cache on later configure runs. If no archive path is provided and no valid cache exists, configuration fails with an explicit message.

Board-side convenience scripts are split by purpose:

- `scripts/develop.sh` / `scripts/develop.bat`: configure and build the ARM target.
- `scripts/package.sh` / `scripts/package.bat`: configure and build the ARM target, then package `build/nuttx_lfsc.bin`, `build/nuttx_lfsd.bin`, `build/nuttx_romfs.bin`, `build/nuttx_lromfs.bin`, and repository-root `burn_plan.ini` as `build/H6_APP_<tag>-<count>-g<hash>.7z`. `nuttx_lromfs.bin` uses product-specific KWS firmware and model from `products/<product>/left_romfs/kws/` when present, otherwise it uses the defaults under repository-root `left_romfs/kws/`.

This burn package writes the app filesystems to the right temple and the KWS ROMFS to the left temple. The archive root contains `LICENSE`, `THIRD_PARTY_NOTICES.md`, and `THIRD_PARTY_LICENSES.txt`.

`package.*` requires 7-Zip. On Linux/macOS, `7z` or `7za` must be available in `PATH`. On Windows, the script checks `PATH` first and then the default install path `C:\Program Files\7-Zip\7z.exe`.

### Desktop Simulator Target

The simulator supports Linux, macOS, Windows MinGW, and Windows MSVC. After build, it prepares runtime resources:

1. Create an empty `jyt_d/` for user configuration and caches.
2. Copy `romfs/` fonts and `lfsc/system/` assets, placing the latter under `jyt_c/system/`; defaults and translation JSON also go under `jyt_c/`.
3. Run `scripts/StringPool.py` to generate multi-language JSON.
4. During install, include the simulator executable, `simulator_socket.conf`, event panel, `jyt_c/`, `jyt_d/`, `romfs/`, and applicable Windows runtime DLLs. Place the project license and third-party notices at the root of the install directory.

For simulator build, run, ADB forwarding, and event panel details, see [FloatairSimulator.md](FloatairSimulator.md).

## Protocol and Messages

Host-to-glasses application-layer messages use MsgPack. The common entry point is `app_mpack_msg_handle()`. The base structure is:

```msgpack
map(2) {
  "id": uint32,
  "payload": map(5) {
    "seq": uint32,
    "type": uint8,
    "cmd": string,
    "biz": string | nil,
    "data": map | nil
  }
}
```

The protocol selects a module by `id`. System messages are further dispatched by `payload.biz`. Success and failure replies use ACK / NACK. Complete commands, fields, return values, and error codes are documented in the Datapath V3 protocol document.

## Resources and I18n

- Image resources are mainly under `images/` and are built as LVGL-compatible C source files.
- `StringPool.csv` is the multi-language string pool input.
- Simulator builds convert the string pool into JSON under `jyt_c/system/i18n`.
- `romfs/` holds the locally supplied system TTF. Other static assets are packaged with the App under `/jyt_c`.
- `lfsd/` supplies default configuration templates packaged under `/jyt_c/lfsd`.

## Development Notes

1. When changing business pages, reuse widgets and existing interaction patterns from `common/widgets/` first.
2. When changing protocols, update the Datapath V3 protocol document.
3. When changing shared paths such as system message dispatch, notification, file handling, or STT text parsing, check whether `system/`, `apps/`, and phone-side protocol adaptation also need updates.
4. When changing product overlay behavior, confirm the current `JY_APP_PRODUCT` and impact scope.
5. When changing build, resources, or platform adapters, consider both ARM and simulator paths.
6. Storage resources are constrained by the miniaturized system. Plan memory allocation and storage usage carefully during development:

   | Resource | Limit | Note |
   | --- | --- | --- |
   | Process stack | < 8KB | — |
   | Available RAM | ~500KB | — |
   | Persistent storage | ~5MB | Path `/jyt_d` |

7. For build verification, use the toolchain and subproject entry that match the target platform.

## Common Entry Points

| Task | Entry |
| --- | --- |
| View protocol fields | [docs/datapath_v3_protocol.md](datapath_v3_protocol.md) |
| View board environment guide | [docs/FloatairBoard.md](FloatairBoard.md) |
| View simulator build and run guide | [docs/FloatairSimulator.md](FloatairSimulator.md) |
| Build ARM target | `scripts/develop.sh` / `scripts/develop.bat` |
| Generate ARM burn package | `scripts/package.sh` / `scripts/package.bat` |
| Change an app page | `apps/<app_name>/` |
| Change system protocol handling | `system/system_msg_*.c` |
| Change notification handling | `system/system_notification.c` |
| Change shared STT / AI text parsing | `system/stt_common.c` / `system/stt_common.h` |
| Change simulator platform adapter | `simulator/FloatairSimulator/` |

</details>
