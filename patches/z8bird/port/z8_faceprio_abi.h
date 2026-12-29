/* SPDX-License-Identifier: GPL-3.0-only */
/* The part of z8-extended's header of this name that the bird code uses.  Camera addresses: C 3.11. */
#ifndef Z8_FACEPRIO_ABI_H
#define Z8_FACEPRIO_ABI_H
#include "nfp_state.h"
#define Z8_DRAM_PHOTO_VIDEO_SW_VA      0x0A03D7C94CULL /* u32: 0 photo, 1 video */
#define Z8_DRAM_PHOTO_SUBJ_DETECT_VA   0x0A03D48520ULL /* u32: 0 off, 1 auto, 2 people, 3 animals, 4 vehicles, 5 birds, 6 airplanes */
#define Z8_DRAM_PHOTO_AF_AREA_MODE_VA  0x0A03D484A0ULL /* u32 */
#define Z8_SETDB_AF_AREA_SINGLE        1u
typedef struct { struct nfp_tap l0_tap; } z8_faceprio_state_t;          /* bird_hooks.c reads the count of the live view */
#define Z8_FACEPRIO_STATE_VA           (NFP_STATE_VA + offsetof(struct nfp_state, tap))
#endif
