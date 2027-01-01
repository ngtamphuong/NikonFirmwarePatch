# 焦点偏移拍摄的取景画面 / Picture during focus shift shooting

[简体中文](#简体中文) · [English](#english)

## 简体中文

### 功能

原厂固件在焦点偏移拍摄期间关闭显示屏和电子取景器，直到全部拍完。选择 `--features still-photo-tools` 后，从开始到最后一张都显示取景画面，便于查看主体、光线和对焦位置。没有新的菜单项，也不需要设定。

- 适用于任何间隔，包括 0 秒。
- 拍摄时刻、对焦步距和张数不变。
- **峰值对焦在拍摄期间也有效。** 将自定义设定 a13“峰值对焦”设为开启，清晰的边缘会显示为彩色，并随每一张移动，可看到当前对焦平面的位置。原厂固件只在手动对焦时（或在自动对焦中转动对焦环时）显示峰值。颜色和灵敏度使用 a13 的设定，不会记录到照片中。平时的自动对焦拍摄与原厂相同。
- **_i_ 菜单的“峰值对焦”项目显示 a13 的设定**（v0.5.15 起，照片和视频）。原厂显示的是“当前是否正在显示峰值”，因此在自动对焦时，即使 a13 已开启也显示 OFF。在自动对焦中，ON 表示设定已开启，平时画面上仍没有峰值。

### 已知问题

- 已在一台 Z8 上测试可用：整组拍摄期间屏幕保持显示，峰值随每一张移动。并非每种间隔都测试过；间隔很短时，画面可能停顿或闪烁。
- _i_ 菜单项目的更改已在一台 Z8 上测试可用。
- 峰值标出对比度高的边缘，平滑的表面可能没有颜色。
- 画面显示期间比黑屏时耗电。
- 拍摄较近的主体时，显示屏的光可能照到主体。需要时请合上显示屏或调低亮度。
- 同时使用像素变化拍摄时，仍与原厂相同，屏幕为黑色。

## English

### Overview

During focus shift shooting, Nikon's firmware turns the monitor and viewfinder off until every shot has been taken. With `--features still-photo-tools`, the picture stays on from the start to the last shot, so you can watch the subject, the light and the focus. There is no new menu item and nothing to set.

- It applies to every interval, including 0 seconds.
- The time of each shot, the focus steps and the number of shots do not change.
- **Focus peaking works during the series.** Switch on Custom Setting a13 Focus peaking, and sharp edges get a color that moves with each shot, so you can see where the plane of focus is. Nikon's firmware shows peaking only in manual focus, or while you turn the focus ring in autofocus. Color and sensitivity come from a13, and nothing is recorded in the photo. Outside a series, autofocus works as in Nikon's firmware.
- **The Focus peaking tile of the _i_ menu shows Custom Setting a13** (from v0.5.15, photo and video). Nikon's tile shows whether peaking is on the screen at that moment, so in autofocus it says OFF although a13 is on. In autofocus, ON means that the setting is on; outside a series there is still no peaking on the screen.

### Known issues

- Works on one Z8: the screen stays on during the whole series, and peaking moves with each shot. Not every interval was tested; with very short ones the picture may pause or flicker.
- The change of the _i_ menu tile works on one Z8.
- Peaking marks edges with contrast, so smooth surfaces may show no color.
- Showing the picture uses more battery than a black screen.
- With a close subject, light from the monitor may fall on it. Fold the monitor in or lower its brightness if needed.
- Together with pixel shift shooting, the camera behaves as in Nikon's firmware: the screen is black.

## 相关文档 / Related documents

[构建与截图 / Build and screenshots](../README.md) · [已知问题 / Known issues](known-issues.md) · [验证记录 / Validation](validation.md)
