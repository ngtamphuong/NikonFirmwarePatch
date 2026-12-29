# Files from z8-extended

Copyright (c) 2026 YCX81. Source: https://github.com/YCX81/z8-extended, commit
655781a8528cde2be16ee8b438444090326c40b3, licensed under GPL-3.0-only.

Bird AF Boost (module `bird-af`). The folder layout is flattened. The C code of the module is commit
655781a with two later changes that were still open pull requests on 2026-12-29:

- [#22](https://github.com/YCX81/z8-extended/pull/22) (b1bdc8c): image areas other than 3:2;
- [#21](https://github.com/YCX81/z8-extended/pull/21) (513e34b): less work in the focus reading and the picture.

NikonFirmwarePatch changed three places on 2026-12-29, each marked in the file:

- `bird_link.h` no longer defines `BIRD_ANCHOR_VA`; the address comes from `../port/z8_nf_shared.h`.
- `rules/bird_math.h` does not use clang's `preserve_all` (`OPT_PRESERVE_ALL` is empty). Built with it by Apple
  clang 21 at `-Oz`, upstream's own host tests crash. Results are the same without it.
- `bird_packet.c` uses the picture size of the last look when the packet has none.

All other files are byte-for-byte copies of 655781a.

- `core2-slot35.bin` is the upstream program for the second accelerator; its source is in `core2`.
- The two networks, `BIRDFIND.BIN` and `BIRDEXAM.BIN`, are in `resources/models` under their own licence.

NikonFirmwarePatch code is in `../bird_entry.c`, `../bird_port.c` and `../patcher.py` (2026-12-29).
It replaces the parts of upstream that load both networks from a memory card and share state with
its other modules. The headers in `../port` keep upstream's names for what the copied files need.
