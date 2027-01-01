# 像素位移合成 / Pixel-shift merge

[简体中文](#简体中文) · [English](#english)

## 简体中文

### 功能

`--features still-photo-tools` 在照片拍摄菜单的“像素变化拍摄”中加入“像素变化合成”，浏览两张卡上的像素位移组，选择一组或多组并在机内合成 NEFX。同一组还包含 [SDR HEIF](sdr-heif.md) 和[照片裁切比例](photo-crop.md)。

v0.5.0 的页面改用原厂菜单的按键、底栏和字形：底栏显示可点按的“MENU 取消”和“OK 确定”，左键与 MENU 一样返回，确认页选择取消会回到列表，有损压缩的组显示“仅支持无损压缩”。合成引擎与 v0.4.0 相同。

v0.5.4 起，“像素变化合成”从照片拍摄菜单移到“像素变化拍摄”的最后一行，页面位于原厂菜单框架内：左侧菜单栏保持显示，标题栏右侧的返回图标与 MENU 相同。每页 20 组，超过一页时标题栏显示页码。扫描超过约 1 秒才显示“正在扫描存储卡”。

v0.5.7 至 v0.5.13 没有本功能，因为它的界面文字只有英文和中文。v0.5.14 重新加入，并为相机的全部菜单语言提供名称、帮助、列表和进度文字。合成代码与 v0.5.6 相同，页面按原厂菜单的样式重做。

![像素变化合成的组列表 / Group list of Pixel shift merge](images/pixelshift-groups.png)

### 支持范围

起始文件编号、文件夹和卡槽不限（v0.4.0 起已包含组识别修复；v0.3.0／r1 只认起始编号 `0001`、`2049` 等，见[已知问题](known-issues.md)）。同一文件夹中可连续拍多组，跨过 `DSC_9999` 进入下一文件夹的组也可识别。

支持完整的 **4／8／16／32 张、FX/L、8256×5504、14-bit 无损压缩 NEF** 组。HE／HE★、DX、残缺或重复组不能合成；RAW 预拍生成的 HE／HE★ NEF 也不适用。补丁不改变像素位移拍摄动作。

### 使用步骤

1. 将照片拍摄菜单的“RAW录制”设为**“无损压缩”**，图像区域设为 FX。高效 RAW（HE／HE★）的组不能合成。
2. 使用原厂像素变化拍摄取得完整组，等待写卡完成。
3. 打开照片拍摄菜单 › 像素变化拍摄 › 像素变化合成（最后一行，向下滚动）。
4. 上下移动，按 ▶ 勾选组。⊖ 键勾选全部未合成的组，再按一次取消勾选。已有输出的组可单独勾选并再次合成。
5. 按 OK，在对话框中选择“是”。没有勾选任何组时，OK 合成光标所在的组。
6. 合成期间显示百分比和进度条，按键无效。请勿半按快门：相机会离开菜单，合成随之取消，未完成的文件会被删除。出现“处理完成”后按 OK 返回列表。等写入结束再关机或取卡。

列表中按 MENU、左键或点按返回图标返回。

### 输出与显示

列表显示存储卡、首张文件名、张数、状态和首帧缩略图。不能合成的组没有勾选框，并注明原因：HE RAW、DX、不全（例如 31/32）或重复；按 ▶ 或 OK 查看说明，再按 OK 或 ◀ 返回列表。合成失败时显示原因，按 OK 返回。输出在原组目录，名为 `DSC_XXXX_MERGED.NEFX`；重复合成使用 `_MERGED_2` 等新名，不覆盖原片或旧输出。默认不写日志。需要排查问题时，在构建工具的“高级”中勾选合成日志（命令行为 `--merge-log`），相机会把每次合成记录到存储卡根目录的 `PSMERGE.LOG`。

4／8 张组输出 **8256×5504**，16／32 张组输出 **16512×11008**。NEFX 在电脑上读取。

### 已知问题

- 合成已在一台 Z8 上测试可用。对话框最后的外观和按键调整只在模拟器中检查过。
- 相机把“像素变化拍摄”显示为灰色时（例如 C15 至 C120 释放模式、多重曝光或 HDR 叠加开启时），也不能打开“像素变化合成”。请先改用其他释放模式或关闭相应功能。
- 缩略图只显示首帧，机内回放不能查看最终合成结果。
- 输入格式和完整性必须满足上述条件；缺帧或重复的组不能选择。拍摄信息不符合要求的单张照片不会列出。
- 移动物体、机位变化和曝光变化会影响合成。内存不足时程序先减少缓存，再尝试同步处理；仍无法分配时提示错误。

## English

### Overview

`--features still-photo-tools` adds Pixel shift merge to Pixel shift shooting in the photo shooting menu. Browse groups on both cards, select one or more, and merge them into NEFX in the camera. The same group installs [SDR HEIF](sdr-heif.md) and the [still crop ratios](photo-crop.md).

In v0.5.0 the page uses the stock menu keys, footer and glyphs. The footer shows tappable MENU Cancel and OK keys, the left key goes back like MENU, Cancel on the confirmation page returns to the list, and lossy groups show "Use lossless". The merge engine is unchanged from v0.4.0.

Since v0.5.4 Pixel shift merge is the last row of Pixel shift shooting instead of a separate row in the photo shooting menu, and its page sits inside the stock menu frame: the left sidebar stays visible, and the back icon in the title bar acts as MENU. Each page lists 20 groups; the title bar shows the page number when there is more than one page. "Scanning cards..." appears only when a scan takes longer than about a second.

v0.5.7 to v0.5.13 do not have this function, because its screens were only in English and Chinese. v0.5.14 brings it back with the name, help, list and progress texts in every menu language of the camera. The merge code is that of v0.5.6; the screens are redesigned in the style of Nikon's menus.

![Group list of Pixel shift merge](images/pixelshift-groups.png)

### Supported modes

Any starting file number, folder and card slot is accepted (fixed since v0.4.0; v0.3.0/r1 accept only groups starting at `0001`, `2049` and similar, see [known issues](known-issues.md#english)). Several groups can be shot in one folder, and a group rolling over `DSC_9999` into the next folder is recognized.

Supports complete **4/8/16/32-frame, FX/L, 8256×5504, 14-bit lossless-compressed NEF** groups. HE/HE★, DX, incomplete and duplicate groups are unsupported, including HE/HE★ NEFs from pre-capture. The patch does not change pixel-shift shooting itself.

### Steps

1. Set RAW recording in the photo shooting menu to **Lossless compression** and the image area to FX. Groups in high efficiency RAW (HE/HE★) cannot be merged.
2. Capture a complete group using stock pixel-shift shooting and wait for writes to finish.
3. Open Photo shooting menu › Pixel shift shooting › Pixel shift merge (the last row; scroll down).
4. Move up and down, and press ▶ to select a group. The ⊖ button selects all groups that are not merged yet; press it again to clear the selection. A merged group can be selected by itself and merged again.
5. Press OK and choose Yes in the dialog. If no group is selected, OK merges the group under the cursor.
6. A percentage and a bar show the progress; the keys do nothing until the merge ends. Do not half-press the shutter button: the camera then leaves the menu, which cancels the merge and removes the unfinished file. Press OK at "Processing complete" to return to the list. Wait for writes before power-off or card removal.

In the list, MENU, the left key or the back icon goes back.

### Files and display

The list shows the card, first filename, number of shots, status and a thumbnail of the first frame. Groups that cannot be merged have no checkbox and say why: HE RAW, DX, missing (for example 31/32) or duplicate. Press ▶ or OK for an explanation, then OK or ◀ to return to the list. If a merge fails, the camera shows the reason; press OK to return. Output is `DSC_XXXX_MERGED.NEFX` beside the originals; repeated merges use `_MERGED_2` and subsequent names without overwriting inputs or earlier outputs. No log is written by default. To find a problem, tick the merge log under Advanced in the builder (`--merge-log` on the command line); the camera then adds each merge to `PSMERGE.LOG` in the root of the card.

Output is **8256×5504** for 4/8 frames and **16512×11008** for 16/32 frames. Read NEFX on a computer.

### Known issues

- The merge works on one Z8. The last changes to the look and keys of the dialogs were checked in an emulator only.
- While the camera greys out Pixel shift shooting (for example in the C15 to C120 release modes, or with multiple exposure or HDR overlay on), Pixel shift merge cannot be opened either. Change the release mode or turn that function off first.
- Thumbnails show the first frame only; camera playback does not display the final merge.
- Input format/completeness must meet the conditions above; groups with missing or duplicate frames cannot be selected. Single pictures whose shooting data does not meet the requirements are not listed.
- Subject movement, camera movement and exposure changes affect merging. Under memory pressure, the program reduces cache size, then tries synchronous processing; allocation failure produces an error.

## 相关文档 / Related documents

[构建与截图 / Build and screenshots](../README.md) · [已知问题 / Known issues](known-issues.md) · [验证记录 / Validation](validation.md) · [致谢与许可 / Attribution](../NOTICE.md)
