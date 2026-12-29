/* SPDX-License-Identifier: GPL-3.0-only */
/* The part of z8-extended's header of this name that the bird code uses: where the examiner lies. */
#ifndef Z8_M1_U384_ARM64_H
#define Z8_M1_U384_ARM64_H
#include "nfp_state.h"
typedef struct { uint64_t bundle_arm_va; uint32_t bundle_dsp_va, active, qdata_clobbered; } Z8M1U384ArmState;
typedef struct { uint32_t active_model; } Z8Core2LoaderExtTelem;
/* Both lie in struct nfp_exam, which z8_c2_hd_open() fills. */
_Static_assert(sizeof(Z8M1U384ArmState) == sizeof(struct nfp_exam) && offsetof(Z8M1U384ArmState, bundle_dsp_va) == offsetof(struct nfp_exam, dsp)
               && offsetof(Z8M1U384ArmState, active) == offsetof(struct nfp_exam, active) && offsetof(Z8M1U384ArmState, qdata_clobbered) == offsetof(struct nfp_exam, clobbered), "examiner");
#define Z8_M1_ARM_STATE_VA (NFP_STATE_VA + offsetof(struct nfp_state, exam))
#define Z8_C2_EXT_TELEM_VA (Z8_M1_ARM_STATE_VA + offsetof(struct nfp_exam, model))
#define Z8_C2_MODEL_BIRD 2u
#endif
