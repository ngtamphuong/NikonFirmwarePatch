/* SPDX-License-Identifier: GPL-3.0-only
 * Subject tracking adjustments of z8-extended (https://github.com/YCX81/z8-extended,
 * Copyright (c) 2026 YCX81) as one self-contained unit for NikonFirmwarePatch.
 *
 * Three calls in the subject-detection path are wrapped, at the same places as in z8-extended:
 *   40FEAEC0  subject selection commit    -> SubjectPolicy v2 (which subject and which part)
 *   410EDCDC  AF subject packet enqueue   -> Hook B1 (size and position of the AF target)
 *   40DFF990  AfService record copy       -> L4 sync of Hook B1
 * Everything else of z8-extended is absent: face recognition, Core 2 networks, bird logic, menu
 * and card files.  The functions that would lead there are the stubs below.
 *
 * State is private RAM that z8-extended reserves for the same structures.  It is not cleared at
 * power-on, so nothing runs before track_commit() has initialised it and written READY.
 */
#include "upstream/z8_subject_policy_v2.c"
#include "upstream/z8_hook_b1_af_roi.c"
#include "birds.h"

#define READY_VA   (Z8_AI_HUB_STATE_VA + 0x3F0u)
#define READY      UINT32_C(0x4E465037)          /* 'NFP7' */

uint32_t z8_fc2z_b1_apply(void *pkt, int32_t *slot, int32_t fw, int32_t fh, uint32_t fid, int pan) {
    (void)pkt; (void)slot; (void)fw; (void)fh; (void)fid; (void)pan;
    return 0u;                                   /* no Core 2 face crop */
}
void z8_asy1_bump_b1_funnel(int non_shadow) { (void)non_shadow; }
int z8_bird_af_packet(z8_af_subject_packet_t *pkt) { (void)pkt; return 0; }
volatile Z8AiResGuardState *z8_ai_rg_state(void) {    /* read only behind the hub magic, never set here */
    return (volatile Z8AiResGuardState *)(uintptr_t)Z8_AI_RES_GUARD_VA;
}
void *memcpy(void *restrict d, const void *restrict s, size_t n) {
    volatile uint8_t *a = d;
    const uint8_t *b = s;
    while (n--) *a++ = *b++;
    return d;
}

static int bird_rule(void) { return bird_state()->on == 1u; }

static volatile uint32_t *word(uint64_t va) { return (volatile uint32_t *)(uintptr_t)va; }

static void init(void) {
    volatile z8_subject_policy_state_t *pol = (volatile z8_subject_policy_state_t *)(uintptr_t)Z8_SUBJ_POLICY_STATE_VA;
    volatile Z8AfB1State *b1 = (volatile Z8AfB1State *)(uintptr_t)Z8_AF_B1_STATE_VA;
    /* Magic words of the absent parts: a chance value must never enable them. */
    static const uint64_t absent[] = {
        Z8_AI_HUB_STATE_VA, Z8_AI_NF_CTRL_VA, Z8_FACEPRIO_STATE_VA, Z8_FP_A0_STATE_VA, Z8_FP_DV_MBOX_VA,
        Z8_FP_QUAR_GEN_VA, Z8_FP_L5_EYE_MBOX_VA, Z8_FP_L5_EYE_HYST_VA, Z8_L2_TRACE_VA, Z8_B1_L4_SYNC_VA,
    };
    for (uint32_t i = 0u; i < sizeof(absent) / sizeof(absent[0]); ++i)
        for (uint32_t k = 0u; k < 8u; ++k) word(absent[i])[k] = 0u;
    pol_zero_words(bird_state(), (uint32_t)(sizeof(bird_state_t) / 4u));
    bird_state()->gid = -1;
    z8_af_b1_init_defaults(b1);
    b1->flags = Z8_B1_FLAG_DEFAULT_MASK | Z8_B1_FLAG_STANDALONE_NO_NF;
    z8_subject_policy_init_defaults(pol);
    pol->flags = Z8_POL_FLAG_DEFAULT_MASK | Z8_POL_FLAG_STANDALONE_NO_NF;
    pol->reserved[0] = (uint32_t)Z8_AF_B1_STATE_VA;
    pol->reserved[1] = (uint32_t)((uint64_t)Z8_AF_B1_STATE_VA >> 32);
    __atomic_store_n(word(READY_VA), READY, __ATOMIC_RELEASE);
}

/* z8-extended's scene presets, linked to the camera's Subject detection setting.  Off and unknown
 * values: Nikon's own logic.  Auto: the preset that prefers no kind of subject.  Birds share the
 * preset of Animals; z8-extended rests it for Birds only while its Bird AF Boost leads. */
