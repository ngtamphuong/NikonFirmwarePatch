> 当前四组版本 v0.5.16 的机身测试范围见[验证记录](validation.md)。本文按功能列出实际限制。

# 已知问题与功能限制 / Known issues and feature limits

适用于基于官方 Nikon Z8 C 3.11 的当前四组版本 v0.5.16；历史公开版本限制保留具体版本号。以下列出当前实现中已确认的问题和明确的功能限制；操作方法见各功能指南，验证记录见[当前版本验证](validation.md)。

## 拍摄对象侦测与 AF

- **v0.5.7 的侦测模型和 AF 选项只在一台 Z8 上试用过。** 可正常使用；没有做过与原厂的对比测量。
- **跟随飞行中的鸟（v0.5.16）尚未在相机上确认。** 停着的鸟已在一台 Z8 上测试可用。被大部分遮挡的鸟可能找不到；对焦框起初在灯具上时，不会转到旁边静止的鸟。要恢复原厂跟踪，请在不选“更稳定的对象跟踪”的情况下重新构建，其他对象也随之恢复。
- **Bird AF Boost 已在 v0.5.11 中移除。** 请勿使用 v0.5.9 和 v0.5.10 的这一选项：在使用相同代码的测试版固件中，相机曾在连拍时停止响应，原因未确认。v0.5.16 的鸟类模型来自同一项目，但不包含该选项的代码。不读取存储卡上的 `BIRDFIND` 和 `BIRDEXAM`。见[说明](subject-detection.md#鸟类)。

## RAW 连拍与预拍摄

- **Lightroom 打不开 C120 NEF。** 在一台 Mac 上用 Lightroom 试过 C120 高效率★原片，无法打开；修改文件头标签后的四个副本同样打不开。Adobe DNG Converter 18.1.1 也无法转换高效率和高效率★样片。目前没有固件端的解决办法。可用 NX Studio 1.11.0 将两种样片导出为 4128×2752 的 16 位 TIFF 再导入 Lightroom，或在安装照片工具的机身上进行单张 NEF 处理。需要直接使用 Adobe 软件时，请选 RAW＋JPEG。
- **C120 机内处理固定为 S。** 拍摄 C120 RAW 只需要 RAW 预拍摄。机内单张 NEF 处理还需要照片工具，输出为 4128×2752，L 和 M 不可选。普通照片保留原先的处理尺寸。
- **预拍不支持无损压缩。** C15 和 C30 提供 FX/L 或 DX/L，C60 固定 DX/L，C120 固定 FX 视角 S。四档均支持 HE／HE★。普通拍摄的无损设置暂按 HE★ 记录，退出后恢复。高速画面捕捉不支持 HLG、HEIF 或副卡独立 JPEG 尺寸。
- **近满卡处理仍按 JPEG 计划。** 剩余张数已计入 NEF 及普通 JPEG 品质，但拍摄准入、提交预留、自动溢出换卡和 r／缓冲显示仍沿用原厂高速 JPEG 计划；排队等待写入的 NEF 没有全部预留空间。显示张数不能作为可写 NEF 数量的保证。数据库拒绝登记时会尝试 JPEG 回退，包括 RAW-only 设置；每张目标卡都应留足空间。
- **RAW 连拍长度受缓存和机内解码限制。** RAW 帧缓冲保留到 NEF 写完，缓存写满时连拍结束；预拍帧同样占用缓存，连续短间隔拍摄时可用帧数会减少。写 NEF 前，相机要把每帧压缩 RAW 再解码一次以生成预览，每秒约 245 MB，所以 FX 下 HE 每秒最多约 14 帧、HE★ 约 8.6 帧，更快的存储卡不能延长连拍。贡献者在 Z8 机身配 CFexpress 卡、仅 RAW 测得：C30 FX HE 约 184 张、HE★ 约 74 张，C15 FX HE★ 约 130 张，C60 DX HE★ 约 201 张（[PR #61](https://github.com/XinmiaoZhao/NikonFirmwarePatch/pull/61)）。HE★ 比 HE 占用更多缓存与卡空间。
- **NEF 写入失败后按连拍组处理。** 若 NEF 写入失败或写后找不到文件，同一系列后续帧可能仅保存 JPEG。等写入结束后检查两张卡，再开始新一组。v0.5.2 不创建也不读取 `Z8PRESTP.BIN`。 [旧版停止文件说明](stop-file.md)
- **部分元数据仍缺失。** 预拍 NEF 有六个 SubIFD，包含镜头畸变、暗角校正等 NEFInfo 数据及 XMP。SubIFD3 使用均匀灰度图，不能提供普通照片的场景亮度分布。自定义色调曲线等元数据可能不完整。
- **v0.5.1 及更早版本拍摄的预拍 NEF 仍不能机内处理。** 这些文件的子 IFD 不足六个，“润饰 › NEF (RAW) 处理”会提示无法编辑（[#23](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/23)、[#27](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/27)），请在电脑上处理。
- **预拍沿用自己的格式与画幅。** 安装照片工具后，C15 至 C120 仍使用各自的画幅和尺寸，压缩照片使用 JPEG，HEIF、新增画幅和 RAW 不裁切均停用。

详细设置与双卡规则见 [RAW／预拍摄指南](raw-precapture.md#简体中文)。

## Log 与反挤压

- **剪辑软件可能误识别 Log。** Resolve 把 S-Log3／Log3G10 片段识别为 Rec709 (Scene)，需要在媒体池手动指定输入色域与曲线，见 [Log 后期流程](log-colour.md)。
- **S-Log3 与 Log3G10 的色彩为拟合结果。** 两种 Log 的录像矩阵按同场景 N-RAW 的解码结果拟合，部分场景或暗光下可能出现偏色，见[色彩报告](log-colour-report.md)。
- S-Log3 保留原厂的非负截断；高饱和青蓝、暗部及不同曝光的表现见[色彩报告](log-colour-report.md)。
- Log3G10 录像不含 RED 解码 N-RAW 时引入的 F 映射，需要时在后期使用 [F LUT](../luts/README.md)。
- 反挤压只改变显示几何，录像保持原始像素比例。影片回放使用当前倍率，回放其他镜头拍摄的片段时请切换到对应倍率或关闭。

## ProRes

- **重设视频拍摄菜单不会重设新增档位。** 重设后如需改变档位，应在画质菜单中重新选择。
- 新增档位沿用原 ProRes 422 路径的画幅和帧率范围；不增加 ProRes RAW 或 3:2。

档位、菜单库和文件编码标识见 [ProRes 指南](prores.md)。

## 像素位移合成

- **v0.5.14 重新加入合成，并支持相机的全部菜单语言。** 合成代码与 v0.5.6 相同；已在一台 Z8 上测试可用；对话框最后的外观和按键调整只在模拟器中检查过。
- **v0.3.0／v0.3.0-r1 只识别起始文件编号为 `0001`、`2049`、`4097`、`6145`、`8193` 的组**，其他组列表为空（[issue #17](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/17)）。v0.4.0 起已修复；机身上从 4660 和 4664 起拍的 4 张与 16 张组均合成成功。
- **不能合成的组会注明原因**：高效 RAW（HE RAW）、DX、不全或重复。拍摄信息不符合要求的单张照片仍不会列出。若相机拍出的完整组不出现，请保留原片并报告。
- **输入限完整的 4／8／16／32 张 FX/L、8256×5504、14-bit 无损压缩 NEF 组。** HE／HE★、DX、残缺或重复组不能合成，RAW 预拍生成的 HE／HE★ NEF 也不适用。
- **机内缩略图只显示首帧。** 合成输出为 NEFX，需在电脑上查看；机内回放不能用来查看最终合成结果。
- 4／8 张组输出 8256×5504，16／32 张组输出 16512×11008。重复合成另起文件名，不覆盖原片或旧输出。

组选择、输出与取消操作见[像素位移指南](pixelshift.md)。

## 焦点偏移拍摄

- **v0.5.14 在整组拍摄期间保持显示取景画面。** 已在一台 Z8 上测试，但并非每种间隔都测试过。间隔很短时，画面可能停顿或闪烁。自定义设定 a13 开启时显示峰值对焦；平滑的表面可能没有颜色。见[说明](focus-shift.md)。

## SDR HEIF

- **HLG 单项 D-Lighting 处理可能较慢。** 对 HLG 原片单独应用 D-Lighting 时，输出保留 HLG 色彩。请等写入完成再继续操作。
- **选择 SDR HEIF 后，部分选项会变化。** 与原厂 HLG 一样，HDR 叠加和多重曝光禁用，照片菜单的延时视频固定为 H.265 10 位。改回 JPEG 即恢复。
- **NX Studio 可能对 SDR 原片启用 HDR 调整。** 用 RAW＋SDR HEIF 拍摄的两张 DX 不裁切 NEF 在 NX Studio 1.11.0 中出现了这种情况，导出的 TIFF 也偏亮。处理这类 SDR 原片时，在“调整”中取消勾选“使用HDR进行调整”后再导出。两张样片的亮度均恢复正常。原生 HLG 照片请按输出需求选择。
- **C15 至 C120 不能拍 HEIF。** 进入这些档位后，压缩照片临时改用 JPEG，HEIF 禁用；回到普通释放模式会恢复当前菜单库保存的偏好。
- **HEIF 兼容性因软件而异。** 已在 macOS 预览、iPhone 照片、Windows 11 照片和小米 13 Ultra 相册中确认能打开、颜色正确；其他软件、设备和系统版本不保证能正常识别。各平台的适配做法见 [SDR HEIF 指南](sdr-heif.md#兼容性)。

设置与兼容软件见 [SDR HEIF 指南](sdr-heif.md)。

## 照片裁切比例

- **部分 Adobe 软件可能无法打开或正确裁切新增画幅的 NEF。** 关闭“RAW 不裁切”时，Adobe DNG Converter 18.1.1 无法转换实裁的 2.39:1 和 65:24（XPan）样片。4:3 可以转换，但 DNG 将默认裁切设为中央 5392×3592 的 DX 区域。NX Studio 1.11.0 能按实裁尺寸导出这三种画幅的无损压缩样片。若后期使用 Lightroom 或 Camera Raw，建议在普通拍摄时打开“RAW 不裁切”保留 FX 数据，并先试片。
- **NX Studio 初始预览可能拉伸。** 打开非 3:2 的不裁切 NEF 时，主图可能把拍摄构图拉成 3:2，导航小窗仍保留原比例。调整曝光等 RAW 参数触发显影后，可看到完整 FX 画面。
- **RAW 不裁切的叠加预览可能看不到全幅边缘。** 图像叠加按第一张的比例显示两张预览的共同区域，交换顺序可能改变预览。保存时使用全幅 RAW，结果可包含预览外的内容。
- **配对看 NEF 的实际画幅。** 其他条件相同时，DX 不裁切 NEF 可以和 FX 或 4:3 不裁切 NEF 叠加，不能和实裁 DX NEF 配对。配套 JPEG／HEIF 的尺寸不决定配对。
- **不同润饰项目的输出范围不同。** NEF 处理可以恢复 FX。单独应用 D-Lighting 时保留拍摄画幅，直接裁切则按所选框保存。
- **刷入其他固件之前，先把图像区域改回 FX。** 原厂固件和不含照片工具的包没有新画幅的参数，取景可能反复重试或保持黑屏。
- **高速画面捕捉中不能用新增画幅。** C15/C30 只能选 FX 和 DX；C60/C120 与原厂一样不能选择图像区域。图像区域不是 FX 或 DX 时，按钮不会调用 C 档（v0.5.10 起）。**v0.5.9 及更早版本中，请先选 FX 或 DX 再用按钮调用 C 档：以其他图像区域连拍后立即调用，相机可能停止响应。** 任何图像区域下，连拍后都请等相机处理完照片再调用 C 档，否则相机可能变得迟缓且按键无反应；v0.5.10 会在处理完成前拒绝切换。
- **软件显示的裁切名称可能不对。** 实际像素尺寸正确，但元数据借用了原厂已有的裁切代码：exiftool 把 4:3 显示为“5:4 Crop”，2.39:1 显示为“3:2 Crop”，65:24 显示为“2.8x Movie Crop”。

画幅尺寸见[照片裁切指南](photo-crop.md)。

## N-RAW 3:2 与 N-RAW 四档

- **3:2 只限 N-RAW 文件类型。** “N-RAW 12位 3:2(NEV)”提供 8.3K 30／25／24p（8256×5504）和 4.1K 120p 至 24p（4128×2752）。8.3K 3:2 最高 30p，ProRes／H.265 仍为 16:9。i 菜单没有文件类型项，需在视频拍摄菜单切换。
- **离开 3:2 后对焦点可能停在多出的一行。** 按一次多重选择器即可回到 16:9 网格。
- **3:2 画面最上、最下各一行对焦点可能不会启用。** N-RAW 3:2 下，自动区域 AF 的合焦绿框可能最多只亮到从上数第二行和从下数第二行；对象跟踪 AF 把对焦框放在最外一行后按 OK，框可能向内移动一行。
- **两档画质的软件会合并档位名称。** 为兼容这类读取器，Fine 映射为 High、Basic 映射为 Normal；软件显示的两档名称不能用于区分实际的四档编码。
- **低码率档位有细节损失。** Basic 使用 1.0 bit/像素预算，实拍已观察到高频纹理减弱。8.3K 3:2 High 为 2.5 bit/像素，低于普通 8.3K 30／25／24p High 的 3.0 bit/像素；不能把两者视为相同的单位像素压缩预算。

模式选择与各档码率预算见 [N-RAW 3:2 指南](opengate-nraw.md)。

## English

Applies to the current four-group release, v0.5.16, built from official Nikon Z8 C 3.11. Historical limitations name their affected releases.

### Subject detection and AF

- **The detection models and AF options of v0.5.7 have been tried on one Z8 only.** They work. No measured comparison with Nikon's firmware has been made.
- **Following birds in flight (v0.5.16) has not been confirmed on a camera yet.** Sitting birds work on one Z8. A bird that is mostly hidden may not be found, and a focus box that starts on a lamp does not move to a bird sitting still next to it. To get Nikon's tracking back, build again without Steadier subject tracking; this also applies to the other subjects.
- **Bird AF Boost was removed in v0.5.11.** Do not use this option of v0.5.9 and v0.5.10: in test firmware with the same code, the camera stopped responding during bursts, and the cause was not found. The Birds model of v0.5.16 comes from the same project, but none of that option's code is included. `BIRDFIND` and `BIRDEXAM` on a memory card are not read. See [the guide](subject-detection.md#birds).

### RAW capture and pre-capture

- **Lightroom does not open C120 NEFs.** A C120 HE★ NEF was tried in Lightroom on one Mac and did not open; neither did four copies with changed header tags. Adobe DNG Converter 18.1.1 also failed to convert the HE and HE★ samples. There is no fix in the firmware at present. NX Studio 1.11.0 exports both as 4128×2752 16-bit TIFFs, which you can import into Lightroom. You can also process individual NEFs in the camera with Still-photo tools. If you work in Adobe software, shoot C120 in RAW+JPEG.
- **C120 processing is fixed at S.** RAW pre-capture alone records C120 NEFs. Include Still-photo tools to process them individually at 4128×2752. L and M are disabled. Other NEFs retain their previous size setting.
- Pre-capture supports HE and HE★. C15/C30 offer FX/L or DX/L, C60 uses DX/L and C120 uses S with the FX field of view. A saved lossless setting uses HE★ until ordinary shooting resumes. HLG, HEIF and separate secondary JPEG sizes are unavailable.
- Admission, reservations, overflow switching and r/buffer display retain the stock JPEG plan, although the remaining-shot estimate includes NEF and ordinary JPEG quality. Queued NEFs are not all reserved. Database refusal attempts JPEG fallback even for RAW-only. Keep space on each destination card; the displayed count is not a guaranteed NEF capacity.
- RAW burst length is limited by the buffer and the in-camera decode. RAW buffers remain occupied until NEF writing finishes, and a burst ends when the buffer is full; pre-release frames count against it, and short intervals between bursts leave fewer frames. Before a NEF is written, the camera decodes each frame's compressed RAW once more for the previews, at about 245 MB per second, so in FX HE reaches at most about 14 frames per second and HE★ about 8.6; a faster card does not lengthen bursts. A contributor measured on a Z8 with a CFexpress card, RAW-only: C30 FX HE about 184 frames and HE★ about 74, C15 FX HE★ about 130, C60 DX HE★ about 201 ([PR #61](https://github.com/XinmiaoZhao/NikonFirmwarePatch/pull/61)). HE★ uses more memory and card space than HE.
- After a failed or missing NEF write, later frames in that burst may be JPEG only. Wait for writes to finish and check both cards before starting another burst. v0.5.2 neither creates nor reads `Z8PRESTP.BIN`. [Legacy stop file](stop-file.md)
- Pre-capture NEFs have six SubIFDs and include XMP and NEFInfo records for distortion and vignetting. The neutral SubIFD3 map lacks the scene brightness distribution of an ordinary exposure. Some metadata, including custom tone curves, can be incomplete.
- Pre-capture NEFs recorded with v0.5.1 or earlier still cannot be processed in camera: they have fewer than six sub-IFDs, and Retouch › NEF (RAW) processing reports that they cannot be edited ([#23](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/23), [#27](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/27)). Process them on a computer.
- With Still-photo tools installed, C15 through C120 keep their own sizes and use JPEG for compressed photos. HEIF, the added crops and Uncropped RAW are disabled.

### Log and desqueeze

- Editing software can misread Log. Resolve identifies S-Log3/Log3G10 clips as Rec709 (Scene); assign the input gamut and curve in the media pool. See [Log settings and grading](log-colour.md#english).
- S-Log3 and Log3G10 colour is fitted: their recording matrices are fitted to the decoded same-scene N-RAW, so some scenes or low light can show a colour cast. See the [colour report](log-colour-report.en.md).
- S-Log3 keeps the stock non-negative clamp. See the [colour report](log-colour-report.en.md) for saturated cyan-blue, shadows and other exposures.
- Log3G10 recordings omit the F mapping that RED applies when decoding N-RAW; apply the [F LUT](../luts/README.md) in post if needed.
- Desqueeze changes the display geometry only; recordings keep their pixel aspect. Playback uses the current factor, so switch it or turn it off when reviewing clips from other lenses.

### ProRes

- Resetting the movie menu does not reset the added grade; select the desired grade again.
- Dimensions and frame rates remain those of stock ProRes 422. ProRes RAW and 3:2 are not added.

### Pixel shift

- **v0.5.14 brings the merge back in every menu language of the camera.** The merge code is that of v0.5.6. It works on one Z8; the last changes to the look and keys of the dialogs were checked in an emulator only.
- **v0.3.0/v0.3.0-r1 recognize only groups whose first file number is `0001`, `2049`, `4097`, `6145` or `8193`**; other groups give an empty list ([issue #17](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/17)). v0.4.0 fixed group recognition. On camera, 4- and 16-frame groups starting at 4660 and 4664 merged successfully.
- The list says why a group cannot be merged: HE RAW, DX, missing or duplicate. Single pictures whose shooting data does not meet the requirements are still left out. If a complete group from the camera does not appear, keep the originals and report it.
- Requires complete 4/8/16/32-frame FX/L 8256×5504 14-bit lossless NEF groups. HE/HE★, DX, incomplete and duplicate groups are unsupported.
- Thumbnails show the first frame. View the merged NEFX on a computer; camera playback does not display the merged result.
- Output is 8256×5504 for 4/8 frames and 16512×11008 for 16/32. Repeated merges use new filenames without overwriting inputs or earlier outputs.

### Focus shift shooting

- **v0.5.14 keeps the screen on during the whole series.** This works on one Z8, but not every interval was tested. With very short intervals the picture may pause or flicker. Focus peaking is shown when Custom Setting a13 is on; smooth surfaces may show no color. See [the guide](focus-shift.md#english).

### SDR HEIF

- **Standalone D-Lighting can take time on HLG files.** Output retains HLG colour. Wait for the camera to finish saving before continuing.
- With SDR HEIF selected, HDR overlay and multiple exposure are disabled and the photo menu's time-lapse movie is fixed to H.265 10-bit, as with stock HLG. Selecting JPEG restores them.
- **NX Studio may enable HDR editing for an SDR NEF.** This occurred in NX Studio 1.11.0 with two uncropped DX NEFs shot in RAW+SDR HEIF. The exported TIFFs also looked too bright. Turning off HDR editing in the Adjustments tab before exporting restored normal brightness on both SDR samples. For native HLG, choose the range appropriate to your output.
- C15 through C120 cannot shoot HEIF. These modes use JPEG for compressed photos and disable HEIF; an ordinary release mode restores the active bank’s saved preference.
- HEIF support varies by application. The files are confirmed to open with correct colour in macOS Preview, iPhone Photos, Windows 11 Photos and the Xiaomi 13 Ultra gallery; other applications, devices and system versions may not read them correctly. See the [SDR HEIF guide](sdr-heif.md#compatibility) for how each platform is handled.

See the [SDR HEIF guide](sdr-heif.md).

### Still crop ratios

- **Some Adobe software may reject NEFs or show the wrong crop.** With Uncropped RAW off, Adobe DNG Converter 18.1.1 could not convert the 2.39:1 or 65:24 (XPan) samples. It converted 4:3 but set the default crop to the central 5392×3592 DX area. NX Studio 1.11.0 exported the lossless samples at the correct sizes for all three physical crops. For a Lightroom or Camera Raw workflow, try enabling Uncropped RAW in ordinary shooting to retain FX data and test a sample first.
- **The initial preview in NX Studio may look stretched.** For an uncropped NEF framed at a ratio other than 3:2, the main preview may stretch the composition to 3:2 while the navigator keeps the original proportions. A RAW adjustment such as exposure compensation renders the full FX frame.
- **An overlay preview may omit the edges of an uncropped NEF.** The preview uses the common area at the aspect ratio of the first image. Reversing the order can change the preview. The saved overlay uses the full RAW frame and may include more of the scene.
- **Pairing uses the actual RAW image area.** Subject to the other pairing rules, an uncropped DX NEF can pair with an FX or uncropped 4:3 NEF, but not a physically cropped DX NEF. The size of a companion JPEG or HEIF does not decide eligibility.
- **Retouch operations use different areas.** NEF processing can recover the FX frame. Standalone D-Lighting retains the shooting area. Trim saves the selected rectangle.
- Return the image area to FX before installing other firmware. Stock firmware and packages without the still-photo tools lack the parameters for the new areas; live view can keep retrying or stay black.
- The added areas are not available in high-speed frame capture. C15/C30 offer only FX and DX; at C60/C120 Choose image area is unavailable, as on the stock camera. While the image area is not FX or DX, a button does not recall C modes (since v0.5.10). **With v0.5.9 or earlier, select FX or DX before recalling a C mode with a button: the camera can stop responding when that is done right after a burst with another image area.** With any image area, wait until the camera has finished the pictures of a burst before recalling a C mode; otherwise it can become slow and not react to its buttons. v0.5.10 refuses the change until then.
- Pixel dimensions are correct, but the metadata reuses existing stock crop codes: exiftool shows 4:3 as "5:4 Crop", 2.39:1 as "3:2 Crop" and 65:24 as "2.8x Movie Crop".

See the [still crop guide](photo-crop.md).

### N-RAW 3:2 and N-RAW tiers

- 3:2 is limited to the N-RAW 12-bit 3:2 (NEV) file type: 8.3K 30/25/24p (8256×5504) and 4.1K 120p to 24p (4128×2752). 8.3K 3:2 stops at 30p, and ProRes/H.265 stay 16:9. The i menu has no file type item; switch in the video recording menu.
- After leaving 3:2, the focus point can remain on an extra row; press the multi selector once to return to the 16:9 grid.
- In N-RAW 3:2, auto-area AF and subject-tracking AF may not use the top and bottom rows of focus points: auto-area AF may light its in-focus boxes only as far as the second row from the top and bottom, and a subject-tracking AF frame placed on the outermost row may move one row inward when OK is pressed.
- Compatibility metadata maps Fine to High and Basic to Normal for two-tier readers. Those labels cannot distinguish all four actual encoding grades.
- Basic uses a 1.0-bit/pixel budget, with reduced fine texture observed in camera samples. 8.3K 3:2 High uses 2.5 bits/pixel versus 3.0 for ordinary 8.3K 30/25/24p High.
