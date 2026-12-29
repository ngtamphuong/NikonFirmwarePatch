# Files from z8-extended

Copyright (c) 2026 YCX81. Source: https://github.com/YCX81/z8-extended, commit
655781a8528cde2be16ee8b438444090326c40b3, licensed under GPL-3.0-only.

Bird AF Boost (module `bird-af`). These files are byte-for-byte copies (the folder layout is
flattened), with one change: `bird_link.h` no longer defines `BIRD_ANCHOR_VA`; the address comes
from `../port/z8_nf_shared.h` (2026-12-29, marked in the file).

- `core2-slot35.bin` is the upstream program for the second accelerator; its source is in `core2`.
- The two networks, `BIRDFIND.BIN` and `BIRDEXAM.BIN`, are in `resources/models` under their own licence.

NikonFirmwarePatch code is in `../bird_entry.c`, `../bird_port.c` and `../patcher.py` (2026-12-29).
It replaces the parts of upstream that load both networks from a memory card and share state with
its other modules. The headers in `../port` keep upstream's names for what the copied files need.
