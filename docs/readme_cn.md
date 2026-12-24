<div align="center">
  <a href="https://www.floatairos.com">
    <img src="images/logo.png" alt="JYtek" width="120">
  </a>
  <br>
  <a href="https://www.floatairos.com">
    <img src="images/floatair.png" alt="Floatair" width="320">
  </a>

  <h1>Floatair</h1>

  <p><strong>JY 智能眼镜固件应用层</strong></p>
  <p>Protocol Runtime · System Services · UI Infrastructure · Simulator · Firmware Delivery</p>

  <p>
    <a href="readme.md">English</a> ·
    <a href="datapath_v3_protocol_cn.md">协议文档</a> ·
    <a href="FloatairBoard_cn.md">板端环境</a> ·
    <a href="FloatairSimulator_cn.md">桌面模拟器</a>
  </p>
</div>

## Floatair 是什么

Floatair 的固件应用层连接手机端协议、眼镜端系统运行时和 LVGL UI。`jy_app` 是这一层的工程实现，覆盖业务页面、系统服务适配、公共 UI 基础设施、桌面模拟验证、ARM 构建和烧录包交付。

## 许可与商业授权

JYTek 有权授权的项目代码采用 [PolyForm Noncommercial 1.0.0](../LICENSE)。在该许可允许的非商业用途范围内，可以免费使用、修改和再分发代码。

任何个人或企业拟将项目代码或其修改版本用于商业用途，例如将其集成至对外销售的眼镜或固件，或用于向其他用户提供收费服务等的，请在开展相关商业使用前联系JYTek， 另行签署授权协议。[商业授权联系邮箱](mailto:service@jytekai.com)

第三方组件及资源适用各自的条款。许可证、归属声明和待核实的资源见 [第三方许可声明](../THIRD_PARTY_NOTICES.md)。

## 准备主字库

板端和桌面模拟器都从 `romfs/system/font/font.ttf` 读取用户提供的构建输入。请选用有权使用并覆盖目标语言的静态 TrueType `.ttf` 字体，在仓库根目录执行以下命令。

```sh
mkdir -p romfs/system/font
cp /path/to/your-font.ttf romfs/system/font/font.ttf
```

Windows PowerShell 中执行以下命令。

```powershell
New-Item -ItemType Directory -Force romfs/system/font | Out-Null
Copy-Item -Force 'C:/path/to/your-font.ttf' 'romfs/system/font/font.ttf'
```

只验证构建时，可以用仓库内的 OFL 测试字体 `lvgl/tests/src/test_files/fonts/noto/NotoSansSC-Regular.ttf` 作为复制来源。正式使用时请按目标语言选择字库，分发字库或含字库的产物时遵守字体许可。

分发含自备字库的产物时，可以把字体的版权声明和许可全文保存为 UTF-8 文件 `romfs/system/font/font.LICENSE`，构建会将它纳入随包交付的 `THIRD_PARTY_LICENSES.txt`。

更换字体时覆盖该文件并重新构建。默认 `jytek` 产品从 TTF 生成 `font.bin`，这一步需要构建所用的 Python 环境安装 `Pillow` 和 `fontTools`。使用 TTF 模式的产品会复制源文件。构建会更新配套的 `font.md5`。模拟器重新启动程序即可加载新字库。板端需重新生成烧录包并更新 `nuttx_romfs.bin`，该分区容量为 16 MiB。 [板端构建](FloatairBoard_cn.md) · [桌面模拟器](FloatairSimulator_cn.md)

## 核心能力

| 能力 | 说明 |
| --- | --- |
| Protocol Runtime | 解析 Datapath V3 应用层报文，分发业务命令，并统一 ACK / NACK 回包 |
| System Services | 处理设备信息、系统配置、运行时状态、通知、文件和 popup 等系统消息 |
| UI Infrastructure | 提供页面框架、路由、公共控件、状态栏、toast、overlay 和 roller 等 UI 基础能力 |
| Application Modules | 承载转写、翻译、AI、提词器、图库、开关机和语言选择等业务页面 |
| Simulator Workflow | 支持桌面模拟器、事件面板和 ADB 转发联调 |
| Firmware Delivery | 管理 ARM 固件目标、资源打包、OS SDK 缓存和 `.7z` 烧录包生成 |

## 从开发到交付

