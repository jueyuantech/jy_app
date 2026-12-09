# Floatair (`jy_app`)

Floatair 是 JY 智能眼镜的固件应用层。构建、模拟器和协议说明见 [中文文档](docs/readme_cn.md) 或 [English documentation](docs/readme.md)。

## 构建前准备字库

仓库不预装主字库。构建板端应用或桌面模拟器前，请把有权使用、覆盖目标语言的 TrueType `.ttf` 字体复制到仓库根目录下的 `romfs/system/font/font.ttf`。这个路径已被 Git 忽略。

```sh
mkdir -p romfs/system/font
cp /path/to/your-font.ttf romfs/system/font/font.ttf
```

替换时覆盖这个文件，再按原流程构建。默认 `jytek` 产品会从它重新生成 `font.bin` 和校验文件。板端需要重新打包并烧录更新后的 `nuttx_romfs.bin`。 [Windows 和板端说明](docs/readme_cn.md#准备主字库)

## 许可与商业授权

JYTek 有权授权的项目代码采用 [PolyForm Noncommercial 1.0.0](LICENSE)。在该许可允许的非商业用途范围内，可以免费使用、修改和再分发代码。商业使用前，请联系 JYTek 取得单独授权。 [商业授权联系邮箱](mailto:service@jytekai.com)

仓库中的第三方代码、字体和其他资源适用各自的条款。未确认再分发权的文件见 [第三方许可声明](THIRD_PARTY_NOTICES.md)。
