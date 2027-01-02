# 更新日志 / Changelog

## v0.5.16 — 新的鸟类侦测模型与鸟类跟踪规则 / New detection model and tracking rule for birds

以下为相对 v0.5.15 的变化。示例固件版本为 05.16。**停着的鸟已在一台 Z8 上测试可用；飞行中的跟踪尚未在相机上确认。**

- **鸟类模型改为 `BIRDFIND.BIN`，取代 `PCNNP744_V4.BIN`。** 在 600 mm 镜头的试拍中，它能找到很小、很远或部分被遮挡的麻雀，V4 在同类场景中几乎找不到。它来自同一项目 [YCX81/expeed7-models](https://github.com/YCX81/expeed7-models)，许可相同。其他对象的模型不变。
- **“更稳定的对象跟踪”对鸟类使用新规则（自动区域 AF）。** 从相机选择的鸟开始；其他侦测结果只有在移动时才能接管对焦框，因此灯具、屋檐等静止物体不会再抢走它。此规则不会自行取消对焦框。其他对象和其他 AF 区域模式的跟踪与 v0.5.15 完全相同。见[说明](docs/subject-detection.md#鸟类)。
- 已知限制：被大部分遮挡的鸟可能找不到；对焦框起初在灯具上时，不会转到旁边静止的鸟。
- 不包含已移除的 Bird AF Boost 的代码，只使用其中的一个模型文件。

### English

Changes since v0.5.15. The example firmware version is 05.16. **Sitting birds work on one Z8; following birds in flight has not been confirmed on a camera yet.**

- **The Birds model is now `BIRDFIND.BIN` instead of `PCNNP744_V4.BIN`.** In test photos with a 600 mm lens it found very small, distant and partly hidden sparrows; V4 found almost none in similar scenes. It comes from the same project, [YCX81/expeed7-models](https://github.com/YCX81/expeed7-models), under the same licence. The models of the other subjects are unchanged.
- **Steadier subject tracking has a new rule for Birds in Auto-area AF.** It starts with the bird the camera chooses, and another detection can take over the focus box only when it moves. Lamps, roof ends and other still objects no longer take the box away. The rule never removes the focus box by itself. Tracking of the other subjects and in the other AF-area modes is exactly as in v0.5.15. See [the guide](docs/subject-detection.md#birds).
- Known limits: a bird that is mostly hidden may not be found, and a focus box that starts on a lamp does not move to a bird sitting still next to it.
- None of the code of the removed Bird AF Boost is included, only one of its model files.

## v0.5.15 — i 菜单的峰值对焦项目显示 a13，合成列表左对齐 / The Focus peaking tile of the i menu shows a13, merge list left-aligned

以下为相对 v0.5.14 的变化。示例固件版本为 05.15。**两项均已在一台 Z8 上测试可用。**

- ***i* 菜单的“峰值对焦”项目始终显示自定义设定 a13。** 原厂显示的是“当前是否正在显示峰值”，因此在自动对焦时，即使 a13 已开启也显示 PEAK OFF。照片和视频的 *i* 菜单均适用。峰值本身的显示时机不变。见[说明](docs/focus-shift.md)。
- **像素变化合成的列表中，各组的状态左对齐。** 张数、“HE RAW”等状态此前居中显示，各行的起点不一致。
- 两项都属于“照片工具”。不选该组时，与原厂相同。

### English

Changes since v0.5.14. The example firmware version is 05.15. **Both changes work on one Z8.**

- **The Focus peaking tile of the *i* menu always shows Custom Setting a13.** Nikon's tile shows whether peaking is on the screen at that moment, so in autofocus it says PEAK OFF although a13 is on. This applies to the *i* menu of photo and video. When peaking itself is shown does not change. See [the guide](docs/focus-shift.md#english).
- **The status of each group in the Pixel shift merge list is left-aligned.** The number of shots, "HE RAW" and the other texts were centred, so they started at a different place in each row.
- Both belong to Still-photo tools. Without that group, the camera works as with Nikon's firmware.

## v0.5.14 — 像素变化合成回归，焦点偏移显示画面 / Pixel shift merge is back, picture during focus shift

以下为相对 v0.5.13 的变化。示例固件版本为 05.14。**两项均已在一台 Z8 上测试可用。**

- **机内像素变化合成重新加入，并支持相机的全部菜单语言。** 位置仍是照片拍摄菜单 › 像素变化拍摄 › 像素变化合成。v0.5.7 移除它，是因为界面只有英文和中文。合成代码与 v0.5.6 相同。见[说明](docs/pixelshift.md)。
- **合成页面按原厂菜单的样式重做。** 页面只列出照片组；“全部”“选择”和“合成”是底栏按键。合成前以对话框确认，随后只显示张数、百分比和进度条；合成期间按键无效。对话框的外观和按键与原厂相同。不能合成的组会注明原因。像素变化照片须以 FX 拍摄，并将“RAW录制”设为“无损压缩”；高效 RAW 的组不能合成。对话框最后的外观和按键调整只在模拟器中检查过。
- **合成日志改为可选，默认关闭。** 存储卡上不再出现 `PSMERGE.LOG`。需要时在构建工具的“高级”中勾选，或使用 `--merge-log`。
- **焦点偏移拍摄期间保持显示取景画面。** 原厂固件从开始到结束一直黑屏。任何间隔均有效。拍摄时刻不变。开启自定义设定 a13“峰值对焦”后，峰值随每一张显示当前对焦平面。见[说明](docs/focus-shift.md)。
- 两项都属于“照片工具”。不选该组时，这两处与原厂相同。

### English

Changes since v0.5.13. The example firmware version is 05.14. **Both changes work on one Z8.**

- **Pixel shift merge in the camera is back, in every menu language.** It is in Photo shooting menu › Pixel shift shooting › Pixel shift merge, as before. v0.5.7 removed it because its screens were only in English and Chinese. The merge code is that of v0.5.6. See [the guide](docs/pixelshift.md#english).
- **New merge screens in the style of Nikon's menus.** The page lists only the groups. Select all, Select and Merge are buttons in the bottom bar. The question before a merge is a dialog. The progress shows only a percentage and a bar, and the keys do nothing until the merge ends. The dialogs look and respond to the keys like Nikon's own. Groups that cannot be merged say why. Pixel shift pictures must be taken in FX with RAW recording set to Lossless compression; groups in high efficiency RAW cannot be merged. The last changes to the look and keys of the dialogs were checked in an emulator only.
- **The merge log is optional and off by default.** `PSMERGE.LOG` no longer appears on the card. Tick it under Advanced in the builder, or use `--merge-log`, when you need it.
- **The screen stays on during focus shift shooting.** Nikon's firmware keeps it black from start to end. This applies to every interval. The time of each shot does not change. With Custom Setting a13 Focus peaking on, peaking shows the plane of focus of each shot. See [the guide](docs/focus-shift.md#english).
- Both belong to Still-photo tools. Without that group, both work as in Nikon's firmware.

## v0.5.13 — 鸟类使用更稳定的对象跟踪 / Steadier subject tracking for birds

以下为相对 v0.5.12 的变化。示例固件版本为 05.13。**鸟类的跟踪尚未在相机上测试。**

- **“更稳定的对象跟踪”现在也用于“鸟类”。** 照片和视频中，“拍摄对象侦测”设为“鸟类”时，使用与“动物”相同的跟踪调整；此前使用原厂跟踪。目的是减少对焦框在头部、身体和翅膀之间的跳动，并在鸟短暂被遮挡时保持跟踪。它不改变侦测模型：如果侦测落在翅膀或尾部，对焦框可能在那里停留更久。见[说明](docs/subject-detection.md)。
- 其他对象和其他功能不变。不选“更稳定的对象跟踪”时，鸟类仍使用原厂跟踪。

### English

Changes since v0.5.12. The example firmware version is 05.13. **Tracking of birds has not been tested on a camera yet.**

- **Steadier subject tracking now also works for Birds.** With Subject detection set to Birds, photo and video use the same tracking adjustments as Animals; earlier versions used Nikon's tracking. The aim is a focus box that jumps less between head, body and wings, and holds when the bird is briefly hidden. The detection model is the same: if it lands on a wing or the tail, the box may stay there longer. See [the guide](docs/subject-detection.md#english).
- Other subjects and other features do not change. Without Steadier subject tracking, birds still use Nikon's tracking.

## [v0.5.12](https://github.com/ngtamphuong/NikonFirmwarePatch/releases/tag/v0.5.12) — “重新调用拍摄功能”菜单 / Recall shooting functions menu

以下为相对 v0.5.11 的变化。示例固件版本为 05.12。**已在一台 Z8 上测试可用。**

- **照片拍摄菜单中增加“重新调用拍摄功能”，也可添加到“我的菜单”。** 它直接打开该功能的设定，不必再经过自定义设定 f2 和按钮。这些设定由所有按钮共用。将它放在“我的菜单”第一位，并把“访问我的菜单中首项”指定给一个按钮，按一次即可打开。见[说明](docs/raw-precapture.md)。
- 换用其他固件前，请先从“我的菜单”中删除“重新调用拍摄功能”。
- 其他功能不变。

### English

Changes since v0.5.11. The example firmware version is 05.12. **Works on a Z8.**

- **Recall shooting functions is now in the photo shooting menu, and can be added to My Menu.** It opens the settings of that function directly, without going through Custom settings f2 and a button. All buttons share these settings. With the item first in My Menu and Access top item in MY MENU assigned to a button, one press opens them. See [the guide](docs/raw-precapture.md#english).
- Remove Recall shooting functions from My Menu before you install other firmware.
- Nothing else changes.

## [v0.5.11](https://github.com/ngtamphuong/NikonFirmwarePatch/releases/tag/v0.5.11) — 移除 Bird AF Boost / Bird AF Boost removed

以下为相对 v0.5.10 的变化。示例固件版本为 05.11。**已在一台 Z8 上试用，目前没有出现停止响应。对准鸟头的次数比 Bird AF Boost 少，更常落在翅膀和尾部。**

- **移除实验选项 Bird AF Boost，包括它的两个模型和全部代码。** 在使用相同代码的测试版固件中，相机曾在连拍时停止响应，原因未确认；对焦框也会在鸟的头部、身体和翅膀之间跳动。鸟类使用 V4 模型配合原厂跟踪，两个应用中默认选择。**使用 v0.5.9 或 v0.5.10 且开启了 Bird AF Boost 的用户，请更新固件。**
- 其他功能不变。v0.5.10 对按钮调用 C 档的修正保留。

### English

Changes since v0.5.10. The example firmware version is 05.11. **It has been tried on one Z8 and has not stopped responding so far. It finds the head of a bird less often than Bird AF Boost did, and lands on the wings or tail more often.**

- **The experimental Bird AF Boost option is removed, with both of its models and all of its code.** In test firmware with the same code, the camera stopped responding during bursts, and the cause was not found; the focus box also jumped between the head, body and wings of a bird. Birds use the V4 model with Nikon's tracking, which is selected by default in both apps. **If you use v0.5.9 or v0.5.10 with Bird AF Boost on, please update the firmware.**
- Nothing else changes. The C mode recall fixes of v0.5.10 stay.

## [v0.5.10](https://github.com/ngtamphuong/NikonFirmwarePatch/releases/tag/v0.5.10) — Bird AF Boost 与 C 档调用修正 / Bird AF Boost and C mode recall fixes

以下为相对 v0.5.9 的变化。示例固件版本为 05.10。**C 档调用和 Bird AF Boost 的修正均已在一台 Z8 上试用可用。C 档在相机空闲时可正常调用，连拍后不再迟缓。**

- **影像区域不是 FX 或 DX 时，按钮不再调用 C15、C30、C60 或 C120。** 以其他影像区域连拍后立即调用 C 档，相机会停止响应，因为 C 档会强制改用 FX 或 DX。现在此时按下按钮不改变释放模式。“高速连拍 C30/C60/C120”和“调用拍摄功能”均适用。
- **上一组照片处理完之前，按钮不再切换到 C 档或从 C 档切换。** 在 FX 下以 L 连拍后立即调用 C30，相机会变得迟缓且按键无反应。现在需等相机处理完已拍照片后再按一次按钮；RAW 连拍后可能需要数秒。
- **修正 Bird AF Boost 在 65:24 和 2.39:1 影像区域下的问题。** v0.5.9 始终按 3:2 画面计算，对焦框会偏低，相机可能停止响应，直到取出电池。现在使用当前影像区域的实际尺寸，16:9、4:3 和 1:1 下的位置也更准确。
- **修正在未使用 UTF-8 的 Windows（如简体中文系统）上构建时的 `'gbk' codec can't encode character` 错误**（[#91](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/91)）。固件内容不受影响。
- **Bird AF Boost 对焦所需的计算更少。** 结果不变；在模拟中，每次对焦计算的指令数约减少七成。

Bird AF Boost 的两项均来自 z8-extended 尚未合并的改动（[#22](https://github.com/YCX81/z8-extended/pull/22)、[#21](https://github.com/YCX81/z8-extended/pull/21)），并针对本项目作了调整。

### English

Changes since v0.5.9. The example firmware version is 05.10. **The C mode recall and Bird AF Boost fixes have been tried on one Z8 and work. C modes are recalled normally when the camera is idle, and there is no more lag after a burst.**

- **A button no longer recalls C15, C30, C60 or C120 while the image area is not FX or DX.** The camera froze when a C mode was recalled right after a burst with another image area, because C modes force FX or DX. The button now leaves the release mode as it is in that case. This applies to High-speed burst C30/C60/C120 and to Recall shooting functions.
- **A button no longer switches to or from a C mode until the previous pictures are finished.** With FX, the camera became slow and did not react to its buttons when C30 was recalled right after an L burst. Wait until the camera has finished the pictures, then press the button again; after a RAW burst this can take several seconds.
- **Bird AF Boost is fixed for the 65:24 and 2.39:1 image areas.** v0.5.9 always assumed a 3:2 picture, so the frame sat too low and the camera could stop responding until the battery was removed. It now uses the real size of the image area, which also places birds more accurately in 16:9, 4:3 and 1:1.
- **Fixed the `'gbk' codec can't encode character` error when building on Windows systems that do not use UTF-8, such as Simplified Chinese** ([#91](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/91)). The firmware itself is not affected.
- **Bird AF Boost needs less computing to focus.** The results are the same; in simulation each focus calculation takes about 70% fewer instructions.

Both Bird AF Boost changes come from z8-extended changes that are not merged there yet ([#22](https://github.com/YCX81/z8-extended/pull/22), [#21](https://github.com/YCX81/z8-extended/pull/21)), adapted for this project.

## [v0.5.9](https://github.com/ngtamphuong/NikonFirmwarePatch/releases/tag/v0.5.9) — Bird AF Boost（实验） / Bird AF Boost (experimental)

以下为相对 v0.5.8 的变化。不选 Bird AF Boost 时，固件除“关于NFP”中的工具版本外与 v0.5.8 相同。示例固件版本为 04.18。

- **可选 Bird AF Boost，默认关闭。** 来自 z8-extended：用两个专用模型寻找并确认鸟类，并以自己的逻辑移动对焦框和焦点。用于照片模式，“拍摄对象侦测”设为“鸟类”时。两个模型都写入固件，不需要存储卡。它与鸟类模型（V4）二选一。**已在一台 Z8 上试用：相机启动正常，各类对象均可正常拍摄，鸟类侦测效果很好。**这套逻辑不用于视频；拍摄视频中的鸟类时，请将“拍摄对象侦测”设为“鸟类”，而不是“自动”。见[说明](docs/subject-detection.md)。
- 已知问题增加：Lightroom 打不开 C120 NEF。见[已知问题](docs/known-issues.md)。

### English

Changes since v0.5.8. Without Bird AF Boost, the firmware matches v0.5.8 apart from the toolkit version on About NFP. The example firmware version is 04.18.

- **Optional Bird AF Boost, off by default.** From z8-extended: it finds and confirms birds with two dedicated models, and moves the frame and the focus with its own logic, in photo mode with Subject detection set to Birds. Both models are written into the firmware, so no memory card is needed. It cannot be combined with the Birds model (V4). **It has been tried on one Z8: the camera starts and shoots normally with every kind of subject, and bird detection works very well.** Its logic does not run in video; to film birds, set Subject detection to Birds rather than Auto. See [the guide](docs/subject-detection.md#english).
- Known issues now say that Lightroom does not open C120 NEFs. See [Known issues](docs/known-issues.md#english).

## [v0.5.8](https://github.com/ngtamphuong/NikonFirmwarePatch/releases/tag/v0.5.8) — 按钮功能：预拍开关与按住时的释放模式 / Button functions: pre-release capture, and release modes while held

以下为相对 v0.5.7 的变化，只涉及 RAW 预拍组；不含 `raw-precapture` 的组合除“关于NFP”中的工具版本外与 v0.5.7 相同。示例固件版本为 04.17。**两项功能均已在一台 Z8 上测试可用。**

- **按住按钮时使用高速连拍、C30、C60 或 C120。** “自定义控制(拍摄)”的功能列表增加“高速连拍 H”“高速连拍 C30”“高速连拍 C60”和“高速连拍 C120”；松开按钮后恢复原来的释放模式，其他设定不变。见[说明](docs/raw-precapture.md)。
- **预拍开关可指定给按钮。** “自定义控制(拍摄)”的功能列表增加“预拍开关”。每按一次按钮，预拍连拍在“关闭”和上次使用的时长之间切换。新功能的名称已译成相机的全部语言，未经母语者审阅。见[说明](docs/raw-precapture.md)。

### English

Changes since v0.5.7, in RAW Pre-capture only; selections without `raw-precapture` match v0.5.7 apart from the toolkit version on About NFP. The example firmware version is 04.17. **Both functions work on a Z8.**

- **Continuous high-speed, C30, C60 or C120 while a button is held.** The list of functions in Custom controls (shooting) has High-speed burst H, High-speed burst C30, High-speed burst C60 and High-speed burst C120. Releasing the button returns to the previous release mode; other settings do not change. See [the guide](docs/raw-precapture.md#english).
- **Pre-release capture can be switched with a button.** The list of functions in Custom controls (shooting) has Toggle Pre-Release Capture. Each press switches Pre-release burst between off and the length used last. The names of the new functions are translated into every camera language; native speakers have not reviewed them. See [the guide](docs/raw-precapture.md#english).

## [v0.5.7](https://github.com/ngtamphuong/NikonFirmwarePatch/releases/tag/v0.5.7) — 拍摄对象侦测模型与 AF 选项 / Subject-detection models and AF options

以下为相对 v0.5.6 的变化。除移除像素变化合成、菜单文字和“关于NFP”中的工具版本外，四组功能与 v0.5.6 相同。示例固件版本为 04.14。**侦测模型、单点 AF 侦测和跟踪调整已在一台 Z8 上测试可用；鸟类的效果不如人物。**

- **移除像素变化合成。** 照片工具不再提供机内合成，“像素变化拍摄”菜单恢复原厂内容。Nikon 原有的像素变化拍摄功能不受影响，拍摄的 NEF 组可在电脑上用 NX Studio 合成。需要机内合成时请使用 v0.5.6。
- **可分别替换人物、动物、鸟类、交通工具和飞机的侦测模型。** 未选择的对象使用原厂模型。动物和交通工具同时替换照片模式下 AF 工作时使用的 QDATA 模型，两者都写入固件。模型文件已随工具和应用提供。
- **单点 AF 的拍摄对象侦测。** 选择后，照片和视频模式的单点 AF 也会侦测对象，不增加菜单项。其他 AF 区域模式与原厂相同，动态区域 AF 不侦测对象。
- **更稳定的对象跟踪。** 来自 z8-extended。“鸟类”和“关闭”使用原厂逻辑。
- **相机菜单文字已译为全部菜单语言。** 此前“SDR文件格式”“文件格式”“RAW不裁切”和“关于NFP”在中文以外的语言中显示英文；泰语、印地语和阿拉伯语的“Log设定”和“变形镜头还原显示”也是如此。“Extended high-speed”现在在每种语言中都按此名翻译，不再使用原厂“高速画面捕捉+”的名称。译文沿用相机原有用词，未经母语者审阅。
- 本版不含 z8-extended 的 Bird AF Boost（`BIRDFIND`、`BIRDEXAM`）。
- macOS 与 Windows 界面增加“拍摄对象侦测与 AF”一节，四组功能、侦测模型和 AF 选项默认全部选中。见[说明](docs/subject-detection.md)。

### English

Changes since v0.5.6. The four feature groups match v0.5.6 apart from the removal of Pixel shift merge, menu texts and the toolkit version on About NFP. The example firmware version is 04.14. **The detection models, Single-point AF detection and tracking adjustments work on a Z8; birds do not work as well as people.**

- **Pixel shift merge is removed.** Still-photo tools no longer merges in the camera, and the Pixel shift shooting menu is Nikon's again. Nikon's own pixel shift shooting is unaffected; merge its NEF groups on a computer with NX Studio. For merging in the camera, use v0.5.6.
- **The detection models for People, Animals, Birds, Vehicles and Airplanes can be replaced one by one.** A subject that is not chosen keeps Nikon's model. Animals and Vehicles also replace the QDATA networks used in photo mode while AF is active; both are written into the firmware. The model files come with the tool and the apps.
- **Subject detection in Single-point AF.** When chosen, Single-point AF also detects subjects, for photo and video, with no added menu items. The other AF-area modes work as in Nikon's firmware; Dynamic-area AF detects no subjects.
- **Steadier subject tracking.** From z8-extended. Birds and Off use Nikon's logic.
- **The menu texts are translated into every menu language of the camera.** SDR file format, File format, Uncropped RAW and About NFP were in English outside Chinese, as were Log settings and Anamorphic desqueeze in Thai, Hindi and Arabic. Extended high-speed is now translated as such in every language, instead of using Nikon's name for High-speed frame capture +. The translations follow the camera's own wording and have not been reviewed by native speakers.
- z8-extended's Bird AF Boost (`BIRDFIND`, `BIRDEXAM`) is not included.
- The macOS and Windows builders have a Subject Detection and AF section, and all feature groups, models and AF options start selected. See [the guide](docs/subject-detection.md#english).

## [v0.5.6](https://github.com/ngtamphuong/NikonFirmwarePatch/releases/tag/v0.5.6) — C15 至 C120 收进“高速画面捕捉+” / C15 to C120 under Extended high-speed

以下为相对 v0.5.5 的变化，只涉及 RAW 预拍组；不含 `raw-precapture` 的 7 种组合除“关于NFP”中的工具版本外与 v0.5.5 相同。示例固件版本为 04.13。

- **“重新调用拍摄功能”和“重新调用拍摄功能(保持)”的释放模式中，C15、C30、C60 和 C120 收进一项“高速画面捕捉+”。** 打开后选择 15、30、60 或 120 fps，与“高速连拍”和“低速连拍”的操作一致。选项、该菜单项和上一级页面使用实时取景中带数字的连拍图标；“高速连拍”和“低速连拍”改用同样大小的图标。未选择 C 档时，该菜单项不显示图标。名称取自相机原有文字；英文为“Extended high-speed”。已保存的设定不变。已在 Z8 上测试。见[RAW 预拍指南](docs/raw-precapture.md)。

### English

Changes since v0.5.5, limited to the RAW pre-capture group; the seven selections without `raw-precapture` match v0.5.5 apart from the toolkit version on About NFP. The example firmware version is 04.13.

- **C15, C30, C60 and C120 share one entry, Extended high-speed, in the Release mode list of Recall shooting functions and Recall shooting functions (hold).** It opens a list of 15, 30, 60 and 120 fps, as Continuous high-speed and Continuous low-speed do. The options, the entry and the page above it show the burst icons with 15, 30, 60 and 120 from live view; Continuous high-speed and Continuous low-speed now use icons of the same size. The entry shows no icon while no C mode is selected. Languages other than English use Nikon's own name for these modes. Saved settings stay the same. Tested on a Z8. See [the RAW pre-capture guide](docs/raw-precapture.md#english).

## [v0.5.5](https://github.com/ngtamphuong/NikonFirmwarePatch/releases/tag/v0.5.5) — 重新调用拍摄功能可选 C15 至 C120 / C15 to C120 in Recall shooting functions

以下为相对 v0.5.4 的变化，只涉及 RAW 预拍组；不含 `raw-precapture` 的 7 种组合除“关于NFP”中的工具版本外与 v0.5.4 相同。示例固件版本为 04.12。

- **“重新调用拍摄功能”和“重新调用拍摄功能(保持)”的释放模式可选 C15、C30、C60 和 C120。** “保存当前设定”也会保存当前的 C 档。对应[问题 #41](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/41)第 2 项，基于 [@jamesphotography](https://github.com/jamesphotography) 的 [PR #72](https://github.com/XinmiaoZhao/NikonFirmwarePatch/pull/72) 改写：多重曝光、HDR 合成开启或定时拍摄进行中时不切换；是否切换只在按下按钮时决定一次；保存的值在其他固件中不起作用；改用未被占用的菜单项编号。已在 Z8 上测试。见[RAW 预拍指南](docs/raw-precapture.md)。
- **从 C 档可以调用单张拍摄、低速连拍和高速连拍。** 原厂固件在相机处于 C15 至 C120 时不更改释放模式。

### English

Changes since v0.5.4, limited to the RAW pre-capture group; the seven selections without `raw-precapture` match v0.5.4 apart from the toolkit version on About NFP. The example firmware version is 04.12.

- **C15, C30, C60 and C120 as the release mode of Recall shooting functions and Recall shooting functions (hold).** Save current settings also stores the current C mode. Item 2 of [issue #41](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/41), reworked from [PR #72](https://github.com/XinmiaoZhao/NikonFirmwarePatch/pull/72) by [@jamesphotography](https://github.com/jamesphotography): the release mode does not change while multiple exposure or HDR overlay is on or timed shooting is running; the decision is taken once, at the button press; the stored values have no effect on other firmware; the menu items use free IDs. Tested on a Z8. See [the RAW pre-capture guide](docs/raw-precapture.md#english).
- **Single frame, Continuous L and Continuous H can be recalled from a C mode.** Stock firmware leaves the release mode alone while the camera is in C15 to C120.

## [v0.5.4](https://github.com/ngtamphuong/NikonFirmwarePatch/releases/tag/v0.5.4) — 预拍选项和连拍速度随照片拍摄菜单库切换 / Pre-release options and frame rates per photo shooting menu bank

以下为相对 v0.5.3 的变化，涉及 RAW 预拍组和静态照片工具组；不含这两组的 3 种组合除“关于NFP”中的工具版本外与 v0.5.3 相同。示例固件版本为 04.11。

- **预拍选项和连拍速度随照片拍摄菜单库切换。** “扩展菜单库”开启时，预拍连拍、释放后连拍以及低速／高速连拍的拍摄速度与释放模式一起保存在每个照片拍摄菜单库（A–D）中。原厂固件中这四项属于自定义设定库；切换照片拍摄菜单库也会改变所选自定义设定库中的值，以最后切换的菜单库为准。已在 Z8 机身上测试。见[说明](docs/release-mode-banks.md)。
- “重设照片拍摄菜单”把所重设菜单库的这四项设为原厂默认值。从存储卡载入菜单设定后，四个菜单库均从文件中的值开始。
- **“像素变化合成”移到“像素变化拍摄”菜单的最后一行，页面改用原厂菜单框架。** 照片拍摄菜单不再有单独的一行。左侧菜单栏保持显示，标题栏右侧有返回图标（与 MENU 相同），页码只在超过 20 组时显示。打开时先扫描存储卡，再一次画出列表，避免闪烁；扫描超过约 1 秒才显示“正在扫描存储卡”。相机把“像素变化拍摄”显示为灰色时（例如 C15 至 C120、多重曝光或 HDR 叠加开启时），也不能打开合成。合成引擎未改。已在 Z8 机身上测试。见[像素位移指南](docs/pixelshift.md)。
- 修正 README 中全选示例的 SHA-256；v0.5.3 的 README 列出的是加入重设和载入修改之前的值。

### English

Changes since v0.5.3, limited to the RAW pre-capture and still photo tools groups; the three selections with neither match v0.5.3 apart from the toolkit version on About NFP. The example firmware version is 04.11.

- **Pre-release options and frame rates per photo shooting menu bank.** With Extended menu banks On, the pre-release burst, post-release burst and Continuous L/H frame rates are stored in each photo shooting menu bank (A–D) together with the release mode. In stock firmware these four belong to the Custom settings bank; selecting a photo shooting menu bank also changes them in the selected Custom settings bank, and the last bank selected wins. Tested on a Z8. See [the guide](docs/release-mode-banks.md).
- Reset photo shooting menu sets these four settings of the reset bank to the stock defaults. After loading menu settings from a card, all four banks start from the values in the file.
- **Pixel shift merge moves to the last row of Pixel shift shooting and opens inside the stock menu frame.** Its separate row in the photo shooting menu is gone. The left sidebar stays visible, the title bar has a back icon, which acts as MENU, and the page counter appears only with more than 20 groups. Opening scans the cards first and then draws the list once, to avoid a flash; "Scanning cards..." appears only when a scan takes longer than about a second. While the camera greys out Pixel shift shooting (for example in C15 to C120, or with multiple exposure or HDR overlay on), merge cannot be opened either. The merge engine is unchanged. Tested on a Z8. See [the guide](docs/pixelshift.md#english).
- Corrected the SHA-256 of the full-selection example in the README; v0.5.3's README listed the value from before the Reset and Load changes.

## [v0.5.3](https://github.com/ngtamphuong/NikonFirmwarePatch/releases/tag/v0.5.3) — 释放模式随照片拍摄菜单库切换 / Release mode per photo shooting menu bank

以下为相对 v0.5.2 的变化，只涉及 RAW 预拍组；不含 `raw-precapture` 的 7 种组合除“关于NFP”中的工具版本外与 v0.5.2 相同。本版本合并上游 [PR #67](https://github.com/XinmiaoZhao/NikonFirmwarePatch/pull/67)（[@Born2Ski](https://github.com/Born2Ski)），针对[问题 #41](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/41)第 1 项。示例固件版本为 04.10。

### 新增

- **释放模式随照片拍摄菜单库切换。** “扩展菜单库”开启时，单张、低速／高速连拍、C15、C30、C60、C120 和自拍保存在每个照片拍摄菜单库（A–D）中，选择菜单库时恢复。关闭时行为同原厂，并恢复开启前的释放模式。“管理菜单库 › 复制”一并复制。低速／高速连拍速度和预拍选项仍跟随自定义设定库。没有菜单项和新字符串。PR 作者已在 Z8 上测试菜单库切换、扩展菜单库开／关、复制和关机后保持（固件 03.12.r2，不含下述重设和载入的修改）；本版本的菜单库切换、重设、载入和关机后保持已在另一台 Z8 上测试。见[释放模式随菜单库切换](docs/release-mode-banks.md)。

### 合并时的修改

- 按 v0.5.2 的 `patches/` 目录结构移植。v0.5.2 起所有组合的复制边界都是 0x40BA3000，PR 中修改仅 RAW 组合复制边界的部分不再需要。
- 发布包的源码清单补入 `patches/z8relbank`。
- “重设照片拍摄菜单”现将所重设菜单库的释放模式设为单张（PR 中保持不变）。原厂重设会同时关闭扩展菜单库；若重设前为开启，当前释放模式也变为单张，其他菜单库的释放模式保留。新增第五处钩子 0x410D74B0。
- 从存储卡载入菜单设定后，四个菜单库的释放模式均设为单张（文件不包含释放模式）；若载入前或载入后扩展菜单库为开启，当前释放模式也变为单张。新增第六处钩子 0x410D7434。文件将扩展菜单库从开启变为关闭的情况尚未在机身上测试。
- macOS 和 Windows 构建工具的 RAW 预拍说明加入释放模式随菜单库切换（含限制与指南链接）。
- macOS 构建工具：版本号默认值改为 04.10；此前用旧版本构建过时，不再沿用上次的 04.09。

### 未包含

- [PR #72](https://github.com/XinmiaoZhao/NikonFirmwarePatch/pull/72)（重新调用拍摄功能中的 C15–C120）暂不合并：其 8 个菜单项编号与 RAW 不裁切、N-RAW 4.1K 3:2 和“调整尺寸”冲突；经该功能进入 C 档时不会执行原厂对两项照片拍摄菜单设定的复位；保存的值在原厂固件中会使子页光标越界；且尚未在机身上测试。

### English

Changes since v0.5.2, limited to the RAW pre-capture group; the seven selections without `raw-precapture` match v0.5.2 apart from the toolkit version on About NFP. This release merges upstream [PR #67](https://github.com/XinmiaoZhao/NikonFirmwarePatch/pull/67) by [@Born2Ski](https://github.com/Born2Ski), item 1 of [issue #41](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/41). The example firmware version is 04.10.

**Added**

- Release mode per photo shooting menu bank. With Extended menu banks On, Single frame, Continuous L/H, C15, C30, C60, C120 and self-timer are stored in each photo shooting menu bank (A–D) and restored when it is selected. Off behaves as stock and restores the release mode used before it was turned On. Manage menu banks › Copy copies it too. Continuous L/H frame rates and the pre-release capture options still follow the Custom settings bank. No menu rows or strings. The PR's author tested bank switching, Extended menu banks On/Off, Copy and retention after power-off on a Z8 (firmware 03.12.r2, without the Reset and Load changes below); bank switching, Reset, Load and retention after power-off in this release were tested on another Z8. See [Release mode per photo shooting menu bank](docs/release-mode-banks.md).

**Changed while merging**

- Ported to the v0.5.2 `patches/` layout. Since v0.5.2 every selection copies up to 0x40BA3000, so the PR's RAW-only copy-boundary change is dropped.
- The release source list now includes `patches/z8relbank`.
- Reset photo shooting menu now sets the reset bank's release mode to Single frame (the PR left it unchanged). The stock reset also turns Extended menu banks Off; if it was On, the live release mode becomes Single frame too, and the other banks keep theirs. This adds a fifth hook at 0x410D74B0.
- Loading menu settings from a card now sets all four banks' release modes to Single frame, as the file does not contain them; if Extended menu banks is On before or after the load, the live release mode becomes Single frame too. This adds a sixth hook at 0x410D7434. Loading a file that turns Extended menu banks from On to Off has not been tested on a camera.
- The RAW pre-capture description in the macOS and Windows builders now covers the release mode per bank, with its limits and a guide link.
- macOS builder: the version defaults to 04.10, also for users who built with an earlier release, instead of keeping their last 04.09.

**Not included**

- [PR #72](https://github.com/XinmiaoZhao/NikonFirmwarePatch/pull/72) (C15–C120 in Recall shooting functions) is held back: its eight menu item IDs collide with Uncropped RAW, N-RAW 4.1K 3:2 and Retouch › Resize; entering a C mode through it skips the stock reset of two photo shooting menu settings; stock firmware would put the sub-page cursor out of range for the stored value; and it has not been tested on a camera.

## [v0.5.2](https://github.com/XinmiaoZhao/NikonFirmwarePatch/releases/tag/v0.5.2) — RAW 预拍与照片工具 / RAW pre-capture and still-photo tools

以下为相对 v0.5.1 的变化。[@Born2Ski](https://github.com/Born2Ski) 是 C60 RAW 预拍及以下改进的共同作者。维护者从 [PR #61](https://github.com/XinmiaoZhao/NikonFirmwarePatch/pull/61) 整合了预拍 NEF 的六个子 IFD、机内处理所需的快门模式标记、畸变和暗角校正信息、仅 RAW 连拍分组及对齐写入。

### 新增

- **C60 和 C120 RAW 预拍。** 四档高速画面捕捉都可以选择 RAW、RAW＋JPEG 或 JPEG。C60 固定 DX/L，C120 保留 FX 视角，输出 S（4128×2752）。预拍 1 秒且缓存充足时，两档最多分别保留 60 和 120 张。RAW 可选高效率和高效率★。
- **RAW 不裁切。** 在照片拍摄菜单的“图像区域”中打开后，可按 DX、1:1、4:3、16:9、2.39:1 或 65:24 构图。取景和配套 JPEG／HEIF 保持所选范围，NEF 保留 FX 全幅数据。虚线图标提示当前状态。高速画面捕捉不使用这个开关。
- **机内处理预拍 NEF。** 使用新版拍摄的预拍 NEF 可在机内进行单张 NEF 处理。C120 需同时选择照片工具，处理尺寸固定为 S，不改变普通照片的尺寸偏好。旧文件请在电脑上处理。见 [#27](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/27) 和 [#23](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/23)。
- **关于NFP。** 设定菜单中可查看工具版本、构建时指定的固件版本与后缀、已选功能、署名、许可和项目地址。
- **Windows 构建器。** Windows x64 版提供与 Mac 版相同的四组选择、三语说明和操作演示。两端都使用同一版命令行工具包。

### 改进与修复

- **预拍文件与连拍回放。** 补齐镜头畸变、暗角校正等元数据和 XMP 记录，改善机内处理及软件读取。修复仅 RAW 时连拍组图标需重新插卡才显示的问题。见 [#23](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/23) 和 [#62](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/62)。
- **写卡与错误恢复。** 对齐 NEF 内的预览和 RAW 数据，减少写卡等待。写入失败时仅停止该系列后续的额外 NEF 写入，下一组可重新尝试。新版不再创建或读取 `Z8PRESTP.BIN`。
- **照片回放与润饰。** 修正 4:3、2.39:1 和 65:24 的放大导航、尺寸选项及润饰范围。RAW 不裁切的 NEF 可按 FX 显影和叠加，机内相应换算对焦框。单项 D-Lighting 保留拍摄画幅。
- **SDR HEIF。** 修正 ISO 下限、缩略图 HLG 标志及 NEF 处理中的格式和色彩选择。切换拍摄设置后，独立 D-Lighting 保留 HLG 原片的色彩。选择 SDR HEIF 但只拍 RAW 时，间隔拍摄生成的延时视频也使用匹配的 H.265 10 位格式。

### English

Changes since v0.5.1. [@Born2Ski](https://github.com/Born2Ski) co-authored C60 RAW pre-capture and contributed six SubIFDs and the shutter-mode tag for in-camera NEF processing, distortion and vignetting metadata, RAW-only burst grouping and aligned NEF writes. The maintainer integrated these changes from [PR #61](https://github.com/XinmiaoZhao/NikonFirmwarePatch/pull/61).

**Added**

- C60 and C120 RAW pre-capture. All four speeds offer RAW, RAW+JPEG or JPEG. C60 uses DX/L. C120 keeps the FX field of view at S (4128×2752). One second of history holds up to 60 and 120 frames respectively when the buffer permits. Choose HE or HE★.
- Uncropped RAW under Image area keeps FX data in the NEF while the viewfinder and companion JPEG or HEIF show DX, 1:1, 4:3, 16:9, 2.39:1 or 65:24. Dashed marks identify the setting. High-speed frame capture uses its own areas.
- In-camera single-image NEF processing for newly recorded pre-capture files. For C120, include Still-photo tools. Processing uses S and leaves the size choice for ordinary photos intact. Develop older files on a computer. See [#27](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/27) and [#23](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/23).
- About NFP in Setup shows the toolkit version, chosen firmware identity, installed groups, credits, license and project address.
- A Windows x64 builder with the same feature choices, three languages, animated guides and toolkit as the Mac app.

**Changed and fixed**

- Pre-capture NEFs carry additional distortion and vignetting data and XMP. RAW-only bursts now group in playback immediately. See [#23](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/23) and [#62](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/62).
- Aligned previews and RAW data reduce write overhead. After a failed NEF write, later frames in that burst skip extra NEFs. The next burst can try again. The patch no longer reads or creates `Z8PRESTP.BIN`.
- Corrected zoom navigation, size choices and retouch framing for 4:3, 2.39:1 and 65:24. Uncropped NEFs can be developed and overlaid at FX size, with focus frames mapped to the full image. Standalone D-Lighting retains the shooting area.
- Corrected the SDR HEIF ISO floor, thumbnail HLG badges and NEF processing format and colour choices. Standalone D-Lighting preserves HLG colour across changes to shooting settings. Interval-timer movies use matching 10-bit H.265 when SDR HEIF is selected, including RAW-only shooting.

## [v0.5.1](https://github.com/XinmiaoZhao/NikonFirmwarePatch/releases/tag/v0.5.1) — N-RAW 3:2 修复 / N-RAW 3:2 fixes

2026-11-23 发布。以下变化相对于 v0.5.0，只涉及视频录制组；不含视频录制的 7 种组合与 v0.5.0 逐字节相同。

### 修复

- **4.1K 3:2 待机取景冻结。** 修复[问题 #57](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/57)。N-RAW 3:2 选 4.1K 后，即使不开始录制，取景也可能在约十秒内卡死，开关机无响应，需取出电池；120p 下先变得极慢，重启后可能粉屏。原因是 AF 区域仍按 16:9 换算，算出的对焦矩形超出坐标范围。现在 4.1K 3:2 的 AF 区域按 3:2 换算。
- **4.1K 3:2 录制中触屏对焦卡顿。** 录制中在自动区域 AF 下触屏启动跟踪后，取景严重卡顿，按 REC 也不能恢复；120p 单点触屏会提示录制已终止。录制时的 AF 区域同样改为按 3:2 换算。
- **取景器回放 3:2 短片花屏。** 修复[问题 #34](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/34)。在取景器中播放 N-RAW 3:2 短片时出现绿色和品红色错块，因为每帧比原厂回放缓冲的一格多 240 KiB。缓冲格加大到能放下 1280×848 的 3:2 画面，取景器回放保持满宽；后屏回放和普通 16:9 短片的显示不变。
- **3:2 自动区域 AF 绿框。** N-RAW 3:2 下自动区域 AF 的合焦绿框被拉高，行距也比普通视频大。现在单框高度与普通视频相同，各行按原厂照片模式的网格排列；反挤压倍率照常生效。

### 已知问题

- N-RAW 3:2 下，自动区域 AF 和对象跟踪 AF 可能不会启用画面最上、最下各一行对焦点，见[已知问题](docs/known-issues.md)。

### English

Released 2026-11-23. Changes are relative to v0.5.0 and affect only the video recording group; the seven selections without video recording are byte-identical to v0.5.0.

**Fixed**

- 4.1K 3:2 live view no longer freezes before recording ([issue #57](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/57)). With N-RAW 3:2 at 4.1K, live view could lock up within about ten seconds even without recording, the power switch had no effect and the battery had to be removed; at 120p it first slowed to a crawl and could show a pink screen after a restart. The AF area was still converted as 16:9, so the focus rectangle fell outside its coordinate range. 4.1K 3:2 now converts the AF area as 3:2.
- Touch AF during 4.1K 3:2 recording no longer stalls live view. Starting tracking by touch in auto-area AF could slow live view severely, and REC did not recover it; a single-point touch at 120p could end the recording. Recording now uses the same 3:2 AF conversion.
- Playing an N-RAW 3:2 clip in the viewfinder no longer shows green and magenta blocks ([issue #34](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/34)). Each frame was 240 KiB larger than one slot of the stock playback buffer. The slots now hold a 1280×848 3:2 frame, so viewfinder playback keeps its full width; monitor playback and ordinary 16:9 clips look as before.
- Auto-area AF in-focus boxes in N-RAW 3:2 are no longer stretched or spread out. Each box now has the height of an ordinary video box, and the rows follow the stock photo-mode grid; desqueeze factors still apply.

**Known issue**

- In N-RAW 3:2, auto-area AF and subject-tracking AF may not use the top and bottom rows of focus points; see [known issues](docs/known-issues.md).

## [v0.5.0](https://github.com/XinmiaoZhao/NikonFirmwarePatch/releases/tag/v0.5.0) — 四组补丁重新分组 / Regrouped feature set

2026-11-21 发布。以下变化相对于 v0.4.0。

### 新增

- **N-RAW 4.1K 3:2。** N-RAW 3:2 改为独立的视频文件类型“N-RAW 12位 3:2(NEV)”，带专用的 10 项画面尺寸列表和取景画幅标志。除原有 8.3K 30／25／24p 外，新增 4.1K（4128×2752）120／100／60／50／30／25／24p；4.1K 30／25／24p 由 8280×5520 全幅读出按 2:1 过采样。列表中的 `[FX 3:2]` 改为 `[FX]`。
- **SDR HEIF。** “色调模式”的 SDR 行可选 JPEG 或 HEIF，普通照片无需切换 HLG 即可保存 10 位 `.HIF`；照片菜单显示 SDR-J／SDR-H。颜色与同场 JPEG 一致，sRGB 与 Adobe RGB 均可用。
- **照片裁切比例。** “选择图像区域”新增 4:3、2.39:1 和 65:24（XPan），取景、JPEG／HEIF 与 NEF 均按比例裁切，L／M／S 各有对应尺寸。照片拍摄菜单、i 菜单和指定的 Fn 键（按住并转动拨盘）都可选择七种画幅。
- **Mac app。** 新增图形界面的 Z8 补丁构建器（Apple 芯片，macOS 14 或更高），内置同一版工具包，按顺序完成输入检查、构建、独立核验和读回校验，界面有简体中文、繁體中文和英文。见 [Mac app 说明](docs/macos-app.md)。

### 修改与修复

- **分组。** 构建选项改为 `video-recording`、`log-colour`、`still-photo-tools`、`raw-precapture`。原 `framing` 与 `video-quality` 合并为视频录制；原 `photo-tools` 拆为照片工具和 RAW 预拍，只装预拍时不再附带像素位移合成。v0.4.0 的组名会被拒绝。
- **像素位移页面。** 改用原厂菜单的按键、可点按底栏（MENU 取消／OK 确定）和字形宽度；左键与 MENU 一样返回，确认页取消回到列表，有损压缩的组提示“仅支持无损压缩”。合成引擎不变。
- **ProRes 文件类型帮助。** 装入视频录制组后，文件类型帮助页里的 ProRes 422 说明不再写 HQ，与菜单中的 ProRes 行一致。
- **高速画面捕捉的照片格式。** 在 C15、C30、C60、C120 中，压缩照片临时使用 JPEG，HEIF 禁用；C15/C30 中无损压缩选项禁用，保存的无损按高效率★记录。回到普通释放模式即恢复当前菜单库的偏好。
- **Adobe RGB JPEG。** 安装照片工具后，Adobe RGB 的 SDR JPEG 嵌入 Nikon Adobe RGB ICC，macOS 预览、小米相册等软件因此按 Adobe RGB 显示。
- **分发。** 工具包只收构建与核验所需的文件和文字说明，带十九份与源码匹配的编译单元。截图、色彩报告与数据和 macOS app 源码只留在仓库中。

### English

Released 2026-11-21. Changes are relative to v0.4.0.

**Added**

- N-RAW 3:2 is now its own movie file type, N-RAW 12-bit 3:2 (NEV), with a ten-entry frame size list and a separate live-view framing mark. Besides 8.3K 30/25/24p it adds 4.1K (4128×2752) at 120/100/60/50/30/25/24p; 4.1K 30/25/24p is oversampled 2:1 from the full 8280×5520 readout. `[FX 3:2]` in the list becomes `[FX]`.
- The SDR row of Tone mode chooses JPEG or HEIF, so ordinary photos can be saved as 10-bit `.HIF` without HLG; the photo menu shows SDR-J or SDR-H. Colours match a same-scene JPEG in sRGB and Adobe RGB.
- Choose image area adds 4:3, 2.39:1 and 65:24 (XPan). Live view, JPEG/HEIF and NEF are cropped, with matching L/M/S sizes. The photo shooting menu, the i menu and an assigned Fn button (hold and turn the dial) all offer the seven areas.
- Z8 Patch Builder, a Mac app for Apple silicon and macOS 14 or later, bundles the same toolkit and runs the input check, build, independent verification and read-back in one pass, in Simplified Chinese, Traditional Chinese and English. See the [Mac app guide](docs/macos-app.md).

**Changed and fixed**

- Build options are now `video-recording`, `log-colour`, `still-photo-tools` and `raw-precapture`. `framing` and `video-quality` merge into video recording; `photo-tools` splits into the still-photo tools and RAW pre-capture, so pre-capture alone no longer brings pixel-shift merge. v0.4.0 group names are rejected.
- The pixel-shift page uses the stock menu keys, a tappable footer (MENU Cancel / OK) and stock glyph widths. The left key goes back like MENU, Cancel on the confirmation page returns to the list, and lossy groups show "Use lossless". The merge engine is unchanged.
- With video recording installed, the file type help describes ProRes 422 without HQ, matching the ProRes row in the menu.
- In C15, C30, C60 and C120, compressed photos use JPEG and HEIF is disabled; C15/C30 disable the lossless option and record a saved lossless setting as HE★. An ordinary release mode restores the active bank’s preferences.
- With the still-photo tools installed, Adobe RGB SDR JPEGs embed the Nikon Adobe RGB ICC profile, so apps such as macOS Preview and the Xiaomi gallery display them as Adobe RGB.
- The toolkit now carries only the files that build and verify firmware, plus the text guides, with nineteen matching compiled units. Screenshots, the colour report and its data and the macOS app source stay in the repository.

## [v0.4.0](https://github.com/XinmiaoZhao/NikonFirmwarePatch/releases/tag/v0.4.0) — 四组补丁 / Four feature groups

2026-11-10 发布。以下变化相对于上一公开功能系列 v0.3.0／v0.3.0-r1。v0.4.0 的源码、九份预编译补丁单元和固件补丁与预发布版 v0.4.0-rc.2 相同，只更新版本标注和下载链接；RC2 补全了 README 使用说明、致谢和模拟器截图，固件补丁与 RC1 相同。

### 新增

- **构建选项。** 可独立选择画幅、视频品质、Log 色彩和照片工具，或从原厂 C 3.11 一次构建任意非空组合，共 15 种。分别使用 `framing`、`video-quality`、`log-colour`、`photo-tools`；原来的四个 CLI 名称仅适用于对应旧工具包。
- **反挤压监看。** 画幅组新增关闭及 1.25× 至 2.00× 共七种校正倍率；按视频菜单库保存，用于取景、放大导航和回放，录像保留原始像素比例。开放门和 N-RAW 四档画质仍归同一组。
- **H.265 码率。** 视频品质组提供原厂标称码率的 100%、60%、45%、30%、20%，菜单可显示当前模式的目标 Mbps。100% 使用星标。ProRes 的 HQ／422／LT／Proxy 继续按菜单库保存，新增 HQ 星标。
- **Log 录像与监看。** 视频菜单可选 N-Log／BT.2020、S-Log3／S-Gamut3.Cine、Log3G10／REDWideGamutRGB。两种新增 Log 使用实拍标定的线性矩阵与色度补偿，具有对应的图标、片段名称和显示辅助。
- **DX RAW 预拍。** 照片工具扩展 C15/C30 的 DX 输出，保留完整 DX 预览，并按所选画质写出 RAW 或 RAW+JPEG。FX 和 DX 的无损选项在预拍时回退为 HE★。
- **后期与复核。** 增加中英文色彩报告、实拍／模拟色差图、两套机内监看表的来源、Resolve／Final Cut Pro 输入设置，以及供后期使用的 65³ F LUT。

### 修改与修复

- **像素位移组识别。** 修复[问题 #17](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/17)。扫描器按文件类型、卡槽、文件夹和起始编号分别读取组身份；过去从 0001、2049 等之外的编号起拍时，完整组可能在列表中消失。现在无需重置文件编号，同一文件夹连续多组、跨 DSC_9999 边界和副卡组也可识别。常规完整性、曝光及位移检查仍然生效。
- **N-RAW 代理回放。** 详情页名称与显示辅助根据片段自己的 Log 名称选择。机身实测覆盖旧录与新录素材；回取景时恢复录像菜单选择。保留 RAW 本体的原厂色调分类，便于后期按 RAW 解码。
- **显示几何。** 反挤压状态下同步调整 AF 框、亮起的 AF 点与触控映射。影片回放按当前反挤压倍率显示。
- **视频菜单与编码。** ProRes 和 H.265 的星标按格式分流；离开 H.265 模式时，码率行显示百分比。调整 H.265 保护计时，避免部分 4K50/60 模式选 60% 后意外变成全帧内编码。
- **组合与分发。** 四组共享菜单布局、语言资源及菜单库字段复制。完整 toolkit 提供九份与源码匹配的编译单元。Windows CI 使用经哈希验证的发行 ZIP 构建固件，并将全选输出与提供的参考哈希比较。

### English

Released 2026-11-10. Changes are relative to the previous public series, v0.3.0/v0.3.0-r1. The source, nine compiled patch units and firmware patches of v0.4.0 match pre-release v0.4.0-rc.2; only version labels and download links changed.

**Added**

- Choose any of four build groups from stock Z8 C 3.11. The CLI supports all 15 nonempty combinations and has an interactive selection mode.
- Framing adds seven anamorphic desqueeze factors (1.25× through 2.00×) plus Off. The factor follows the movie bank in live view and is selectable for playback. Open gate and the four N-RAW quality tiers stay together.
- Video quality adds five H.265 bitrate targets (100/60/45/30/20%) and a displayed target in Mbps. The highest H.265 setting and ProRes HQ have format-specific stars.
- Select N-Log, S-Log3 or Log3G10 in the recording menu. Both new Log modes have calibrated recording matrices, chroma compensation, clip labels, icons and dedicated monitoring transforms.
- C15/C30 RAW pre-capture supports DX geometry and previews as well as FX. Lossless selection produces HE★ in pre-capture.
- The bilingual colour report, measurements, control simulations, grading instructions and optional 65³ F LUT document the capture-to-post workflow.

**Changed and fixed**

- Pixel-shift group discovery now checks the fields in the burst-start word individually. Complete groups can start at any file number, share a folder, roll over DSC_9999 or reside on the secondary card. This fixes the empty-list symptom in [issue #17](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/17).
- N-RAW proxy playback selects the label and assist transform from the clip’s own Log name. The tester confirmed both on existing and new recordings. Returning to live view restores the recording selection.
- Desqueeze adjusts lit AF points, AF overlays and touch mapping. ProRes and H.265 share icon resources while keeping format-specific indicators and independent saved settings.
- The H.265 row shows a percentage outside H.265 mode. A protection-timer correction prevents an unintended all-intra pattern in certain 4K50/60 modes at the 60% setting.
- The toolkit bundles nine reviewed compiled units. Windows CI downloads and verifies the release ZIP before building and checking the reference full-selection firmware. RC2 restores the bilingual setup and recovery guidance, contributor credits and emulator gallery; its firmware patches match RC1.

## [v0.3.0-r1](https://github.com/XinmiaoZhao/NikonFirmwarePatch/releases/tag/v0.3.0-r1) — 2026-10-29

- v0.3.0 的第一次主机工具修订，修复 [issue #12](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/12)：Windows 的反斜杠路径被误判为源码不匹配。
- 源码身份键统一为 `/`；仍逐字节校验源码与预编译补丁，不改变哈希要求。
- 加入 Windows／POSIX 路径回归、缺失与损坏文件负控，以及 Windows 默认预编译构建检查。
- 四份补丁机器码、15 种组合配方、原厂 C 3.11 输入要求及机内功能均与 v0.3.0 相同。原 v0.3.0 标签与附件保持不变。

English: first host-tool revision of v0.3.0. Fixes Windows source-path comparison by using forward-slash manifest keys, while preserving exact byte/hash checks. Adds cross-platform path regression, integrity negative controls and Windows prebuilt CLI checks. Firmware code, all 15 recipes and the required C 3.11 input are unchanged; the original v0.3.0 tag and assets are retained.

## [v0.3.0](https://github.com/XinmiaoZhao/NikonFirmwarePatch/releases/tag/v0.3.0) — 2026-10-29

- 新增机内像素位移组浏览、选择与 NEFX 合成，支持 4／8／16／32 张无损 NEF 组。
- 新增 FX 3:2 N-RAW 开放门，支持 8.3K 30／25／24p。
- 新增 N-RAW Fine／Basic，形成 High／Fine／Normal／Basic 四档，并提供相应菜单、文件标识与剩余录制时间估算。
- 四个功能选项可独立选择，共 15 种非空组合；ProRes 可与“开放门＋N-RAW”分别构建。
- 改进 RAW 预拍剩余张数：计入 NEF，并随 RAW 压缩、JPEG 档位及 ★ 设置刷新。
- 改进 RAW 预拍的登记拒绝处理：只尝试 JPEG 回退，不再绕过数据库直接写 NEF；后续帧可继续尝试正常 NEF 写入。停止文件机制仍保留。

English: adds in-camera pixel-shift merging, FX 3:2 N-RAW at 8.3K 30/25/24p, four N-RAW quality tiers, and independent selection of four features. Improves pre-capture remaining counts and database-refusal handling; the stop-file mechanism remains in use.

## [v0.2.0](https://github.com/XinmiaoZhao/NikonFirmwarePatch/releases/tag/v0.2.0)

- RAW 连拍／预拍新增 HE★，可在机内“RAW 记录”选择 HE／HE★。
- 移除对 `Z8PRE.CFG` 的依赖，直接使用机内设置；旧配置文件不再读取。
- QUAL／f2、i 菜单和取景画质标识使用普通“画质”设置。
- 完善双卡备份及 RAW／JPEG 分卡规则，每帧使用提交时的主卡槽和副卡槽设置。
- 保留 ProRes 四档与菜单库分别保存功能。

English: adds HE★ RAW capture, removes the CFG dependency, aligns quality controls/displays with the ordinary menu, and extends dual-card routing using the settings stored when each frame is submitted.

## [v0.1.0](https://github.com/XinmiaoZhao/NikonFirmwarePatch/releases/tag/v0.1.0)

- 首次公开面向官方 Nikon Z8 C 3.11 的补丁构建工具。
- 提供 ProRes HQ／Standard／LT／Proxy，支持按拍摄菜单库分别保存。
- 提供 C15／C30 HE RAW 连拍与预拍，使用普通画质菜单选择 RAW／RAW+JPEG／JPEG；NEF 带整幅预览并支持机内回放。
- ProRes 与 RAW 预拍可单独或组合构建。
- 提供源码、预编译补丁工具包和独立固件核验工具。

English: first public release for official Z8 C 3.11, with four ProRes grades, per-bank settings, C15/C30 HE RAW/pre-capture, selectable feature combinations, precompiled patch distribution and independent output verification.