| 阶段 | 入口 | 结果 |
| --- | --- | --- |
| 协议对接 | [datapath_v3_protocol_cn.md](datapath_v3_protocol_cn.md) | 明确 Host 到眼镜端的命令、字段、返回值和错误码 |
| 页面开发 | `apps/<app_name>/` + `common/widgets/` | 实现业务页面、消息处理和可复用 UI 交互 |
| 模拟验证 | [FloatairSimulator_cn.md](FloatairSimulator_cn.md) | 在本地模拟器中验证页面、事件和联调链路 |
| ARM 构建 | `scripts/develop.sh` / `scripts/develop.bat` | 生成固件 app 层 ELF 和资源镜像 |
| 交付打包 | `scripts/package.sh` / `scripts/package.bat` | 生成 `build/H6_APP_<tag>-<count>-g<hash>.7z` 烧录包 |

## 视觉预览

Floatair 提供桌面模拟器用于页面开发、状态验证和输入事件联调。模拟器界面覆盖语言选择、首页应用入口、AI 对话等典型眼镜端页面。

<p align="center">
  <img src="images/simulator-language.png" alt="Floatair 语言选择页面" width="31%">
  <img src="images/simulator-home.png" alt="Floatair 首页应用入口" width="31%">
  <img src="images/simulator-ai.png" alt="Floatair AI 页面" width="31%">
</p>

事件面板用于模拟 Host 连接、电量、佩戴状态、触控、IMU、时间同步和电话状态等系统输入。

<p align="center">
  <img src="images/simulator-event-pad.png" alt="Floatair OS 事件面板" width="520">
</p>

`scripts/package.*` 生成的 `.7z` 烧录包可直接交给 JY 烧录工具使用：

- 加载 `.7z` 固件包，刷新串口，并在左侧设备 / 右侧设备面板中选择对应 COM 口。
- 烧录前必须确认左右串口没有选反；选反会导致眼镜显示 `LR ERROR`。
- 通过面板日志、进度条和 `重试` / `中断` 按钮处理烧录过程；点击 `使用说明` 查看完整说明。

<p align="center">
  <img src="images/jy_burn_cn.png" alt="JY 烧录工具" width="640">
</p>

## 文档

| 文档 | 用途 |
| --- | --- |
| [datapath_v3_protocol_cn.md](datapath_v3_protocol_cn.md) | Datapath V3 协议字段、命令、返回值和错误码 |
| [FloatairBoard_cn.md](FloatairBoard_cn.md) | 板端环境准备、工具链和构建前置条件 |
| [FloatairSimulator_cn.md](FloatairSimulator_cn.md) | 桌面模拟器构建、运行、ADB 转发和事件面板联调 |

## 社区

参与 issue、PR 和讨论时，请遵守 [行为准则](../CODE_OF_CONDUCT.md)。提交修改前，可以先阅读 [贡献指南](../CONTRIBUTING.md)。

<details>
<summary>展开详细工程说明</summary>

## 工程结构

| 目录 / 文件 | 说明 |
| --- | --- |
| `CMakeLists.txt` | 工程总构建入口，负责串联目标平台识别、OS SDK 准备、产品 overlay、源码收集、target 创建和 target 配置 |
| `cmake/` | 平台识别、OS SDK 包/缓存处理、产品 overlay、模拟器公共配置、平台差异配置和 target 构建/安装规则 |
| `apps/` | 业务应用页面和对应消息处理，例如转写、翻译、AI、提词器、图库等 |
| `system/` | 系统状态、系统配置、通知、文件、运行时输入、popup 和系统消息分发 |
| `common/` | 公共框架、消息封装、公共控件和基础适配接口 |
| `common/widgets/` | 页面开发优先复用的 UI 控件封装 |
| `products/` | 产品 overlay，默认使用 `jytek` |
| `bes28/` | ARM 固件侧平台适配入口 |
| `simulator/FloatairSimulator/` | 桌面模拟器平台适配、构建脚本和运行入口 |
| `scripts/` | 文件系统镜像、资源生成、字符串池、发布等脚本 |
| `lfsd/` | 默认配置模板源目录 |
| `romfs/` | 系统 TTF 字体目录 |
| `lvgl/` | LVGL 图形库 |
| `thirdparty/` | 第三方库，例如 `mpack`、`cJSON`、`i18n` |
| `images/` | LVGL 图片资源源码 |
| `StringPool.csv` | 多语言字符串池输入 |
| `.config` / `Kconfig` | 工程配置入口 |
| `.os_sdk_cache/` | 本地忽略的 OS SDK 解压缓存；传入 `JY_APP_OS_SDK_ARCHIVE` 时由 CMake 创建 |

