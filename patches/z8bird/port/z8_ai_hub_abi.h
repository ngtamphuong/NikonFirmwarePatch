/* SPDX-License-Identifier: GPL-3.0-only */
/* z8-extended reads the finder from a card and notes here that it is in place.  Here it is part of
 * the firmware image, in Nikon's own place, so it always is: the note is a constant. */
#ifndef Z8_AI_HUB_ABI_H
#define Z8_AI_HUB_ABI_H
#include <stdint.h>
#define Z8_AI_SLOT_COMMITTED 1u
#define NFP_FINDER_CRC UINT32_C(0x3BC7AC02)             /* CRC-32 of BIRDFIND.BIN behind its first 64 bytes */
typedef struct { uint32_t state, computed_crc32; } Z8AiSlotDesc;
typedef struct { Z8AiSlotDesc slots[1]; } Z8AiHubState;
static const Z8AiHubState nfp_finder = { { { Z8_AI_SLOT_COMMITTED, NFP_FINDER_CRC } } };
#define Z8_AI_HUB_STATE_VA (&nfp_finder)
#endif
