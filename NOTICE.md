# Attribution and license scope

Copyright (C) 2026 Xinmiao Zhao and contributors.

The original tool source and the precompiled patch built from it are licensed under **GPL-3.0-only**; see [LICENSE](LICENSE). This license does not grant rights to user-supplied Nikon firmware. Output licensing depends on its contents, including any generated code; the complete output firmware is not represented as a GPL-licensed distribution. See [GNU's explanation of program output](https://www.gnu.org/licenses/gpl-faq.en.html#WhatCaseIsOutputGPL).

## 修改、再分发与图片引用 / Changes, redistribution and illustrations

分发本项目的 GPL 代码或修改版时，请保留适用的版权、许可和无担保声明，随附 [GPLv3 全文](LICENSE)。分发修改版时须显著标明已经修改和相关日期，并遵守第 5 条的其他要求。分发目标代码时还须按第 6 条提供对应源码或采用该条允许的其他方式。个人自行修改而不分发，无需为此公开源码。

When distributing covered code, retain applicable copyright, license and warranty notices and include the [GPLv3 text](LICENSE). Clearly mark modified versions and give the relevant date. See sections 4–5 for the full conditions and section 6 for providing corresponding source with object code or by another permitted method. You can make private changes without publishing them.

我们建议在 README、发布说明或“关于”页列出上游、作者、版本、主要改动与修改日期，方便用户判断使用的是哪个版本。引用本项目的截图、示意图或动画时，请在图注或素材清单中保留作者、原始链接、适用许可及修改说明。下列示例可按实际内容调整，不能替代素材本身的许可条件。

We recommend listing the upstream author, version, date and main changes in a README, release note or About page. For screenshots, illustrations and animations, credit the source in the caption or asset list and identify any edits. These examples supplement the applicable license for each work.

> 基于 [NikonFirmwarePatch](https://github.com/XinmiaoZhao/NikonFirmwarePatch) v0.5.10，原作者 Xinmiao Zhao 及贡献者。由〈修改者〉于〈日期〉修改，主要改动为〈概要〉。补丁代码采用 GPL-3.0-only。对应源码见〈链接〉。
>
> Image adapted from [NikonFirmwarePatch](https://github.com/XinmiaoZhao/NikonFirmwarePatch) by Xinmiao Zhao and contributors. Original file and license 〈link〉. Changes by 〈name〉, 〈date〉, 〈description〉.

尼康界面、第三方作品及下文列明的 CIE 衍生图分别遵循其适用权利和许可。署名本身不授予使用权。This project does not license Nikon’s UI or third-party material on their owners’ behalf. See below for CIE-derived figures. Attribution alone does not grant permission.

### 机内署名 / In-camera attribution

使用本项目的补丁再分发修改版时，无论采用哪种生成器，请保留机内“关于NFP”。如果菜单结构改变，请在同样容易访问的位置显示等效的版权和许可声明。请保留 NikonFirmwarePatch、Xinmiao Zhao 及贡献者的署名、GPL-3.0-only 和项目链接，并注明修改版的维护者、主要改动和日期。

When distributing a build containing these patches, please keep About NFP regardless of the generator used. If the menu changes, provide equivalent copyright and license information in an equally accessible in-camera location. Credit NikonFirmwarePatch, Xinmiao Zhao and contributors, retain the GPL-3.0-only notice and project link, and identify the maintainer, main changes and date of your version.

这是项目对署名方式的请求。适用的版权声明和 GPL 义务继续有效。本段不增加许可限制。

This request describes the project’s preferred attribution. Existing copyright notices and GPL obligations still apply. This paragraph adds no license restrictions.

## Subject detection and AF / 拍摄对象侦测与 AF

- **Tracking adjustments**: Copyright (c) 2026 YCX81, from [z8-extended](https://github.com/YCX81/z8-extended) at commit 655781a8528cde2be16ee8b438444090326c40b3, GPL-3.0-only. The unmodified source files are in `patches/z8track/upstream`. NikonFirmwarePatch integrated them on 2026-12-29 through `patches/z8track/track.c` and `patches/z8track/patcher.py`. 跟踪调整来自 YCX81 的 z8-extended，2026-12-29 由本项目整合。
- **Bird AF Boost**: Copyright (c) 2026 YCX81, module `bird-af` of [z8-extended](https://github.com/YCX81/z8-extended) at the same commit, GPL-3.0-only. The source files are in `patches/z8bird/upstream`, with one marked change in `bird_link.h`. NikonFirmwarePatch integrated them on 2026-12-29 through `patches/z8bird/bird_entry.c`, `patches/z8bird/bird_port.c` and `patches/z8bird/patcher.py`, which keep both networks in the firmware instead of on a memory card. Bird AF Boost 来自 YCX81 的 z8-extended，2026-12-29 由本项目整合，两个模型改为写入固件。
- **Subject detection in Single-point AF**: [z8-single-point-subject-detection](https://github.com/South-Bridge/z8-single-point-subject-detection) v36-lite by South-Bridge, GPL-3.0. Its unmodified data files are in `resources/models`; `patches/z8spaf/patcher.py` lists how they are applied differently here. 单点 AF 的拍摄对象侦测来自 South-Bridge，未经修改的数据文件位于 `resources/models`。
- **Detection models**: [expeed7-models](https://github.com/YCX81/expeed7-models) by YCX81 and contributors, CC BY-NC-SA 4.0 with an exception for commercial photography and video production. Nine unmodified files are included in [resources/models](resources/models/README.md) with their license, exception and notice. They may not be sold or included in paid firmware, products or services, and this also applies to firmware built with them. 侦测模型文件未经修改，随附其许可；不得出售或放入收费固件、产品或服务，含有这些模型的固件同样如此。

## References and dependencies

- The Nikon package XOR indexing format was studied with reference to [Nikon Hacker's Package.cs](https://github.com/simeonpilgrim/nikon-firmware-tools/blob/main/Nikon-Patch/LocalUI/Package.cs). This repository includes neither that C# source nor its lookup tables. The implementation recovers equivalent parameters from the user-supplied package.
- [Capstone 5.0.7](https://github.com/capstone-engine/capstone/tree/5.0.7) is installed separately to inspect generated ARM64 instructions. Its code and runtime are not bundled here; its license is available in [LICENSE.TXT](https://github.com/capstone-engine/capstone/blob/5.0.7/LICENSE.TXT).
- [Clang/LLVM](https://clang.llvm.org/) is an optional external dependency for explicit native-patch source builds and release preparation. The default Release toolkit uses the reviewed precompiled patch. No compiler or runtime is bundled.

The compatibility profile contains hashes and layout parameters, not firmware contents. The release toolkit includes the patch units listed in `resources/compiled.json`, including the read-only About NFP page, compiled from the corresponding published C/assembly source, plus the tool source and tests needed to build and verify firmware, and the license. No Nikon input image or complete patched output is included. Other patch instructions are generated from source; menu structures and text are read from the user's input. The release manifest binds the source commit, compiler recipe and individual files.

The screenshots document the firmware interface running in an emulator. The tool's source-code license does not relicense the depicted firmware interface.

## Colour-report data and LUT

The report's spectral locus uses [CIE 2019 standard-observer data](https://doi.org/10.25039/CIE.DS.xvudnb9b), licensed CC BY-SA 4.0. The original source, conversion and the derived figure families (Chinese and English) are identified in [docs/data/README.md](docs/data/README.md); those figures remain CC BY-SA 4.0. The original report code, numerical samples, other original charts and the project's generated F-model LUT use this repository's GPL-3.0-only license. No Sony or RED PDF is redistributed. The F LUT is a project-generated post-production colour transform; it contains neither firmware nor camera media.

The colour-space figure also includes a calibration-matrix reference derived from the [Nikon Z 8 entry in LibRaw](https://github.com/LibRaw/LibRaw/blob/2caab57e269cc7fce17c3189e4d4d7e3e5861875/src/tables/colordata.cpp#L1044-L1045), which attributes the matrix to Adobe DNG Converter. The numerical entry and source identity are retained in [adobe-z8-matrix.json](docs/data/adobe-z8-matrix.json). No LibRaw source code is bundled for this illustration; the reference is not a measured sensor-gamut boundary.

## Contributor acknowledgements

We thank the following contributors, **in no particular order**:

- [@Mei-MingLe (日月)](https://github.com/Mei-MingLe) for research ideas and analysis.
- [@heavensabove (pai)](https://github.com/heavensabove) for the foundational pixel-shift merge work and base code in v0.5.6 and earlier.
- [@Born2Ski](https://github.com/Born2Ski), co-author of the C60 RAW pre-capture and NEF recording improvements in v0.5.2, for [PR #61](https://github.com/XinmiaoZhao/NikonFirmwarePatch/pull/61). This includes the NEF layout, correction metadata, RAW-only burst grouping and aligned writes. In v0.5.3, release mode per photo shooting menu bank ([PR #67](https://github.com/XinmiaoZhao/NikonFirmwarePatch/pull/67)). 感谢 Born2Ski 对 C60 RAW 预拍、机内 NEF 处理和连拍写入的贡献。
- [@jamesphotography](https://github.com/jamesphotography), author of C15 to C120 in Recall shooting functions ([PR #72](https://github.com/XinmiaoZhao/NikonFirmwarePatch/pull/72)), the basis of the reworked version in v0.5.6. “重新调用拍摄功能”中 C15 至 C120 的原始实现。
- [@y-g-jiang (Jiang Yaogeng)](https://github.com/y-g-jiang) and “地上相机AAA” for research ideas, suggestions and technical discussions that helped refine the approach.
- [@YouKakou (时雨)](https://github.com/YouKakou) for foundational exploration of Log3G10 colour. 感谢其对 Log3G10 色彩的基础探索。
- [@ShiSheng233 (锂化溴)](https://github.com/ShiSheng233) for open-gate ideas and the implementation framework, and for sharing the related reference implementation.
- [@aoyukkk (傲宇)](https://github.com/aoyukkk), [@South-Bridge (琴岛唯一指定哥布林)](https://github.com/South-Bridge), and “追晚霞的流浪汉” for development assistance, camera testing and feedback.

## Emulator acknowledgements

- [RdWing/z8-qemu](https://github.com/RdWing/z8-qemu): Z8 adaptation used as the basis of the offline camera-model environment.
- [WonderLantern/z9-qemu](https://github.com/WonderLantern/z9-qemu): upstream camera model and supporting tools on which the Z8 adaptation builds.
- [WonderLantern/z7-qemu](https://github.com/WonderLantern/z7-qemu): emulator and protocol-reference work consulted during development.
- [QEMU](https://www.qemu.org/) ([source repository](https://gitlab.com/qemu-project/qemu)): underlying emulation infrastructure.

These are external development tools and references. This repository does not redistribute their source or binaries, claim authorship of their work, or imply that their maintainers endorse this patch. Their respective notices and licenses remain applicable.

## Experimental use and responsibility

The generated firmware is experimental. Building, installing or using it can cause data loss, camera malfunction or permanent damage. Users must assess the risks and decide for themselves whether to install it. To the extent permitted by applicable law, the authors and contributors provide no warranty and accept no liability for data loss, camera damage or other losses arising from this project or its outputs. The limitations and disclaimer supplement the warranty and liability provisions in LICENSE; they do not alter third-party rights.

本项目生成的是测试版固件。构建、安装或使用可能造成数据丢失、相机故障或永久损坏。使用者须自行衡量风险并决定是否上机。在适用法律允许的范围内，作者及贡献者不提供担保，不对由此造成的数据损失、相机损失或其他损失承担责任。以上说明补充 LICENSE 中的无担保与责任限制条款，不改变第三方权利。