## 架构分层

### 公共层

`common/` 提供 app 层共用能力：

- `message.c` / `message.h` 负责 MsgPack 应用层报文解析、ACK/NACK 回包和 host 通道发送。
- `floatair_run.c` 负责应用初始化和主循环衔接。
- `common/app_framework/` 提供页面、路由和应用框架能力。
- `common/widgets/` 提供按钮、容器、图片、标签、弹窗、overlay、paged text、roller、状态栏、toast 等控件封装。

业务页面复用 `common/widgets/` 的控件和交互模式，以保持页面体验和实现边界一致。

### 系统层

`system/` 负责设备运行时能力和 system 协议：

- `system_msg_dispatch.c` 按 `payload.biz` 分发 System 协议。
- `system_msg_devinfo.c`、`system_msg_sysconfig.c`、`system_msg_sysstatus.c`、`system_msg_syscontrol.c`、`system_msg_sysind.c`、`system_msg_file.c` 分别处理设备信息、配置、状态、控制、指示和文件命令。
- `system_notification.c` 处理通知添加、更新和移除。
- `system_runtime_*` 负责输入、状态、UI 和杂项运行时同步。
- `system/popups/` 放系统 popup，例如 assistant。
- `stt_common.c` / `stt_common.h` 收敛转写、翻译、AI 和 assistant 使用的文本协议解析。

System 协议字段由 Datapath V3 协议文档统一定义。

### 应用层

`apps/` 下每个目录对应一个应用或页面模块。典型模块由页面实现、消息处理、资源引用和应用配置组成。

当前工程里常见应用包括：

- `home`
- `transcribe`
- `translate`
- `ai`
- `prompter`
- `gallery`
- `langselection`
- `poweron`
- `poweroff`

其它目录用于承载扩展页面、实验页面或产品 overlay 相关模块。

### 平台层

工程支持两类目标：

- `arm`：固件 app 层目标，使用 `bes28/` 平台适配和 ARM 工具链。
- `linux` / `macos` / `mingw` / `msvc`：桌面模拟器目标，使用 `simulator/FloatairSimulator/` 平台适配和 SDL2。

`CMakeLists.txt` 通过 `cmake/TargetPlatform.cmake` 识别目标平台，并加载对应平台配置。

CMake 模块按职责拆分：

- `cmake/OsSdk.cmake`：解析 OS SDK 7z 包或本地缓存，并导出 `floatair`、`nuttx`、`vendor` include 根目录。
- `cmake/ProductOverlay.cmake`：应用 `JY_APP_PRODUCT`。
- `cmake/SimulatorCommon.cmake`：定义模拟器公共源文件、include 目录和 LVGL 编译宏。
- `cmake/Platform*.cmake`：保留各平台自己的编译器、链接器、SDL2 和运行时配置。
- `cmake/TargetConfig.cmake`：配置 target 编译/链接选项、构建后资源处理、模拟器安装规则和运行时 DLL 拷贝。

### 产品 overlay

`JY_APP_PRODUCT` 用于选择产品 overlay，默认值为 `jytek`。CMake 配置阶段会先执行 overlay 清理，再应用对应产品目录。

基础产品在 `products/<product>/lfsd/` 提供完整的 LFSD 输入。仓库根目录 `lfsd/` 是 Git 忽略的构建工作副本。同步时先清空工作副本，再依次复制基础产品和派生产品的文件。同路径文件采用最末层版本。

每个 Speech 逻辑 App 的配置独立保存在 `products/<product>/lfsd/apps/<app>/config.json`；多个 Speech 入口之间不得再共用 `apps/speech/config.json`。
其中 `borderedstt` 控制 STT 正文是否按消息 `area` 左右排列带框气泡；未配置或为 `false` 时保持无框正文布局。

每个 `products/<product>/product.json` 使用正向清单声明参与构建的 App 模块、逻辑 App 的 name/msgid、公共角色和能力。构建只收集清单中的 `apps/<app>/`，并在构建目录生成身份定义和注册表；未列入清单的 App 目录不会参与源码或 UI 编译。

`apps/common/` 存放多个 App 复用且不包含产品身份的共享实现，产品通过 `common_modules` 正向选择参与编译的共享子模块。复用共享运行时的逻辑入口使用静态 profile 描述符，因此可以独立删除入口目录，而不会复制 Speech 或 STT 视图代码。

#### `product.json` 字段说明

