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

JYTek 有权授权的项目代码采用 [PolyForm Noncommercial 1.0.0](LICENSE)。在该许可允许的非商业用途范围内，可以免费使用、修改和再分发代码。

任何个人或企业拟将项目代码或其修改版本用于商业用途，例如将其集成至对外销售的眼镜或固件，或用于向其他用户提供收费服务等的，请在开展相关商业使用前联系JYTek， 另行签署授权协议。[商业授权联系邮箱](mailto:service@jytekai.com)

第三方组件及资源适用各自的条款。许可证、归属声明和待核实的资源见 [第三方许可声明](THIRD_PARTY_NOTICES.md)。