static void follow_setting(void) {
    volatile z8_subject_policy_state_t *pol = (void *)(uintptr_t)Z8_SUBJ_POLICY_STATE_VA;
    volatile Z8AfB1State *b1 = (void *)(uintptr_t)Z8_AF_B1_STATE_VA;
    uint32_t video = *word(Z8_DRAM_PHOTO_VIDEO_SW_VA);
    uint32_t mode = *word(video ? Z8_DRAM_VIDEO_SUBJ_DETECT_VA : Z8_DRAM_PHOTO_SUBJ_DETECT_VA) & 15u;
    uint32_t profile = Z8_POL_PROFILE_STOCK, on = 1u;
    uint32_t feat = Z8_B1_FEAT_PART_TIGHTEN | Z8_B1_FEAT_DEPTH_SHRINK | Z8_B1_FEAT_BIAS_CANCEL | Z8_B1_FEAT_COAST_REFRESH;
    switch (mode) {
    case 1u: profile = Z8_POL_PROFILE_FOREGROUND; break;
    case 2u: profile = Z8_POL_PROFILE_PEOPLE; feat = Z8_B1_FEAT_BIAS_CANCEL | Z8_B1_FEAT_COAST_REFRESH; break;
    case 3u: case 5u: profile = Z8_POL_PROFILE_BIRD_ANIMAL; break;
    case 4u: case 6u: profile = Z8_POL_PROFILE_VEHICLE; break;
    default: on = 0u; break;
    }
    bird_state()->on = mode == 5u;
    if (pol->profile == profile && pol->enabled == on && b1->enabled == on && b1->feature_mask == feat) return;
    pol->profile = profile;
    pol->feature_mask = Z8_POL_V2_FEAT_ALL;
    b1->feature_mask = feat;
    __atomic_store_n(&pol->enabled, on, __ATOMIC_RELEASE);
    __atomic_store_n(&b1->enabled, on, __ATOMIC_RELEASE);
}

void track_commit(z8_commit_ctx_t *ctx) {
    if (__atomic_load_n(word(READY_VA), __ATOMIC_ACQUIRE) != READY) init();
    follow_setting();
    z8_subject_policy_on_commit(ctx);
}
void track_packet(z8_af_subject_packet_t *pkt) {
    if (__atomic_load_n(word(READY_VA), __ATOMIC_ACQUIRE) == READY) z8_hook_b1_on_af_packet(pkt);
}
void track_copied(void) {
    if (__atomic_load_n(word(READY_VA), __ATOMIC_ACQUIRE) == READY) z8_l4_post_copy_sync();
}

/* Call wrappers.  Commit and packet run before the original function and keep its arguments;
 * the copy runs after it and returns its result. */
__asm__(
    ".pushsection .text.entry,\"ax\",%progbits\n.balign 16\n"
    ".global track_commit_hook\ntrack_commit_hook:\n"
    "  sub sp, sp, #176\n"
    "  stp x0, x1, [sp]\n  stp x2, x3, [sp, #16]\n  stp x4, x5, [sp, #32]\n  stp x6, x7, [sp, #48]\n"
    "  stp x8, x9, [sp, #64]\n  stp x10, x11, [sp, #80]\n  stp x12, x13, [sp, #96]\n  stp x14, x15, [sp, #112]\n"
    "  stp x16, x17, [sp, #128]\n  stp x18, x29, [sp, #144]\n  str x30, [sp, #160]\n  add x29, sp, #144\n"
    "  bl track_commit\n"
    "  ldr x30, [sp, #160]\n  ldp x18, x29, [sp, #144]\n  ldp x16, x17, [sp, #128]\n"
    "  ldp x14, x15, [sp, #112]\n  ldp x12, x13, [sp, #96]\n  ldp x10, x11, [sp, #80]\n  ldp x8, x9, [sp, #64]\n"
    "  ldp x6, x7, [sp, #48]\n  ldp x4, x5, [sp, #32]\n  ldp x2, x3, [sp, #16]\n  ldp x0, x1, [sp]\n"
    "  add sp, sp, #176\n"
    "  movz x16, #0x8174\n  movk x16, #0x40ff, lsl #16\n  br x16\n"
    ".global track_packet_hook\ntrack_packet_hook:\n"
    "  stp x29, x30, [sp, #-32]!\n  mov x29, sp\n  str x0, [sp, #16]\n"
    "  bl track_packet\n"
    "  ldr x0, [sp, #16]\n  ldp x29, x30, [sp], #32\n"
    "  movz x16, #0x8684\n  movk x16, #0x4110, lsl #16\n  br x16\n"
    ".global track_copied_hook\ntrack_copied_hook:\n"
    "  stp x29, x30, [sp, #-32]!\n  mov x29, sp\n"
    "  movz x16, #0xa900\n  movk x16, #0x4127, lsl #16\n  blr x16\n"
    "  str x0, [sp, #16]\n  bl track_copied\n  ldr x0, [sp, #16]\n"
    "  ldp x29, x30, [sp], #32\n  ret\n"
    ".popsection\n");