用 `from` 指定同级的基础产品。派生产品显式声明自己的 `schema_version` 和 `product`，业务字段只需写新增或修改的部分。下面的示例继承 `jytek`，并在原有字号末尾追加 36。

```json
{
  "schema_version": 1,
  "product": "jytek_large_font",
  "from": "jytek",
  "font_sizes.append": [36]
}
```

对象按字段递归合并，普通字段和数组整体覆盖。`<字段>.append` 追加到已有的顶层数组，`null` 删除继承的字段。图片、音频、LFSD、`StringPool.csv` 和 `apps/home/home_cfg.c` 可以按相同相对路径覆盖或补充。左耳 ROMFS 采用继承链中最靠近当前产品的完整目录。

派生产品可以用 `StringPool.append.csv` 增加文案，保留继承来的 `StringPool.csv`。追加文件使用相同的语言列，每条文案使用新的 `StringID`。

除各清单必填的 `schema_version` 和 `product` 外，下表的必填项也可来自基础产品。

| 字段 | 必填 | 含义 |
| --- | --- | --- |
| `schema_version` | 是 | 清单格式版本，目前只支持 `1`。 |
| `product` | 是 | 产品名，必须与 `products/<product>/` 的目录名完全一致，只能包含字母、数字、下划线和连字符。 |
| `from` | 否 | 要继承的基础产品名。 |
| `<字段>.append` | 否 | 追加到顶层数组的条目，例如 `apps.append`、`modules.append` 或 `font_sizes.append`。 |
| `status_bar_headset` | 否 | 是否启用状态栏耳机附件显示，默认为 `false`。`classic` 状态栏按左耳、右耳和双耳连接状态显示三态图。 |
| `bt_disconnect_policy` | 否 | 蓝牙待连接拦截范围：`global`（默认，全局遮罩）或 `app`（仅拦截声明 `requires_phone` 的 App）。与选择遮罩样式的 `system_bt_disconnect_overlay` 相互独立。 |
| `requires_phone_apps` | 否 | 为指定的 `apps[].key` 添加 `requires_phone` 能力。派生产品可用它为继承来的 App 声明手机连接要求。 |
| `home_view` | 否 | Home 菜单切换方式：省略、`1` 或 `"1"` 为静态切换，`2` 或 `"2"` 为图标滑动。仅 `jytek` 启用滑动，共用现有菜单、路由与引导逻辑。 |
| `home_status_bar_position` | 否 | Home 状态栏位置：`bottom`（默认）或 `top`。 |
| `home_guide_step2_mode` | 否 | Home 开机引导第二步演示 App 与语言栏：`translate`（默认，翻译双语言）、`transcribe`（转写单语言）或 `hidden`（翻译且隐藏语言栏）。 |
| `common_modules` | 否 | 参与编译的共享实现目录列表，对应 `apps/common/<module>/`。未声明时默认为空。 |
| `modules` | 是 | 参与编译并在启动时注册的 App 模块正向清单，对应 `apps/<directory>/`。至少包含一项。 |
| `apps` | 是 | 当前产品可识别的逻辑 App 清单，用于生成 App name、msgid 和能力表。至少包含一项。 |
| `roles` | 是 | 公共逻辑所需的角色到 `apps[].key` 的映射。所有规定角色都必须配置。 |

`modules` 的字符串写法 `"home"` 等价于：

```json
{"directory": "home", "api": "home", "registration": "function", "symbol": "home_app_register"}
```

对象写法支持以下字段：

| 字段 | 必填 | 含义 |
| --- | --- | --- |
| `directory` | 是 | App 源码目录名，对应 `apps/<directory>/`，同时决定该目录是否参与编译。 |
| `api` | 否 | 模块 API 名，默认等于 `directory`；头文件必须为 `apps/<directory>/<api>.h`。当目录名与公开 API 不同时使用，例如 `{"directory": "prompter_pro", "api": "prompter"}`。 |
| `registration` | 否 | 注册方式：`function`（默认）调用注册函数；`descriptor` 使用静态 profile 描述符接入共享运行时。 |
| `runtime` | 条件必填 | 仅用于 `descriptor`，必须引用已选入 `common_modules` 的共享运行时，例如 `speech` 或 `phone`；`function` 模块不能声明此字段。该字段用于校验依赖，真正把共享源码加入构建的是 `common_modules`。 |
| `symbol` | 否 | 自定义注册符号。`function` 默认 `<api>_app_register`，`descriptor` 默认 `<api>_app_module`。 |

`apps` 中每一项支持以下字段：

