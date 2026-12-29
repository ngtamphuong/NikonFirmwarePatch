/* SPDX-License-Identifier: GPL-3.0-only
 * Where the camera's own tasks enter the bird code.  Whole numbers only: these tasks do not
 * expect their floating-point registers to be used.
 *
 *   40FE9E8C  hits of the finder               nfp_bird_hits    -> z8_bird_hits   -> 40FEEDF4
 *   4103C954  window of the next look          z8_bird_window   -> 410B4ECC
 *   40E11440  order to the lens                z8_bird_lens     -> 40E0F660
 *   410EDCDC  subject packet for AF and frame  nfp_bird_packet  -> 41108684, by way of subject tracking when that is installed
 *   40E9A540  a picture goes to the display    nfp_bird_picture -> 40CD7AD8
 *   40FE86D0  the second accelerator starts    nfp_bird_core2   -> 40D2B8B8
 */
#include "bird_link.h"
#include "z8_subject_select_abi.h"
#include "nfp_state.h"

extern void nfp_bird_worker(void *context);
extern uint64_t z8_bird_hits(uintptr_t, uintptr_t, uintptr_t, uintptr_t, uintptr_t, uintptr_t, uintptr_t, uintptr_t);

struct task { uint32_t attributes, reserved; uintptr_t context, entry; uint32_t priority, reserved2; uint64_t stack_bytes; uintptr_t stack; uint32_t processor, affinity; };
_Static_assert(sizeof(struct task) == 56u, "task record of C 3.11");
enum { STACK = 32768 };

static void start_worker(void)
{
    struct task q = { .entry = (uintptr_t)nfp_bird_worker, .priority = 30, .stack_bytes = STACK, .processor = 2, .affinity = 2 };
    void *raw = ((void *(*)(uint32_t, uint32_t))(uintptr_t)0x40D2C408u)(STACK + 64u, 0);
    int32_t id;

    NFP->task = 2u;
    if (!raw)
        return;
    q.stack = ((uintptr_t)raw + 63u) & ~(uintptr_t)63u;
    if (q.stack >= 0xA00000000u && q.stack < 0xA40000000u) {
        const uintptr_t c = ((uintptr_t (*)(uintptr_t))(uintptr_t)0x41186718u)(q.stack);

        if (c >= 0xE00000000u && c < 0xE40000000u)
            q.stack = c;
    }
    id = ((int32_t (*)(const struct task *))(uintptr_t)0x40185064u)(&q);
    if (id > 0 && !((int32_t (*)(int32_t))(uintptr_t)0x401855E0u)(id))
        NFP->task = 1u;
}

uint64_t nfp_bird_hits(uintptr_t a, uintptr_t b, uintptr_t c, uintptr_t d, uintptr_t e, uintptr_t f, uintptr_t g, uintptr_t h)
{
    if (!NFP->task && z8_bird_af_on())
        start_worker();
    return z8_bird_hits(a, b, c, d, e, f, g, h);
}

/* 1: the subject of the packet is ours, and nothing else has to look at it. */
uint32_t nfp_packet(z8_af_subject_packet_t *p) { return (uint32_t)z8_bird_af_packet(p); }

/* The picture that is about to be shown.  A few words, no waiting. */
void nfp_picture(const uint8_t *p)
{
    volatile struct nfp_tap *t = &NFP->tap;
    uint32_t seq;

    if ((uintptr_t)p & 7u || p[0] != 1u)
        return;
    const uint16_t *half = (const uint16_t *)(const void *)(p + 0x10);
    const uint64_t *wide = (const uint64_t *)(const void *)(p + 0x20);

    if (!half[4] || !half[5] || half[0] < half[4] || half[1] < half[4] || !wide[0] || !wide[1])
        return;
    seq = t->seq;
    __atomic_store_n(&t->seq, seq | 1u, __ATOMIC_RELAXED);
    __atomic_thread_fence(__ATOMIC_RELEASE);
    t->ms = nfp_ms();
    t->y = wide[0];
    t->uv = wide[1];
    t->w = half[4];
    t->h = half[5];
    t->y_stride = half[0];
    t->uv_stride = half[1];
    seq = (seq | 1u) + 1u;
    __atomic_store_n(&t->seq, seq ? seq : 2u, __ATOMIC_RELEASE);
}

void nfp_core2_starts(void)
{
    const uint32_t n = NFP->epoch + 1u;

    __atomic_store_n(&NFP->epoch, n ? n : 1u, __ATOMIC_RELEASE);
}

/* The original function follows with the arguments it was called with. */
#define KEEP "  stp x29, x30, [sp, #-96]!\n  mov x29, sp\n  stp x0, x1, [sp, #16]\n  stp x2, x3, [sp, #32]\n  stp x4, x5, [sp, #48]\n  stp x6, x7, [sp, #64]\n  str x8, [sp, #80]\n"
#define GIVE "  ldr x8, [sp, #80]\n  ldp x6, x7, [sp, #64]\n  ldp x4, x5, [sp, #48]\n  ldp x2, x3, [sp, #32]\n  ldp x0, x1, [sp, #16]\n  ldp x29, x30, [sp], #96\n"
__asm__(
    ".pushsection .text.entry,\"ax\",%progbits\n.balign 16\n"
    ".global nfp_bird_packet\nnfp_bird_packet:\n"
    KEEP "  bl nfp_packet\n  mov w9, w0\n" GIVE
    "  movz x16, #0x8684\n  movk x16, #0x4110, lsl #16\n"
    "  cbnz w9, 1f\n"
    "  movz x17, #0x1008\n  movk x17, #0x408f, lsl #16\n  ldr x16, [x17]\n"          /* packet_next, as the image has it */
    "1: br x16\n"
    ".global nfp_bird_picture\nnfp_bird_picture:\n"
    KEEP "  mov x0, x1\n  bl nfp_picture\n" GIVE
    "  movz x16, #0x7ad8\n  movk x16, #0x40cd, lsl #16\n  br x16\n"
    ".global nfp_bird_core2\nnfp_bird_core2:\n"
    KEEP "  bl nfp_core2_starts\n" GIVE
    "  movz x16, #0xb8b8\n  movk x16, #0x40d2, lsl #16\n  br x16\n"
    ".popsection\n");
_Static_assert(offsetof(struct nfp_state, packet_next) == 8u && NFP_STATE_CODE_VA == 0x408F1000u, "address in nfp_bird_packet");
