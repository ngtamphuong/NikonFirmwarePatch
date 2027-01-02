# Files from z8-extended

Copyright (c) 2026 YCX81. Source: https://github.com/YCX81/z8-extended, commit
655781a8528cde2be16ee8b438444090326c40b3, licensed under GPL-3.0-only.

The folder layout is flattened. All files are byte-for-byte copies except
`z8_subject_policy_v2.c`: on 2027-01-02 NikonFirmwarePatch added two forward declarations and one
branch in `pol_on_commit_core` that calls the bird rule in `../birds.h`, both marked
"NikonFirmwarePatch". The other changes are in `../track.c`, `../birds.h` and `../patcher.py`.