| 字段 | 必填 | 含义 |
| --- | --- | --- |
| `key` | 是 | 清单内部的稳定标识，供 `roles` 引用；同一产品内必须唯一。 |
| `macro` | 是 | 生成 C 宏的后缀，必须是大写标识符，例如 `TRANSCRIBE` 会生成 `APP_NAME_TRANSCRIBE` 和可选的 `APP_MSG_ID_TRANSCRIBE`。 |
| `module` | 否 | 逻辑 App 对应的已选模块目录，必须出现在 `modules` 中。省略时表示只声明产品身份、不注册独立业务模块，例如系统提供的 Assistant。 |
| `name` | 是 | App 的真实运行时/协议名称，UTF-8 编码后必须少于 32 字节，同一产品内必须唯一。 |
| `msg_id` | 否 | App 协议消息 ID，范围为 `1` 至 `0xFFFFFFFF`，同一产品内必须唯一。没有独立业务消息 ID 的逻辑入口可以省略。 |
| `home_action` | 否 | 从 Home 激活 App 时执行的动作：`set_view`（默认）切换到对应 App，`open_assistant` 在当前页面打开 Assistant 弹层。 |
| `capabilities` | 否 | 公共逻辑查询的能力列表，未声明时为空。 |

当前支持的 `capabilities`：

| 值 | 含义 |
| --- | --- |
| `requires_phone` | 依赖手机连接；`bt_disconnect_policy=app` 时，未连接或尚无可用平台配置（含产品默认平台）时显示待连接遮罩。未声明的 App 可离线使用。 |
| `upload_progress` | 支持显示上传进度。 |
| `assistant_open_blocked` | 当前 App 页面阻止打开 Assistant。 |
| `display_position` | 按显示位置同时搬移 App 页面和 `app_float` 浮层。 |
| `display_position_float` | App 页面保持不动，仅按显示位置搬移 `app_float` 浮层。 |
| `guide` | 该 App 承担新手引导能力。 |
| `guide_simple` | 使用 Guide 内部自闭环的轻量引导。 |
| `stt_question_no_skip` | STT 问题区更新不可丢弃。 |

`roles` 必须包含以下字段，其值均为同一清单中已存在的 `apps[].key`：

| 角色 | 含义 |
| --- | --- |
| `home` | 默认首页。 |
| `langselection` | 语言选择页。 |
| `watch_home` | 手表连接场景首页。 |
| `guide` | 新手引导页。 |
| `assistant` | Assistant 配置主体。 |

`modules` 控制“哪些源码参与编译以及如何注册”，`apps` 控制“产品有哪些逻辑身份和协议 ID”，`roles` 控制“公共代码应使用哪个逻辑 App”。删除某个私有 App 目录前，需要先从所有保留产品的 `modules`、`apps` 和 `roles` 中移除或替换对应引用。

如果只是清理 overlay，不能直接用 `JY_APP_PRODUCT=clean` 产出构建；需要选择实际产品名。

## 构建概览

### ARM 固件目标

ARM 目标会构建固件 app 层 ELF，并在构建后执行资源打包流程：

1. 复制 `romfs/` 到构建目录 staging。
2. 调用 `scripts/fs_img.py`。
3. 生成 littlefs 相关镜像。

涉及 ARM 构建时，需要使用对应固件工具链和配置环境。修改 `.config` 或 Kconfig 配置后，需要重新执行完整 CMake 配置流程。

ARM 和模拟器构建都需要使用 OS 仓导出的 OS SDK 包。直接调用 CMake 时，首次配置传入 `-DJY_APP_OS_SDK_ARCHIVE=<path-to-jy_os_sdk_..._dev.7z>`；`scripts/develop.*` 和模拟器交互脚本会在选择产品后提示输入 OS SDK 包路径，直接回车则使用最新缓存。CMake 会解压到 `.os_sdk_cache/<short-sha256>/os_sdk/` 并在后续配置中复用；如果既没有传入包路径，也没有有效缓存，会直接报错。

板端常用脚本分为开发构建和烧录包打包两类：

- `scripts/develop.sh` / `scripts/develop.bat`：配置并构建 ARM 目标。
- `scripts/package.sh` / `scripts/package.bat`：配置并构建 ARM 目标，成功后把 `build/nuttx_lfsc.bin`、`build/nuttx_lfsd.bin`、`build/nuttx_romfs.bin`、`build/nuttx_lromfs.bin` 和仓库根目录 `burn_plan.ini` 打成 `build/H6_APP_<tag>-<count>-g<hash>.7z`。`nuttx_lromfs.bin` 优先使用 `products/<product>/left_romfs/kws/` 下的产品专属 KWS 固件和模型；产品未提供时使用根目录 `left_romfs/kws/` 的默认资源。

