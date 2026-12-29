/* SPDX-License-Identifier: GPL-3.0-only */
/* What NikonFirmwarePatch puts around the bird code of z8-extended: its one page of state.
 * The page is part of the firmware image, so it starts with known values at every boot; it is
 * written through the RAM alias of the program (address + 0x9CF600000). */
#ifndef NFP_STATE_H
#define NFP_STATE_H
#include <stddef.h>
#include <stdint.h>

#define NFP_STATE_CODE_VA UINT64_C(0x408F1000)
#define NFP_ALIAS         UINT64_C(0x9CF600000)
#define NFP_STATE_VA      (NFP_STATE_CODE_VA + NFP_ALIAS)
#define NFP_MAGIC         UINT32_C(0x4246504E)          /* 'NPFB' */

#define NFP_EXAM_IMAGE    UINT64_C(0x412A4000)          /* BIRDEXAM.BIN in the program */
#define NFP_EXAM_BYTES    0x163530u

/* The newest picture of the live view: even count when it is complete. */
struct nfp_tap { uint32_t seq, ms; uint64_t y, uv; uint16_t w, h, y_stride, uv_stride; };

/* Where the examiner lies: for the processor and for the second accelerator.  `clobbered` stays 0: Nikon's networks are not touched. */
struct nfp_exam { uint64_t arm; uint32_t dsp, active, clobbered, model; };

struct nfp_control { uint32_t magic, safe_bypass; };

/* One request to the second accelerator.  A request that never came back keeps its slot. */
enum { NFP_SLOTS = 4, NFP_REQUEST = 64 };
struct nfp_slot { uint8_t request[NFP_REQUEST]; uint32_t flying, done, epoch, spare[13]; };
_Static_assert(sizeof(struct nfp_slot) == 128u, "slot");

struct nfp_state {
    struct nfp_control control;         /* +0x00: magic from the image; safe_bypass: the boost is off until the next start */
    uint64_t packet_next;               /* +0x08: from the image: what follows at the AF packet */
    uint32_t anchor[4];                 /* +0x10: struct bird_anchor */
    uint32_t quiesce, epoch;            /* +0x20: no live view; starts of the second accelerator */
    uint32_t task, bad;                 /* +0x28: 0 no worker yet, 1 it runs, 2 it could not be made; failures in a row */
    uint32_t seq, rt_epoch, model_epoch, spare0;          /* +0x30 */
    struct nfp_tap tap;                 /* +0x40 */
    struct nfp_exam exam;               /* +0x60 */
    uint64_t strip, room;               /* +0x78 */
    uint8_t spare[0x78];
    struct nfp_slot slot[NFP_SLOTS];    /* +0x100 */
};
_Static_assert(offsetof(struct nfp_state, anchor) == 0x10u, "anchor");
_Static_assert(offsetof(struct nfp_state, quiesce) == 0x20u && offsetof(struct nfp_state, tap) == 0x40u, "state");
_Static_assert(offsetof(struct nfp_state, slot) == 0x100u && sizeof(struct nfp_state) <= 0x1000u, "state page");

#define NFP ((volatile struct nfp_state *)(uintptr_t)NFP_STATE_VA)

static inline uint32_t nfp_ms(void)
{
    uint64_t c, f;

    __asm__ volatile("mrs %0, cntvct_el0\n\tmrs %1, cntfrq_el0" : "=r"(c), "=r"(f));
    return (uint32_t)(c / ((f ? f : 24000000u) / 1000u));
}
#endif
