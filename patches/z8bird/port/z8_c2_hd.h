/* SPDX-License-Identifier: GPL-3.0-only */
/* The part of z8-extended's header of this name that the bird code uses; see ../bird_port.c. */
#ifndef Z8_C2_HD_H
#define Z8_C2_HD_H
#include <stdint.h>
#include "z8_hd_crop.h"
typedef struct { uint32_t unused; } z8_bhaf_state_t;
volatile z8_bhaf_state_t *z8_c2_hd_state(void);
void z8_c2_hd_restore_slot29(volatile z8_bhaf_state_t *st);
int z8_c2_hd_open(volatile z8_bhaf_state_t *st, uint32_t model, uint32_t subj, uint64_t *arena_va);
uint32_t z8_c2_hd_dsp_va(uint64_t arm_va, uint32_t bytes);
int z8_c2_hd_crop(volatile z8_bhaf_state_t *st, int32_t x0, int32_t y0, int32_t w, int32_t h, uint32_t in_w, uint32_t in_h, uint8_t *dst, z8_bhc_result_t *res);
#endif