该烧录包会把 App 文件系统烧到右腿，并把 KWS ROMFS 烧到左腿。解包后可在根目录查看 `LICENSE`、`THIRD_PARTY_NOTICES.md` 和 `THIRD_PARTY_LICENSES.txt`。

`package.*` 依赖 7-Zip：Linux/macOS 需要 `7z` 或 `7za` 在 `PATH` 中；Windows 会优先查找 `PATH`，再尝试默认安装路径 `C:\Program Files\7-Zip\7z.exe`。

### 桌面模拟器目标

模拟器支持 Linux、macOS、Windows MinGW 和 Windows MSVC。构建后会准备运行时资源：

1. 创建空的 `jyt_d/`，用于用户配置和缓存。
2. 复制 `romfs/` 字体和 `lfsc/system/` 静态资源，后者放入 `jyt_c/system/`；默认配置及多语言 JSON 也放入 `jyt_c/`。
3. 调用 `scripts/StringPool.py` 生成多语言 JSON。
4. 安装时带上模拟器可执行文件、`simulator_socket.conf`、事件面板、`jyt_c/`、`jyt_d/`、`romfs/` 和适用的 Windows 运行时 DLL。许可证和第三方许可文件位于安装目录根部。

模拟器详细构建、运行、ADB 转发和事件面板说明请看 [FloatairSimulator_cn.md](FloatairSimulator_cn.md)。

## 协议与消息

Host 到眼镜端的应用层报文使用 MsgPack，公共入口是 `app_mpack_msg_handle()`。基础结构为：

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

协议按 `id` 选择模块，System 再按 `payload.biz` 二级分发。成功和失败回包统一使用 ACK / NACK。完整命令、字段、返回值和错误码请看 Datapath V3 协议文档。

## 资源与国际化

- 图片资源主要放在 `images/`，以 LVGL 可用的 C 源码形式参与构建。
- `StringPool.csv` 是多语言字符串池输入。
- 模拟器构建会把字符串池转换成 JSON 并放入 `jyt_c/system/i18n`。
- `romfs/` 存放用户本地提供的系统 TTF。其他静态资源随 App 打包至 `/jyt_c`。
- `lfsd/` 提供打包至 `/jyt_c/lfsd` 的默认配置模板。

## 开发建议

1. 修改业务页面时，优先复用 `common/widgets/` 的控件和已有交互模式。
2. 修改协议时，同步更新 Datapath V3 协议文档。
3. 修改系统消息分发、通知、文件、STT 文本等公共路径时，检查 `system/`、`apps/` 和手机端协议适配是否都需要同步。
4. 修改产品 overlay 时，确认当前 `JY_APP_PRODUCT` 和影响范围。
5. 修改构建、资源或平台适配时，分别考虑 ARM 和模拟器路径。
6. 存储资源受限于系统小型化约束，开发时需合理规划内存分配与存储使用：

   | 资源 | 限制 | 备注 |
   | --- | --- | --- |
   | 进程栈空间 | < 8KB | — |
   | 可用 RAM | ~500KB | — |
   | 持久化存储 | ~5MB | 路径 `/jyt_d` |

7. 构建验证按目标平台选择对应工具链和子工程入口。

## 常用入口

| 任务 | 入口 |
| --- | --- |
| 查看协议字段 | [docs/datapath_v3_protocol_cn.md](datapath_v3_protocol_cn.md) |
| 查看板端环境准备 | [docs/FloatairBoard_cn.md](FloatairBoard_cn.md) |
| 查看模拟器构建和运行 | [docs/FloatairSimulator_cn.md](FloatairSimulator_cn.md) |
| 构建 ARM 目标 | `scripts/develop.sh` / `scripts/develop.bat` |
| 生成 ARM 烧录包 | `scripts/package.sh` / `scripts/package.bat` |
| 修改应用页面 | `apps/<app_name>/` |
| 修改系统协议处理 | `system/system_msg_*.c` |
| 修改通知处理 | `system/system_notification.c` |
| 修改 STT / AI 文本公共解析 | `system/stt_common.c` / `system/stt_common.h` |
| 修改模拟器平台适配 | `simulator/FloatairSimulator/` |

</details>
