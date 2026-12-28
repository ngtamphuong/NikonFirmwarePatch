# 释放模式、预拍选项和连拍速度随照片拍摄菜单库切换 / Release mode, pre-release options and frame rates per photo shooting menu bank

[简体中文](#简体中文) · [English](#english)

## 简体中文

> 本节中文由 AI 根据英文原文翻译。

### 功能

使用 `--features raw-precapture` 时，若“照片拍摄菜单”中的**扩展菜单库**为“开启”，释放模式（单张拍摄、低速连拍、高速连拍、C15、C30、C60、C120 和自拍）会保存在每个照片拍摄菜单库（A–D）中，选择该菜单库时恢复。例如：菜单库 A = C30，菜单库 B = 高速连拍，菜单库 C = 单张拍摄。v0.5.4 起，预拍选项（预拍连拍和释放后连拍）以及低速连拍和高速连拍的拍摄速度也以同样方式随菜单库切换。对应[问题 #41](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/41)第 1 项。

**状态：PR #67 的作者已在 Z8 机身上测试（固件 03.12.r2，不含后来加入的重设和载入钩子）：扩展菜单库开启，菜单库 A = C30、B = 高速连拍、C = 单张拍摄，在菜单库之间切换时恢复各自的释放模式。扩展菜单库开／关、“复制”以及关机后保持也已确认正常。v0.5.3（04.10）在另一台 Z8 上测试：菜单库切换、“重设照片拍摄菜单”、从存储卡载入菜单设定以及关机后保持均正常。尚未在机身上测试：载入的文件将扩展菜单库从“开启”变为“关闭”的情况。v0.5.4（04.11）新增的预拍选项和连拍速度随菜单库切换已在 Z8 机身上测试，工作正常。**

### 行为

- 扩展菜单库为“关闭”时，行为与原厂相同：切换菜单库不改变释放模式。将其关闭时，恢复开启之前使用的释放模式（“全局”值），与原厂对曝光模式、快门速度和光圈的处理相同；再次开启时恢复当前菜单库的释放模式。
- 与其他菜单库设置一样，释放模式在切换到另一个菜单库时存入原菜单库。安装后，每个菜单库在以所需释放模式离开一次之前，保持当前的释放模式。
- 所有选择菜单库的方式均有效：照片拍摄菜单、i 菜单、指定为“照片拍摄菜单库”的按钮以及 PTP。
- “管理菜单库”›“复制”会连同菜单库一起复制释放模式。
- 切换到 C15–C120 时的附带调整与用释放模式按钮选择该模式时相同（原厂规则）。
- 预拍选项（DS 02001C11h／02001C12h）和低速／高速连拍的拍摄速度（DS 06001721h／060017BDh）在原厂固件中属于“自定义设定库”。扩展菜单库开启时，切换照片拍摄菜单库会改变这四项的当前值，因此也会改变所选自定义设定库中的值；切换自定义设定库时载入该库自己的值，随后由当前照片拍摄菜单库保留。即以最后切换的菜单库为准。从 v0.5.3 更新后，每个菜单库在离开一次之前保持当前值。
- “重设照片拍摄菜单”把所重设菜单库的这四项设为原厂默认值（预拍连拍关闭、释放后连拍 Max、低速 5 fps、高速 20 fps）；若重设前扩展菜单库为“开启”，当前值也随之改变。菜单设定文件包含这四项，因此成功载入后，四个菜单库均从文件中的值开始。
- “重设照片拍摄菜单”将所重设菜单库的释放模式设为单张；原厂重设任一菜单库时都会把扩展菜单库恢复为“关闭”，此后所有菜单库共用当前释放模式；若重设前为“开启”，当前释放模式也变为单张。其他菜单库保留各自的释放模式，再次开启扩展菜单库后即可使用。恢复出厂设置（“重设所有设定”）会清除已保存的值。存储卡上的“保存／载入菜单设定”不包含释放模式；成功载入后，四个菜单库的释放模式均设为单张；若载入前或载入后扩展菜单库为“开启”，当前释放模式也变为单张。
- 没有菜单项，不新增字符串。

### 原理

- 释放模式由 DS 06000108h（0 单张，1 连拍，4 自拍）和 0600010Ah（0 低速，1 高速，3 C30，4 C120，5 C60，6 C15）表示。二者位于设置组 1，该组没有菜单库存储，因此不能直接加入菜单库列表（0xA0299E888，465 项）。
- 存储：设置组 1Eh 填充区中的五个空闲字节（随该组保存，不分菜单库，默认值 0）：A–C 为 0xA03D732B1–B3，D 为 0xA03D732B9，全局值为 0xA03D732BA。字节 = 0x80 | 模式 << 4 | 连拍类型；0 表示从未保存（释放模式保持不变）。
- 预拍选项和连拍速度：同一设置组填充区中每个菜单库三个字节，位于 0xA03D736E5 + 8 × 序号（A–D 为 0–3，全局值为 4），小端；位 20 = 已保存，随后每项 5 位：02001C11h（0–3）、02001C12h（0–3）、06001721h（0–9，即 fps − 1）、060017BDh（9–19）。0 表示从未保存；超出范围的值不会写入设置。原厂规则分派函数 0x410EA70C 对这四项没有规则，因此直接入队即可。
- 原厂设置引擎的规则只执行一层（请求先入队，再调用该项的规则；规则排入的从属更改不再执行各自的规则），因此本功能把每项更改连同原厂规则的从属更改一起入队，与用户请求更改释放模式时相同；只入队实际改变的值，连拍类型仅在连拍模式下恢复。
- 六处单字钩子（均核对原厂字节）：

| 位置 | 原厂指令 | 作用 |
|---|---|---|
| 0x410DD4D8 | `bl 0x41012CF0`（菜单库切换规则 0x410DD1EC 中 C 档检查的批量读取） | 把当前释放模式存入离开的菜单库，把新菜单库的释放模式排入该规则的更改列表，并把新值交给原厂 C 档检查，使从 C30 菜单库切换到单张菜单库时不会重设后者的设置 |
| 0x410E95A8 | `b 0x410DD84C`（扩展菜单库规则） | 开启／关闭时在全局值与菜单库值之间切换 |
| 0x410D71E0 | `bl 0x410DDA64`（复制菜单库） | 复制源菜单库的释放模式字节 |
| 0x410DDE5C | `bl 0x41012CF0`（复制到当前菜单库时的 C 档检查） | 恢复复制得到的释放模式 |
| 0x410D74B0 | `b 0x410D79B0`（重设分派函数 0x410D7374 中“重设照片拍摄菜单”的尾调用，w0 = 菜单库） | 原厂重设列表（0x44183208）的第一项就是扩展菜单库，因此在重设之前读取该设置；若为“开启”且当前选择的是其他菜单库，先把当前释放模式存入该菜单库。重设之后把所重设菜单库的字节设为单张；若重设前为“开启”，经原厂多项设定函数 0x410D6514（入队、06000108h 规则、提交，在原厂重设已释放的设置锁下）把当前释放模式设为单张，同时把四个选项设为默认值。五项在一次调用中设定，只发出一个通知（原厂通知队列只有五个位置） |
| 0x410D7434 | `bl 0x410DF358`（重设分派函数的类型 2：从存储卡载入菜单设定，w1 = 0） | 载入成功后把菜单库 A–D 的释放模式字节设为单张（全局值不变），并把刚载入的四个选项存入所有菜单库和全局值；载入前或载入后扩展菜单库为“开启”且当前释放模式不是单张时，经 0x410D61D0 设为单张。此处分派函数持有设置锁 0xA047E55C8，因此钩子在该调用前释放锁，之后重新取得 |

- 代码：`patches/z8relbank/patcher.py`，用 `patches.z8prores.a64.Block` 汇编为 0x409FF800 处的 1,944 字节，没有编译单元（`resources/compiled.json` 不变）。代码区剩余 104 字节。v0.5.2 起所有组合的代码复制边界都是 0x40BA3000，已覆盖整个预拍代码区，因此复制边界不变。`patches/z8patch/contract.py` 检查六处钩子仅在选择 `raw-precapture` 时存在。`resources/combinations.json` 中包含 `raw-precapture` 的 8 种配置各增加 7 行，其余不变。

## English

### What it does

Installed with `--features raw-precapture`. With **Extended menu banks** On in the Photo shooting menu, the release mode (Single frame, Continuous L, Continuous H, C15, C30, C60, C120 and self-timer) is stored in each photo shooting menu bank (A–D) and restored when that bank is selected. Example: bank A = C30, bank B = Continuous H, bank C = Single frame. Since v0.5.4 the Pre-Release Capture options (pre-release and post-release burst) and the Continuous L and Continuous H frame rates follow the bank in the same way. Item 1 of [issue #41](https://github.com/XinmiaoZhao/NikonFirmwarePatch/issues/41).

**Status: tested on a Z8 by the author of PR #67 (firmware 03.12.r2, without the Reset and Load hooks added later): with Extended menu banks On, bank A = C30, B = Continuous H, C = Single frame; switching between the banks restores each bank's release mode. Extended menu banks On/Off, Copy and retention after power-off were also confirmed working. v0.5.3 (04.10) was tested on another Z8: switching banks, Reset photo shooting menu, loading menu settings from a card and retention after power-off all work. Not yet tested on a camera: loading a file that turns Extended menu banks from On to Off. The pre-release options and frame rates per bank added in v0.5.4 (04.11) were tested on a Z8 and work.**

### Behaviour

- Extended menu banks Off: stock behaviour; selecting a bank does not change the release mode. Turning it Off restores the release mode that was in use before it was turned On (the "global" value), as the stock firmware does for exposure mode, shutter speed and aperture; turning it On again restores the bank's.
- Like the other bank settings, the release mode is saved into a bank when another bank is selected. After installing, each bank keeps the current release mode until it has been left once with the wanted mode.
- Works with every way of selecting a bank: the Photo shooting menu, the i menu, a button assigned to "Photo shooting menu bank", and PTP.
- Manage menu banks › Copy copies the release mode with the bank.
- The side effects of C15–C120 are applied as when the mode is chosen with the release mode button (stock rules).
- In stock firmware the Pre-Release Capture options (DS 02001C11h/02001C12h) and the Continuous L/H frame rates (DS 06001721h/060017BDh) belong to the Custom settings bank. With Extended menu banks On, selecting a photo shooting menu bank changes the live values of these four settings, and so also changes them in the selected Custom settings bank. Selecting a Custom settings bank loads its own values, which the current photo shooting menu bank then keeps. The last bank selected wins. After updating from v0.5.3, each bank keeps the live values until it has been left once.
- Reset photo shooting menu sets these four settings of the reset bank to the stock defaults (pre-release burst off, post-release burst Max, Continuous L 5 fps, Continuous H 20 fps), and the live values too if Extended menu banks was On before the reset. The menu settings file does contain them, so after a successful load all four banks start from the values in the file.
- Reset photo shooting menu sets the reset bank's release mode to Single frame. The stock reset of any bank also turns Extended menu banks Off, after which all banks share the live release mode; if it was On before the reset, the live release mode becomes Single frame too. The other banks keep their release modes, which apply again once Extended menu banks is turned back On. A factory reset ("Reset all settings") clears the stored values. Save/load menu settings on a memory card does not include the release modes; after a successful load, all four banks' release modes are set to Single frame, and if Extended menu banks is On before or after the load, the live release mode becomes Single frame too.
- No menu item and no strings.

### How it works

- The release mode is DS 06000108h (0 single, 1 continuous, 4 self-timer) and 0600010Ah (0 CL, 1 CH, 3 C30, 4 C120, 5 C60, 6 C15). Both are in settings group 1, which has no bank storage, so they cannot simply be added to the bank list (0xA0299E888, 465 items).
- Storage: five spare bytes in the padding of settings group 1Eh (saved with the group, not banked, default 0): A–C at 0xA03D732B1–B3, D at 0xA03D732B9, the global value at 0xA03D732BA. Byte = 0x80 | mode << 4 | kind; 0 = never stored (the release mode is left as it is).
- Pre-release options and frame rates: three bytes per slot in the same group's padding, at 0xA03D736E5 + 8 × slot (0–3 = A–D, 4 = global), little endian. Bit 20 = stored, then 5 bits each: 02001C11h (0–3), 02001C12h (0–3), 06001721h (0–9, fps − 1), 060017BDh (9–19). 0 = never stored; a value out of range is never written to the settings. The stock rule dispatcher 0x410EA70C has no rule for these four, so queueing them is enough.
- The stock settings engine runs rules one level deep (a request is queued, then its rule runs; dependents a rule queues are applied without their own rules). The module therefore queues each change together with the stock rule's dependents, as a release-mode request would. Only values that change are queued; the kind is restored only for a continuous mode.
- Six one-word hooks, each checked against the stock word:

| Site | Stock instruction | Purpose |
|---|---|---|
| 0x410DD4D8 | `bl 0x41012CF0` (batch get for the C-mode check in the bank rule 0x410DD1EC) | saves the live release mode into the bank being left, queues the new bank's release mode into the rule's change list and hands the new values to the stock C-mode check, so a switch from a C30 bank to a Single-frame bank does not reset the latter's settings |
| 0x410E95A8 | `b 0x410DD84C` (Extended menu banks rule) | On/Off switches between the global and the bank value |
| 0x410D71E0 | `bl 0x410DDA64` (copy bank) | copies the source bank's release-mode byte |
| 0x410DDE5C | `bl 0x41012CF0` (C-mode check when copying into the selected bank) | restores the copied release mode |
| 0x410D74B0 | `b 0x410D79B0` (the reset dispatcher 0x410D7374's tail call for Reset photo shooting menu, w0 = bank) | Extended menu banks is the first item of the stock reset list (0x44183208), so the hook reads it before the reset; if it is On and another bank is selected, the live release mode is stored in that bank first. After the reset, sets the reset bank's byte to Single frame; if Extended menu banks was On, sets the live release mode to Single frame and the four options to their defaults through the stock multi-setting setter 0x410D6514 (queue, the 06000108h rule, commit; the stock reset has released the settings lock by then). All five go in one call, which posts one notification; the stock notification queue holds five |
| 0x410D7434 | `bl 0x410DF358` (type 2 of the reset dispatcher: load menu settings from the card, w1 = 0) | after a successful load, sets the release-mode bytes of banks A–D to Single frame (the global value is kept) and stores the four options just loaded in every bank and the global value; with Extended menu banks On before or after the load and the live release mode not Single frame, sets it to Single frame through 0x410D61D0. The dispatcher holds the settings lock 0xA047E55C8 here, so the hook releases it before that call and takes it again afterwards |

- Code: `patches/z8relbank/patcher.py`, 1,944 bytes at 0x409FF800 assembled with `patches.z8prores.a64.Block`; no compiled unit (`resources/compiled.json` is unchanged). 104 bytes of the cave are left. Since v0.5.2 every selection copies up to 0x40BA3000, which already covers the whole pre-capture cave, so the copy boundary is unchanged. `patches/z8patch/contract.py` checks that the six hooks are present exactly when `raw-precapture` is selected. In `resources/combinations.json` each of the 8 profiles with `raw-precapture` gains 7 rows; nothing else changes.
