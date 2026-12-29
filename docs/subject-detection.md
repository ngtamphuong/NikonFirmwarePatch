# 拍摄对象侦测与 AF / Subject detection and AF

[简体中文](#简体中文) · [English](#english)

## 简体中文

v0.5.7 增加的可选项，与四组功能分开选择。在应用中，除 Bird AF Boost（v0.5.9 新增的实验选项，默认关闭）外，侦测模型和 AF 选项默认全部开启。全部关闭时，侦测模型和 AF 逻辑与原厂相同。这些选项已在一台 Z8 上试用：侦测框可小到只框住对象的眼睛，单点 AF 的侦测工作正常；鸟类的效果不如人物。

### 替换侦测模型

每个对象单独选择，未选择的对象使用原厂模型。照片和视频使用同一组替换模型。

| 对象 | `--subject-models` | 文件 |
|---|---|---|
| 人物 | `people` | `PCNNP700.BIN` |
| 动物 | `animals` | `PCNNP740.BIN`、`QDATA_ANI_V2.BIN` |
| 鸟类 | `birds` | `PCNNP744_V4.BIN` |
| 交通工具 | `vehicles` | `PCNNP750_CAL.BIN`、`QDATA_VEH_V2.BIN` |
| 飞机 | `airplanes` | `PCNNP754.BIN` |

两个 QDATA 文件是相机在照片模式下 AF 工作时使用的动物和交通工具模型。它们与原厂模型长度相同，直接写入固件，不需要放在存储卡上。

### AF 选项

- `single-point`（单点 AF 的拍摄对象侦测）：原厂只在广域、3D 跟踪、对象跟踪和自动区域 AF 中侦测拍摄对象。此选项为单点 AF 增加侦测（照片和视频）：用方框标出对象，同时保持显示对焦点。来自 South-Bridge 的 v36-lite，但去掉了它的菜单页；将相机的“拍摄对象侦测”设为“关闭”即可停用。其他 AF 区域模式与原厂相同；动态区域 AF（S、M、L）不侦测对象。
- `tracking`（更稳定的对象跟踪）：z8-extended 的跟踪调整，旨在：
  - 对象短暂被遮挡或出现其他对象时，仍保持同一对象；
  - 减少在眼部、头部和身体之间来回切换；
  - 用相位差深度信息避开背景和前方遮挡物；
  - 对动物和交通工具，把 AF 目标收紧到对象本身。

  它跟随相机的“拍摄对象侦测”设定；“自动”使用不偏向某类对象的通用参数，“鸟类”和“关闭”使用原厂跟踪。

  它与自定义设定 a3“锁定跟踪”不冲突：跟踪调整决定跟随哪个对象和部位，a3 仍决定对焦距离突然变化时相机多快作出反应。跟踪调整不读取也不更改 a3。两者都会在物体从前方经过时延迟反应，因此 a3 设得较高时，有意切换对象可能显得较慢。

### Bird AF Boost（实验，默认关闭）

`bird-boost` 是 z8-extended 的鸟类对焦模块，v0.5.9 起可选。**已在一台 Z8 上试用：相机启动正常，各类对象均可正常拍摄，鸟类侦测效果很好。**它与鸟类模型 `birds`（V4）二选一：在应用中开启一个会关闭另一个，命令行同时选择两者会报错。

- 两个专用模型都写入固件，不需要存储卡：`BIRDFIND.BIN` 在整个画面中寻找鸟类，取代原厂鸟类模型；`BIRDEXAM.BIN` 放大查看候选对象，判断是否为鸟类，并定位头部和眼部。
- 找到鸟类后，由模块自己的逻辑决定跟随哪只鸟、对焦框的位置和镜头的目标位置，以及何时显示合焦。
- 生效条件：照片模式，“拍摄对象侦测”设为“鸟类”，AF 区域为广域（S、L、C1、C2）、3D 跟踪、对象跟踪或自动区域。其他对象、单点 AF 和视频不使用这套逻辑；动态区域 AF 不侦测任何对象。
- 模型是按“鸟类”设定替换的，所以在视频和单点 AF（需选择 `single-point`）中，“鸟类”会使用 `BIRDFIND` 配合原厂逻辑；没有与 V4 模型对比过。拍摄视频中的鸟类时，请将“拍摄对象侦测”设为“鸟类”；在一台 Z8 上，设为“自动”时视频中的鸟类侦测较弱。
- 第二加速器没有响应、画面中断或模型校验失败时，模块停用并交还原厂逻辑。
- 所有影像区域均可使用（v0.5.10 起）。v0.5.9 始终按 3:2 画面计算；在 65:24 和 2.39:1 下，对焦框会偏低，相机可能停止响应，直到取出电池。请勿在 v0.5.9 中这样使用。新版已在一台 Z8 上试用可用。
- 与 `tracking` 同时选择时，鸟类由 Bird AF Boost 处理，其他对象由跟踪调整处理。

没有做过与原厂或 V4 模型的对比测量；长时间连拍、待机唤醒和反复开关机未发现问题；耗电没有专门测试。上游也称该模块为测试版。出现异常时，把“拍摄对象侦测”改为其他设定，或刷回不含此选项的固件。

### 随附文件

所需文件随工具和应用提供，位于 [resources/models](../resources/models/README.md)，未经修改；工具核对每个文件的 SHA-256。

- 九个模型（含 Bird AF Boost 的两个）：[YCX81/expeed7-models](https://github.com/YCX81/expeed7-models)，采用 CC BY-NC-SA 4.0，并对商业摄影和视频制作作例外许可。不得出售，也不得放入收费固件、产品或服务。
- 单点 AF 数据：[South-Bridge/z8-single-point-subject-detection](https://github.com/South-Bridge/z8-single-point-subject-detection)，GPL-3.0。上游说明其中部分文件含有源自尼康固件的短片段。

```sh
python patch.py Z_8_0311.bin --features video-recording log-colour still-photo-tools raw-precapture \
  --subject-models people animals birds vehicles airplanes --af-options single-point tracking \
  --version 05.10 --tag p0 --output build/af

# 用 Bird AF Boost 代替鸟类模型 / Bird AF Boost instead of the Birds model
python patch.py Z_8_0311.bin --features video-recording log-colour still-photo-tools raw-precapture \
  --subject-models people animals vehicles airplanes --af-options single-point tracking bird-boost \
  --version 05.10 --tag p0 --output build/bird
```

## English

These options are new in v0.5.7 and are chosen separately from the four feature groups. In the apps, all the models and AF options start on, except Bird AF Boost, an experimental option added in v0.5.9. With everything off, the detection models and the AF logic are Nikon's. They have been tried on one Z8: the detection box can be as small as a subject's eye, and detection in Single-point AF works well. Birds do not work as well as people.

### Replacement detection models

Each subject is chosen on its own. A subject that is not chosen keeps Nikon's model. Photo and video use the same replacements.

| Subject | `--subject-models` | Files |
|---|---|---|
| People | `people` | `PCNNP700.BIN` |
| Animals | `animals` | `PCNNP740.BIN`, `QDATA_ANI_V2.BIN` |
| Birds | `birds` | `PCNNP744_V4.BIN` |
| Vehicles | `vehicles` | `PCNNP750_CAL.BIN`, `QDATA_VEH_V2.BIN` |
| Airplanes | `airplanes` | `PCNNP754.BIN` |

The two QDATA files are the animal and vehicle networks the camera uses in photo mode while AF is active. They have the same length as Nikon's and are written into the firmware, so they are not needed on a memory card.

### AF options

- `single-point` (Subject detection in Single-point AF): Nikon detects subjects only in Wide-area, 3D-tracking, Subject-tracking and Auto-area AF. This option adds Single-point AF, for photo and video: a box marks the subject while your focus point stays visible. This is South-Bridge's v36-lite without its menu pages; setting the camera's Subject detection to Off turns it off. The other AF-area modes work as in Nikon's firmware; Dynamic-area AF (S, M, L) detects no subjects.
- `tracking` (Steadier subject tracking): the tracking adjustments of z8-extended. They are designed to:
  - keep the same subject when it is briefly hidden or another one appears;
  - switch less between eye, head and body;
  - use phase-detection depth to avoid the background and objects in front;
  - fit the AF target more tightly to animals and vehicles.

  They follow the camera's Subject detection setting. Auto uses general settings that favour no kind of subject; Birds and Off use Nikon's tracking.

  They do not conflict with Custom Setting a3, Focus tracking with lock-on. They decide which subject and part to follow; a3 still decides how quickly the camera reacts when the focus distance suddenly changes. They neither read nor change a3. Both delay a reaction to something passing in front, so with a high a3 setting a deliberate change of subject may feel slower.

### Bird AF Boost (experimental, off by default)

`bird-boost` is the bird-focusing module of z8-extended, available since v0.5.9. **It has been tried on one Z8: the camera starts and shoots normally with every kind of subject, and bird detection works very well.** It excludes the Birds model `birds` (V4): in the apps, turning one on turns the other off, and the command line refuses both together.

- Both of its models are written into the firmware, so no memory card is needed. `BIRDFIND.BIN` looks for birds in the whole picture and takes the place of Nikon's bird model. `BIRDEXAM.BIN` looks closely at a candidate, decides whether it is a bird, and finds its head and eye.
- Once it has a bird, the module's own logic decides which bird to follow, where the frame goes, where the lens is sent and when focus is confirmed.
- It works in photo mode with Subject detection set to Birds, in Wide-area (S, L, C1, C2), 3D-tracking, Subject-tracking and Auto-area AF. Other subjects, Single-point AF and video do not use this logic. Dynamic-area AF has no subject detection at all.
- The model is replaced for the Birds setting as a whole. In video and in Single-point AF (with `single-point` selected), Birds therefore uses `BIRDFIND` with Nikon's logic; it has not been compared with the V4 model. To film birds, set Subject detection to Birds: on one Z8, bird detection in video was weaker with Auto.
- If the second accelerator does not answer, pictures stop coming or the model fails its check, the module steps aside and Nikon's logic takes over.
- It works with every image area (since v0.5.10). v0.5.9 always assumed a 3:2 picture: with 65:24 or 2.39:1, the frame sat too low and the camera could stop responding until the battery was removed. Do not use v0.5.9 that way. The new version has been tried on one Z8 and works.
- Together with `tracking`, Bird AF Boost handles birds and the tracking adjustments handle the other subjects.

No measured comparison with Nikon's firmware or the V4 model has been made, and battery use has not been tested specifically. Long bursts, waking from standby and repeated power cycles showed no problems. Upstream also calls the module a beta. If something goes wrong, set Subject detection to something else, or install a firmware without this option.

### Included files

The files come with the tool and the apps, unmodified, in [resources/models](../resources/models/README.md). The tool checks the SHA-256 of each one.

- The nine models, including the two of Bird AF Boost: [YCX81/expeed7-models](https://github.com/YCX81/expeed7-models), licensed CC BY-NC-SA 4.0 with an exception for commercial photography and video production. They may not be sold or included in paid firmware, products or services.
- The single-point AF data: [South-Bridge/z8-single-point-subject-detection](https://github.com/South-Bridge/z8-single-point-subject-detection), GPL-3.0. Upstream states that some of these files contain short sequences derived from Nikon firmware.

The first command above builds every option except Bird AF Boost; the second uses Bird AF Boost instead of the Birds model.
