# 产品字体字号

每个产品在继承完成后的清单里必须有 `font_sizes`，取值为非空、严格递增、无重复的 1–60 整数数组。构建时由 `scripts/generate_product_apps.py` 生成字体注册项，`system/system_res.c` 仅创建当前产品登记的字体对象。

## 公开版 jytek

普通文字和语言列表跟随系统默认 26；提词正文默认 26，翻译、转写及 AI 正文默认 32，手机自定义配置继续生效。注册表统一为 18、20、26、32：18 用于导航速度，20 用于导航信息、录音计时及 Android 提词小档，26/32 对应提词中/大档。原配置 32 的正文不再匹配到 30，而是精确显示 32。

## jytek 点阵字体与渲染

为保证同一份 TTF 在 Linux 和 macOS 上生成相同的 `font.bin`，点阵生成器使用 Pillow 11.3.0 和 FreeType 2.13.3。若当前 Python 环境的版本不匹配，脚本会通过 pip 将 Pillow 的预编译包安装到构建目录的 `.cache/`，仅供生成字库使用。离线构建可提前在构建环境安装该版本的官方 wheel，或通过 `PIP_NO_INDEX=1` 和 `PIP_FIND_LINKS` 指向本地 wheel 目录。

jytek使用32px、2bpp点阵字库，通过ROMFS只读映射直接访问描述表和原始点阵。Windows模拟器使用宿主只读文件映射。文件句柄随共享映射保持打开，最后一个字体对象释放时关闭；不复制整库索引或缓存原始位图。

各字号共享256槽定位表和32槽度量表，按 Unicode 码点或 `0x110000 + glyph ID` 查找 ROMFS 表索引和字号度量（包含缺字结果）。哈希冲突时替换，重新映射时清空。启用 shaping 的 jytek ARM 构建中，`g_shared_data_storage` 占7476字节，其中4608字节为插值工作区，定位表2048字节、度量表768字节，其余为字库元数据。原性能计时模块及其144字节状态已移除。

解包和缩放直接写入LVGL的A8缓冲，保留目标行跨度和padding；1/2/4/8bpp源点阵均为MSB优先连续位流，奇数宽字形的行不补齐字节。1bpp缩小保留原二值化阈值，2/4/8bpp保留灰度。

2bpp双线性快速路径连续读取并解包当前源行，每个所需源行的水平结果只生成一次，横坐标与权重每字形只计算一次。MVE展开与插值受有效宽度限制；当前源行复用工作区尾部97字节，前部水平结果上限4511字节。源/目标宽度超过96或容量不足时使用通用缩放算法，不另分配工作区。

文字测宽与绘制复用已解析且无字偶距、非占位的字形描述；有字偶距、缺字/占位、fallback及glyph-id整形保持各自语义。下一行已超出裁剪范围时，不再扫描其换行及对齐宽度。L8颜色填充和A8蒙版混合使用M55 MVE，保持LVGL透明度阈值、两次取整及尾部标量结果；Windows继续使用原标量混合。

ARM消息循环通过lv_timer_handler推进动画和业务定时器，再直接执行显示定时器提交剩余脏区，避免lv_refr_now二次推进动画。Windows继续由SDL主线程刷新。刷新周期、显示协议、6M UART和显示方案保持原样；按帧计时、逐字计时及逐帧脏区日志不进入正式构建。

## Host 字体度量协议

`DeviceInfo/getAll` 上报 `fontType`（`bitmap` / `ttf`）、`fontBaseSize`（点阵生成字号，TTF 为 0）及源 TTF 的 `fontMd5`。ROMFS 中 `font.md5` 始终由 `romfs/system/font/font.ttf` 生成；点阵产品无需额外打包源 TTF。

点阵生成器从 TTF 的 `hmtx` 读取 advance，按 `(raw * baseSize + unitsPerEm / 2) / unitsPerEm` 整数取整；Pillow/FreeType 仅生成字形像素。运行时继续按 `(baseAdvance * targetSize + baseSize / 2) / baseSize` 缩放。行高与基线采用相同的整数取整规则，避免 Python 的偶数舍入或宿主 FreeType 差异改变测宽。

Host 使用相同源 TTF 和基准字号即可复现字宽，无需打包点阵度量表。`fontType`、`fontBaseSize` 和源字体摘要应随设备保存，离线预览复用；旧固件缺少这些信息或摘要不符时不能推断精确排版。
