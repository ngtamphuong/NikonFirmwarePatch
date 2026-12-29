/* SPDX-License-Identifier: GPL-3.0-only */
/* The part of z8-extended's header of this name that the bird code uses. */
#ifndef Z8_NF_SHARED_H
#define Z8_NF_SHARED_H
#include "nfp_state.h"
typedef struct nfp_control Z8NfControlState;
#define Z8_NF_CTRL_MAGIC NFP_MAGIC
static inline volatile Z8NfControlState *z8_nf_ctrl(void) { return &NFP->control; }
#define Z8_NF_STANDBY_QUIESCE_VA  ((uintptr_t)(NFP_STATE_VA + offsetof(struct nfp_state, quiesce)))
#define Z8_NF_STANDBY_EPOCH_VA    ((uintptr_t)(NFP_STATE_VA + offsetof(struct nfp_state, epoch)))
#define BIRD_ANCHOR_VA            (NFP_STATE_VA + UINT64_C(0x10))
#define Z8_NF_C2_VIDEO_STATE_VA   (BIRD_ANCHOR_VA - 64u)          /* neighbours in z8-extended's memory plan, for its own checks alone */
#define Z8_NF_CV_THRESH_STATE_VA  (BIRD_ANCHOR_VA + 16u)
#endif
