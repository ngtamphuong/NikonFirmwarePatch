# 拍摄对象侦测与 AF / Subject detection and AF

[简体中文](#简体中文) · [English](#english)

## 简体中文

v0.5.7 增加的可选项，与四组功能分开选择。在应用中，侦测模型和 AF 选项默认全部开启。全部关闭时，侦测模型和 AF 逻辑与原厂相同。这些选项已在一台 Z8 上试用：侦测框可小到只框住对象的眼睛，单点 AF 的侦测工作正常；鸟类的情况见[下文](#鸟类)。

### 替换侦测模型

每个对象单独选择，未选择的对象使用原厂模型。照片和视频使用同一组替换模型。

| 对象 | `--subject-models` | 文件 |
|---|---|---|
| 人物 | `people` | `PCNNP700.BIN` |
| 动物 | `animals` | `PCNNP740.BIN`、`QDATA_ANI_V2.BIN` |
| 鸟类 | `birds` | `BIRDFIND.BIN` |
| 交通工具 | `vehicles` | `PCNNP750_CAL.BIN`、`QDATA_VEH_V2.BIN` |
| 飞机 | `airplanes` | `PCNNP754.BIN` |

两个 QDATA 文件是相机在照片模式下 AF 工作时使用的动物和交通工具模型。它们与原厂模型长度相同，直接写入固件，不需要放在存储卡上。

### AF 选项

- `single-point`（单点 AF 的拍摄对象侦测）：原厂只在广域、3D 跟踪、对象跟踪和自动区域 AF 中侦测拍摄对象。此选项为单点 AF 增加侦测（照片和视频）：用方框标出对象，同时保持显示对焦点。来自 South-Bridge 的 v36-lite，但去掉了它的菜单页；将相机的“拍摄对象侦测”设为“关闭”即可停用。其他 AF 区域模式与原厂相同；动态区域 AF（S、M、L）不侦测对象。
- `tracking`（更稳定的对象跟踪）：z8-extended 的跟踪调整，旨在：
  - 对象短暂被遮挡或出现其他对象时，仍保持同一对象；
  - 减少在眼部、头部和身体之间来回切换；
  - 用相位差深度信息避开背景和前方遮挡物；
  - 对动物、鸟类和交通工具，把 AF 目标收紧到对象本身。

  它跟随相机的“拍摄对象侦测”设定；“自动”使用不偏向某类对象的通用参数，“关闭”使用原厂跟踪。设为“鸟类”且使用自动区域 AF 时，由下文的规则决定跟随哪只鸟；其他 AF 区域使用与“动物”相同的参数。

  它与自定义设定 a3“锁定跟踪”不冲突：跟踪调整决定跟随哪个对象和部位，a3 仍决定对焦距离突然变化时相机多快作出反应。跟踪调整不读取也不更改 a3。两者都会在物体从前方经过时延迟反应，因此 a3 设得较高时，有意切换对象可能显得较慢。

### 鸟类

v0.5.16 起，鸟类模型改为 `BIRDFIND.BIN`（此前为 `PCNNP744_V4.BIN`）。它写入固件，取代原厂的鸟类模型，照片和视频均使用。在一台 Z8 上配合 600 mm 镜头试用时，它能找到很小、很远或部分被遮挡的麻雀；此前的 V4 模型在同类场景中几乎找不到。

选用“更稳定的对象跟踪”，并使用“鸟类”和自动区域 AF 时：

- 从相机自己选择的鸟开始；
- 只有当另一个侦测结果相对当前对象**移动**，并且明显更像鸟，或当前对象已经找不到时，对焦框才会转过去。灯具、屋檐等静止物体即使被误认为鸟，也不会抢走对焦框；
- 此规则不会自行取消对焦框。

停在枝头或栏杆上的鸟已在一台 Z8 上测试可用。**起飞和飞行中的跟踪尚未在相机上确认**：目前只用此前拍摄的照片在电脑上模拟过。被大部分遮挡的鸟仍可能找不到；如果对焦框起初就在灯具上，它不会转到旁边静止的鸟，请重新启动对焦或移动画面。

`BIRDFIND` 也曾是 Bird AF Boost（v0.5.9 和 v0.5.10 的实验选项）的一部分，该选项**已在 v0.5.11 中移除**，因为测试中相机曾在连拍时停止响应。v0.5.16 只使用这个模型文件，不包含 Bird AF Boost 的代码和第二个模型。请勿再使用那两版中的这一选项。

### 随附文件

所需文件随工具和应用提供，位于 [resources/models](../resources/models/README.md)，未经修改；工具核对每个文件的 SHA-256。

- 七个模型：[YCX81/expeed7-models](https://github.com/YCX81/expeed7-models)，采用 CC BY-NC-SA 4.0，并对商业摄影和视频制作作例外许可。不得出售，也不得放入收费固件、产品或服务。
- 单点 AF 数据：[South-Bridge/z8-single-point-subject-detection](https://github.com/South-Bridge/z8-single-point-subject-detection)，GPL-3.0。上游说明其中部分文件含有源自尼康固件的短片段。

```sh
python patch.py Z_8_0311.bin --features video-recording log-colour still-photo-tools raw-precapture \
  --subject-models people animals birds vehicles airplanes --af-options single-point tracking \
  --version 05.16 --tag p0 --output build/af
```

## English

These options are new in v0.5.7 and are chosen separately from the four feature groups. In the apps, all the models and AF options start on. With everything off, the detection models and the AF logic are Nikon's. They have been tried on one Z8: the detection box can be as small as a subject's eye, and detection in Single-point AF works well. For birds, see [below](#birds).

### Replacement detection models

Each subject is chosen on its own. A subject that is not chosen keeps Nikon's model. Photo and video use the same replacements.

| Subject | `--subject-models` | Files |
|---|---|---|
| People | `people` | `PCNNP700.BIN` |
| Animals | `animals` | `PCNNP740.BIN`, `QDATA_ANI_V2.BIN` |
| Birds | `birds` | `BIRDFIND.BIN` |
| Vehicles | `vehicles` | `PCNNP750_CAL.BIN`, `QDATA_VEH_V2.BIN` |
| Airplanes | `airplanes` | `PCNNP754.BIN` |

The two QDATA files are the animal and vehicle networks the camera uses in photo mode while AF is active. They have the same length as Nikon's and are written into the firmware, so they are not needed on a memory card.

### AF options

- `single-point` (Subject detection in Single-point AF): Nikon detects subjects only in Wide-area, 3D-tracking, Subject-tracking and Auto-area AF. This option adds Single-point AF, for photo and video: a box marks the subject while your focus point stays visible. This is South-Bridge's v36-lite without its menu pages; setting the camera's Subject detection to Off turns it off. The other AF-area modes work as in Nikon's firmware; Dynamic-area AF (S, M, L) detects no subjects.
- `tracking` (Steadier subject tracking): the tracking adjustments of z8-extended. They are designed to:
  - keep the same subject when it is briefly hidden or another one appears;
  - switch less between eye, head and body;
  - use phase-detection depth to avoid the background and objects in front;
  - fit the AF target more tightly to animals, birds and vehicles.

  They follow the camera's Subject detection setting. Auto uses general settings that favour no kind of subject; Off uses Nikon's tracking. With Birds in Auto-area AF, the rule below decides which bird to follow; the other AF-area modes use the same settings as Animals.

  They do not conflict with Custom Setting a3, Focus tracking with lock-on. They decide which subject and part to follow; a3 still decides how quickly the camera reacts when the focus distance suddenly changes. They neither read nor change a3. Both delay a reaction to something passing in front, so with a high a3 setting a deliberate change of subject may feel slower.

### Birds

Since v0.5.16 the Birds model is `BIRDFIND.BIN` (before: `PCNNP744_V4.BIN`). It is written into the firmware in place of Nikon's Birds model and is used for photo and video. On one Z8 with a 600 mm lens it found very small, distant and partly hidden sparrows; the earlier V4 model found almost none in similar scenes.

With Steadier subject tracking, Birds and Auto-area AF:

- the camera starts with the bird it chooses itself;
- the focus box moves to another detection only when that one **moves** relative to the subject, and is clearly more like a bird or the subject can no longer be found. Lamps, roof ends and other still objects that are mistaken for a bird do not take the box away;
- the rule never removes the focus box by itself.

Sitting birds work on one Z8. **Following a bird at take-off and in flight has not been confirmed on a camera yet**; it was only simulated on a computer with photos taken earlier. A bird that is mostly hidden may still not be found. If the box starts on a lamp, it does not move to a bird sitting still next to it: start focusing again or reframe.

`BIRDFIND` was also part of Bird AF Boost, an experimental option of v0.5.9 and v0.5.10 that **was removed in v0.5.11** because the camera stopped responding during bursts in tests. v0.5.16 uses only this model file, without the code or the second model of Bird AF Boost. Do not use the option in those two versions any more.

### Included files

The files come with the tool and the apps, unmodified, in [resources/models](../resources/models/README.md). The tool checks the SHA-256 of each one.

- The seven models: [YCX81/expeed7-models](https://github.com/YCX81/expeed7-models), licensed CC BY-NC-SA 4.0 with an exception for commercial photography and video production. They may not be sold or included in paid firmware, products or services.
- The single-point AF data: [South-Bridge/z8-single-point-subject-detection](https://github.com/South-Bridge/z8-single-point-subject-detection), GPL-3.0. Upstream states that some of these files contain short sequences derived from Nikon firmware.

The command above shows a build with every option.
