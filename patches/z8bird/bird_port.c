/* SPDX-License-Identifier: GPL-3.0-only
 * The ground on which the bird code of z8-extended (https://github.com/YCX81/z8-extended,
 * Copyright (c) 2026 YCX81) stands in NikonFirmwarePatch.  Written for this project after the
 * functions of the same names there; the copy of the live view follows z8_faceprio_worker.c
 * closely.  Runs on the worker (CPU 1) and on the examiner's task (CPU 2).
 *
 * What is different from z8-extended:
 *   - both networks are part of the firmware image; no file, no card, no menu
 *   - the examiner lies in the unused fourth slot of the accelerators' pool, not in the place of
 *     Nikon's animal and vehicle networks, so nothing has to be put back for Auto
 *   - the image area is cut out of the picture when black bars fill the rest
 *   - nothing is copied or started when the newest picture is older than NFP_PICTURE_MS
 */
#include "bird_link.h"
#include "z8_c2_hd.h"
#include "z8_faceprio_abi.h"
#include "z8_nf_shared.h"
#include "z8_bird_af.h"
#include "z8_xm6_c2_probe.h"
#include "z8_xm6_reid_abi.h"
#include "m1/z8_m1_u384_arm64.h"

#define ROM(at, type) ((type)(uintptr_t)(at))
#define ROM_ALLOC      ROM(0x40D2C408u, void *(*)(uint32_t, uint32_t))
#define ROM_CIVAC      ROM(0x40D2B9C8u, int (*)(void *, uint32_t))
#define ROM_DELAY      ROM(0x40187B00u, int32_t (*)(uint32_t))
#define ROM_PRIORITY   ROM(0x401861B0u, int32_t (*)(int32_t, int32_t))
#define ROM_LOCK       ROM(0x40D2C698u, int (*)(uintptr_t, uint32_t))
#define ROM_UNLOCK     ROM(0x40D2C660u, void (*)(uintptr_t))
#define ROM_TO_CPU     ROM(0x41186718u, uintptr_t (*)(uintptr_t))
#define ROM_CACHEABLE  ROM(0x41186810u, uint32_t (*)(uintptr_t))
#define ROM_SUBMIT     ROM(0x40C909A8u, void (*)(Z8Xm6Core2DspReq *))
#define ROM_CANCEL     ROM(0x40C90BECu, void (*)(Z8Xm6Core2DspReq *))
#define ROM_ARM2DSP    ROM(0x40CB6B50u, uint32_t (*)(uint32_t, uint64_t, uint32_t *))

enum { NFP_PICTURE_MS = 150, NFP_NO_VIEW_MS = 1000, NFP_IDLE_MS = 50, NFP_ANSWER_MS = 200, NFP_BAD = 8, NFP_PRIORITY = 30, NFP_LOCK_PRIORITY = 15 };

#define RAM_LOW   UINT64_C(0x0A00000000)
#define RAM_HIGH  UINT64_C(0x0A40000000)
#define CACHED    UINT64_C(0x0400000000)
#define POOL_LOCK UINT64_C(0x0A03B6B53C)
#define POOL0     UINT64_C(0x0A03B6B538)
#define PICTURE_BYTES 0x1C2000u

static inline uint8_t byte_at(uint64_t at) { return *(const volatile uint8_t *)(uintptr_t)at; }
static inline uint32_t word_at(uint64_t at) { return *(const volatile uint32_t *)(uintptr_t)at; }
static inline uint64_t wide_at(uint64_t at) { return *(const volatile uint64_t *)(uintptr_t)at; }
static inline void sync(void) { __asm__ volatile("dsb sy" ::: "memory"); }

static uint64_t now_us(void)
{
    uint64_t t, f;

    __asm__ volatile("isb\n\tmrs %0, cntvct_el0\n\tmrs %1, cntfrq_el0" : "=r"(t), "=r"(f)::"memory");
    if (!f)
        f = 24000000u;
    return t / f * 1000000u + t % f * 1000000u / f;
}

void *memcpy(void *restrict to, const void *restrict from, size_t n)
{
    volatile uint8_t *t = to;
    const uint8_t *f = from;

    while (n--)
        *t++ = *f++;
    return to;
}

void *memset(void *to, int value, size_t n)
{
    volatile uint8_t *t = to;

    while (n--)
        *t++ = (uint8_t)value;
    return to;
}

int m1_rom_civac(void *at, uint32_t bytes)
{
    uintptr_t p = (uintptr_t)at & ~(uintptr_t)63u;
    const uintptr_t end = ((uintptr_t)at + bytes + 63u) & ~(uintptr_t)63u;

    while (p < end) {
        const uint32_t n = end - p > 0x80000u ? 0x80000u : (uint32_t)(end - p);

        (void)ROM_CIVAC((void *)p, n);
        p += n;
    }
    sync();
    return 0;
}

static void clear(void *at, uint32_t bytes)
{
    volatile uint32_t *p = at;

    for (uint32_t i = 0; i < bytes / 4u; i++)
        p[i] = 0;
}

/* ---- memory ---- */

static uintptr_t to_cached(uintptr_t at)
{
    if (at >= RAM_LOW && at < RAM_HIGH) {
        const uintptr_t c = ROM_TO_CPU(at);

        if ((c >= RAM_LOW && c < RAM_HIGH) || (c >= RAM_LOW + CACHED && c < RAM_HIGH + CACHED))
            return c;
    }
    return at;
}

/* Taken once and kept: the worker is the only one who asks. */
static uint8_t *once(volatile uint64_t *kept, uint32_t bytes)
{
    if (!*kept) {
        void *raw = ROM_ALLOC(bytes + 64u, 0);

        if (raw)
            *kept = to_cached(((uintptr_t)raw + 63u) & ~(uintptr_t)63u);
    }
    return (uint8_t *)(uintptr_t)*kept;
}

uint8_t *z8_fp_bird_get_strip_scratch(void) { return once(&NFP->strip, Z8_BHC_A1A_WS_BYTES); }
uint8_t *z8_fp_bird_get_picture_room(uint32_t bytes) { return once(&NFP->room, bytes); }

/* ---- the live view ---- */

static int tapped(struct nfp_tap *t)
{
    const volatile struct nfp_tap *q = &NFP->tap;

    for (int i = 0; i < 4; i++) {
        t->seq = __atomic_load_n(&q->seq, __ATOMIC_ACQUIRE);
        if (!t->seq || t->seq & 1u)
            continue;
        t->ms = q->ms;
        t->y = q->y;
        t->uv = q->uv;
        t->w = q->w;
        t->h = q->h;
        t->y_stride = q->y_stride;
        t->uv_stride = q->uv_stride;
        __atomic_thread_fence(__ATOMIC_ACQUIRE);
        if (__atomic_load_n(&q->seq, __ATOMIC_RELAXED) == t->seq)
            return (int32_t)(nfp_ms() - t->ms) <= NFP_PICTURE_MS;
    }
    return 0;
}

/* The part of the picture that belongs to the image area: all of it, or what black bars above and
 * below, or left and right, leave.  The bird code counts everything in shares of that part. */
struct part { int32_t x, y, w, h; };
static struct part image_area(const struct nfp_tap *t)
{
    const struct bird_memory *m = bird_mem();
    const int32_t fw = m ? m->work.fw : 0, fh = m ? m->work.fh : 0;          /* the worker's own, and only the worker comes here */
    struct part a = { 0, 0, t->w, t->h };

    if (bird_dim_ok(fw, fh)) {
        if (a.w * fh * 32 > a.h * fw * 33)
            a.w = a.h * fw / fh & ~1;
        else if (a.h * fw * 32 > a.w * fh * 33)
            a.h = a.w * fh / fw & ~1;
        a.x = (t->w - a.w) / 2 & ~1;
        a.y = (t->h - a.h) / 2 & ~1;
    }
    return a;
}

int z8_fp_bird_snapshot_l0(uint32_t *seq, uint32_t *w, uint32_t *h, uint32_t *cv_fid, int32_t *cv_w, int32_t *cv_h)
{
    struct nfp_tap t;
    struct part a;

    if (!tapped(&t))
        return 0;
    a = image_area(&t);
    if (a.w < 384 || a.h < 256)
        return 0;
    if (seq)
        *seq = t.seq;
    if (w)
        *w = (uint32_t)a.w;
    if (h)
        *h = (uint32_t)a.h;
    if (cv_fid)
        *cv_fid = 0;
    if (cv_w)
        *cv_w = 384;
    if (cv_h)
        *cv_h = 256;
    return 1;
}

static int in_ram(uint64_t at, uint64_t bytes) { return !(at & 7u) && at >= RAM_LOW && bytes <= RAM_HIGH - RAM_LOW && at <= RAM_HIGH - bytes; }

/* The picture is still a live block of the firmware's pool.  Only with the pool locked. */
static int owned(uint64_t y)
{
    const uint32_t a = word_at(POOL0 + 0x30u), b = word_at(POOL0 + 0x70u);

    if (y & 63u || !in_ram(y, PICTURE_BYTES) || word_at(POOL0) || wide_at(POOL0 + 0x10u) != 0x410439ACu || a > 64u || b > 64u - a || !(a + b))
        return 0;
    for (uint32_t of = 0x20u; of <= 0x60u; of += 0x40u) {
        const uint64_t q = POOL0 + of, head = wide_at(q), tail = wide_at(q + 8u), base = wide_at(q + 0x18u);
        const uint32_t count = of == 0x20u ? a : b, room = word_at(q + 0x14u);
        const uint64_t extent = (uint64_t)room * 0x18u;
        uint64_t node = head, before = tail;

        if (!count) {
            if (head || tail)
                return 0;
            continue;
        }
        if (count > room || !in_ram(base, extent))
            return 0;
        for (uint32_t i = 0; i < count; i++) {
            uint64_t record, owner;

            if ((i && node == head) || node < base || node - base >= extent || (node - base) % 0x18u || wide_at(node) != before)
                return 0;
            record = wide_at(node + 0x10u);
            if (!in_ram(record, 0x28u))
                return 0;
            owner = wide_at(record + 8u);
            if (!in_ram(owner, 0x10u))
                return 0;
            if (wide_at(owner) == y)
                return wide_at(record + 0x20u) == y && word_at(owner + 8u) >= PICTURE_BYTES;
            before = node;
            node = wide_at(node + 8u);
        }
    }
    return 0;
}

/* The cached view of a plane, or 0: then it is read as it is. */
static uintptr_t cached_plane(uint64_t raw, uint64_t bytes)
{
    const uint64_t c = raw + CACHED;

    if (!bytes || raw < RAM_LOW || bytes > RAM_HIGH - RAM_LOW || raw > RAM_HIGH - bytes)
        return 0;
    if (ROM_TO_CPU(raw) != c || ROM_TO_CPU(raw + bytes - 1u) != c + bytes - 1u || !ROM_CACHEABLE(c) || !ROM_CACHEABLE(c + bytes - 1u))
        return 0;
    return c;
}

static void forget(uintptr_t at, uint32_t bytes)
{
    const uintptr_t end = (at + bytes + 63u) & ~(uintptr_t)63u;

    for (uintptr_t p = at & ~(uintptr_t)63u; p < end; p += 64u)
        __asm__ volatile("dc ivac, %0" ::"r"(p) : "memory");
}

static inline int32_t clamp(int32_t v, int32_t low, int32_t high) { return v < low ? low : v > high ? high : v; }

/* Rows strip_y .. strip_y + strip_h of the part [x, y, w, h] of the image area in picture `seq` as dst_w x dst_h; out_uv 0: without the colours.  0: there is a newer one, or the pool is in use. */
int z8_fp_bird_copy_strip_nv12_hd(uint32_t seq, int32_t x, int32_t y, int32_t w, int32_t h, uint32_t dst_w, uint32_t dst_h,
                                  int32_t strip_y, int32_t strip_h, uint8_t *out_y, uint8_t *out_uv, uint32_t *hold_us)
{
    struct nfp_tap t;
    uint64_t from;
    int raised, ok = 0;

    if (hold_us)
        *hold_us = 0;
    if (!out_y || w <= 0 || h <= 0 || dst_w < 32u || dst_w > 640u || dst_w & 1u || dst_h < 32u || dst_h > 480u || dst_h & 1u
        || strip_h <= 0 || strip_h > 64 || strip_h & 1 || dst_w * (uint32_t)strip_h > 32768u || !tapped(&t) || t.seq != seq)
        return 0;
    raised = !ROM_PRIORITY(0, NFP_LOCK_PRIORITY);          /* the lock is held for a moment only, and nobody may come in between */
    if (ROM_LOCK(POOL_LOCK, 0) != 1) {
        if (raised)
            (void)ROM_PRIORITY(0, NFP_PRIORITY);
        return 0;
    }
    from = now_us();
    if (owned(t.y) && NFP->tap.seq == seq) {
        const struct part a = image_area(&t);
        const int32_t fw = a.w, fh = a.h, x0 = clamp(x, 0, fw - 2), sw = clamp(w, 2, fw - x0);
        const uintptr_t y_at = (uintptr_t)a.y * t.y_stride + (uintptr_t)a.x, uv_at = (uintptr_t)(a.y / 2) * t.uv_stride + (uintptr_t)a.x;
        uintptr_t yc = cached_plane(t.y, (uint64_t)t.h * t.y_stride), uc = out_uv ? cached_plane(t.uv, (uint64_t)(t.h / 2) * t.uv_stride) : 0;
        const uint8_t *ys = (const uint8_t *)(yc ? yc : (uintptr_t)t.y) + y_at, *us = (const uint8_t *)(uc ? uc : (uintptr_t)t.uv) + uv_at;
        const uint32_t step = ((uint32_t)sw << 16) / dst_w;

        yc += yc ? y_at : 0;
        uc += uc ? uv_at : 0;
        for (int32_t i = 0, last = -1; i < strip_h; i++) {
            const int32_t row = clamp(y + (strip_y + i) * h / (int32_t)dst_h, 0, fh - 1);

            if (yc && row != last)
                forget(yc + (uintptr_t)row * t.y_stride + (uintptr_t)x0, (uint32_t)sw);
            if (uc && !(i & 1))
                forget(uc + (uintptr_t)(row / 2) * t.uv_stride + (uintptr_t)(x0 & ~1), (uint32_t)(sw + 1) & ~1u);
            last = row;
        }
        sync();
        for (int32_t i = 0; i < strip_h; i++) {
            const int32_t row = clamp(y + (strip_y + i) * h / (int32_t)dst_h, 0, fh - 1);
            const uint8_t *q = ys + (uintptr_t)row * t.y_stride + (uintptr_t)x0;
            uint8_t *to = out_y + (uint32_t)i * dst_w;
            uint32_t at = 0;

            for (uint32_t k = 0; k < dst_w; k++, at += step)
                to[k] = q[at >> 16];
            if (i & 1 || !out_uv)
                continue;
            q = us + (uintptr_t)(row / 2) * t.uv_stride;
            to = out_uv + (uint32_t)(i / 2) * dst_w;
            at = 0;
            for (uint32_t k = 0; k < dst_w; k += 2u, at += step * 2u) {
                int32_t c = (x0 + (int32_t)(at >> 16)) & ~1;

                if (c >= fw - 1)
                    c = (fw - 2) & ~1;
                to[k] = q[c];
                to[k + 1u] = q[c + 1];
            }
        }
        ok = NFP->tap.seq == seq;
    }
    ROM_UNLOCK(POOL_LOCK);
    (void)ROM_PRIORITY(0, NFP_PRIORITY);
    if (hold_us)
        *hold_us = (uint32_t)(now_us() - from);
    return ok;
}

/* ---- the second accelerator ---- */

#define CORE2_LOADED  UINT64_C(0x0A02E803EA)
#define CORE2_FAULT   UINT64_C(0x0A02E803EE)
#define CORE2_STATE   UINT64_C(0x0A02E7FA64)
#define CORE2_MAILBOX UINT64_C(0x0A02E80200)
#define CORE2_MANAGER UINT64_C(0x0A03BD1DE8)
#define POOL_BASE     UINT64_C(0x0A02E803E0)
#define FREE_SLOT     0xAF0000u                 /* 1.5 MiB of the pool that Nikon's software reserves and does not use */
#define FREE_BYTES    0x180000u
enum { AT_REQUEST = 0x100, AT_ANSWER = 0x140, AT_RUNTIME = 0x200, RUNTIME = 256, AT_MODEL = 0x1000 };
_Static_assert(AT_MODEL + NFP_EXAM_BYTES <= FREE_BYTES, "the examiner fits the free slot");
#define WORK_BYTES 3335872u                     /* of Nikon's networks on this accelerator; they keep nothing in it from one picture to the next */

static int mailbox_idle(void)
{
    return word_at(CORE2_MAILBOX) == 0xDEADBEEFu && word_at(CORE2_MAILBOX + 4u) == 0x10000000u && word_at(CORE2_MAILBOX + 8u) == 0xDEADBEEFu && word_at(CORE2_MAILBOX + 12u) == 0x10000000u;
}

static int core2_idle(void) { return byte_at(CORE2_LOADED) == 1u && !byte_at(CORE2_FAULT) && word_at(CORE2_STATE) == 2u && mailbox_idle(); }

/* Its address for the accelerator, 0: it does not see all of it. */
static uint32_t dsp_of(uint32_t window, uint64_t at, uint32_t bytes)
{
    uint32_t a = 0, b = 0;

    if (bytes < 64u || ROM_ARM2DSP(window, at, &a) || ROM_ARM2DSP(window, at + bytes - 64u, &b) || a < 0x40000000u || a & 63u || b != a + bytes - 64u)
        return 0;
    return a;
}

uint32_t z8_c2_hd_dsp_va(uint64_t at, uint32_t bytes) { return dsp_of(0x60u, at, bytes); }

/* The free slot: its address for the processor and for the accelerator. */
static uint64_t free_slot(uint32_t *dsp)
{
    const uint64_t pool = wide_at(POOL_BASE), at = pool + FREE_SLOT;

    if (pool < RAM_LOW || pool >= RAM_HIGH - 0x1000000u || pool & 0xFFFFu)
        return 0;
    *dsp = 0;
    for (uint32_t w = 0x48u; w <= 0x4Du && !*dsp; w++)
        *dsp = dsp_of(w, at, FREE_BYTES);
    if (!*dsp)
        *dsp = dsp_of(0x60u, at, FREE_BYTES);
    return *dsp ? at : 0;
}

/* A request that has not come back.  One from before the last start of the accelerator never will. */
static int flying(void)
{
    int n = 0;

    for (int i = 0; i < NFP_SLOTS; i++)
        if (NFP->slot[i].flying) {
            if (NFP->slot[i].epoch != NFP->epoch && core2_idle())
                NFP->slot[i].flying = 0;
            else
                n++;
        }
    return n;
}

static uint32_t crc32_of(uint32_t crc, const uint64_t *p, uint32_t bytes)
{
    for (uint32_t i = 0; i < bytes / 8u; i++)
        __asm__("crc32x %w0, %w0, %1" : "+r"(crc) : "r"(p[i]));
    return crc;
}

/* Copies the examiner to the free slot.  0: it is there, byte for byte. */
static int load_examiner(uint64_t slot)
{
    const uint64_t *from = (const uint64_t *)(uintptr_t)NFP_EXAM_IMAGE;
    const uint32_t *head = (const uint32_t *)(uintptr_t)NFP_EXAM_IMAGE;
    volatile uint64_t *to = (volatile uint64_t *)(uintptr_t)(slot + AT_MODEL);

    _Static_assert(NFP_EXAM_BYTES % 16u == 0, "whole words");
    if (head[0] != 0x55324342u || head[1] != 6u || head[2] != 0x400u || head[3] != NFP_EXAM_BYTES)
        return -1;
    for (uint32_t i = 0; i < NFP_EXAM_BYTES / 8u; i++)
        to[i] = from[i];
    (void)m1_rom_civac((void *)(uintptr_t)to, NFP_EXAM_BYTES);
    return ~crc32_of(~0u, (const uint64_t *)(uintptr_t)(slot + AT_MODEL + 0x400u), NFP_EXAM_BYTES - 0x400u) == head[5] ? 0 : -1;
}

/* Nothing in it is used; the bird code only wants to see one. */
volatile z8_bhaf_state_t *z8_c2_hd_state(void) { return NFP->quiesce || NFP->control.safe_bypass ? 0 : (volatile z8_bhaf_state_t *)&NFP->spare0; }
void z8_c2_hd_restore_slot29(volatile z8_bhaf_state_t *st) { (void)st; }

/* Puts the examiner in place and finds the work memory of the accelerator. */
int z8_c2_hd_open(volatile z8_bhaf_state_t *st, uint32_t model, uint32_t subj, uint64_t *work)
{
    const uint32_t epoch = NFP->epoch;
    uint64_t block = wide_at(CORE2_MANAGER), own, slot;
    uint32_t dsp;

    (void)st;
    (void)subj;
    if (block >= RAM_LOW + CACHED && block < RAM_HIGH + CACHED)
        block -= CACHED;
    if (!in_ram(block, 0x48u) || word_at(block) != 0x10800u || word_at(block + 0x40u) < WORK_BYTES + 0x58u)
        return -1;
    own = wide_at(block + 0x38u);
    if (own >= 0x40000000u && own < 0x80000000u)          /* the firmware has written the address for the accelerator over its own */
        own += UINT64_C(0x9C0000000);
    if (own >= RAM_LOW + CACHED && own < RAM_HIGH + CACHED)
        own -= CACHED;
    if (!in_ram(own & ~UINT64_C(7), WORK_BYTES + 0x58u))
        return -2;
    if (!NFP->exam.active || NFP->model_epoch != epoch) {
        NFP->exam.active = 0;
        if (flying() || !core2_idle())
            return -3;
        slot = free_slot(&dsp);
        if (!slot)
            return -4;
        if (load_examiner(slot)) {
            NFP->control.safe_bypass = 1u;          /* the image is damaged: birds are Nikon's from now on */
            return -5;
        }
        if (NFP->epoch != epoch)
            return -6;
        NFP->exam.arm = slot + AT_MODEL;
        NFP->exam.dsp = dsp + AT_MODEL;
        NFP->exam.model = model;
        NFP->model_epoch = epoch;
        sync();
        NFP->exam.active = 1u;
    }
    *work = (own + 0x18u + 63u) & ~UINT64_C(63);
    return 0;
}

/* From the firmware, whenever a request comes back. */
static void came_back(uint32_t code, void *request)
{
    struct nfp_slot *s = request;

    (void)code;
    __atomic_store_n(&s->done, 1u, __ATOMIC_RELEASE);
    __atomic_store_n(&s->flying, 0u, __ATOMIC_RELEASE);
}

enum { WENT_WELL, NOT_READY, FAILED, NO_ANSWER, NOT_SET_UP };

static int submit(uint64_t slot, uint32_t dsp, uint32_t epoch)
{
    Z8Xm6ReidReq *q = (Z8Xm6ReidReq *)(uintptr_t)(slot + AT_REQUEST);
    volatile Z8Xm6ReidResp *a = (volatile Z8Xm6ReidResp *)(uintptr_t)(slot + AT_ANSWER);
    volatile struct nfp_slot *s = NFP->slot + (NFP->seq + 1u) % NFP_SLOTS;
    volatile Z8Xm6Core2DspReq *r = (volatile Z8Xm6Core2DspReq *)s->request;
    uint64_t from;

    if (NFP->quiesce || NFP->epoch != epoch || s->flying || !core2_idle())
        return NOT_READY;
    q->seq = ++NFP->seq;
    clear((void *)(uintptr_t)(slot + AT_ANSWER), sizeof *a);
    (void)m1_rom_civac(q, sizeof *q + sizeof *a);
    clear((void *)(uintptr_t)r, sizeof *r);
    r->core_id = Z8_XM6_CORE2_ID;
    r->slot_id = Z8_XM6_CORE2_SLOT_REID;
    r->in_param = dsp + AT_REQUEST;
    r->out_param = dsp + AT_ANSWER;
    r->callback = came_back;
    r->dsp_status = 0xDEADBEEFu;
    s->epoch = epoch;
    s->done = 0;
    __atomic_store_n(&s->flying, 1u, __ATOMIC_RELEASE);
    sync();
    from = now_us();
    ROM_SUBMIT((Z8Xm6Core2DspReq *)(uintptr_t)r);
    while (!__atomic_load_n(&s->done, __ATOMIC_ACQUIRE)) {
        const uint64_t us = now_us() - from;

        if (NFP->epoch != epoch || us >= NFP_ANSWER_MS * 1000u) {
            const int again = NFP->epoch != epoch;

            ROM_CANCEL((Z8Xm6Core2DspReq *)(uintptr_t)r);          /* `flying` stays until it does come back, or until the accelerator has started anew */
            return again ? NOT_READY : NO_ANSWER;
        }
        if (us < 2000u)
            __asm__ volatile("yield");
        else
            (void)ROM_DELAY(1);
    }
    for (int i = 0; i < 4 && !mailbox_idle(); i++)
        (void)ROM_DELAY(1);
    (void)m1_rom_civac((void *)(uintptr_t)a, sizeof *a);
    if (r->dsp_status == Z8_XM6_REID_ERR_NEUPRO_INIT_REG)
        return NOT_SET_UP;
    return r->dsp_status == Z8_XM6_REID_STATUS_OK && a->magic == Z8_XM6_REID_RESP_MAGIC && a->seq == q->seq && a->status == Z8_XM6_REID_STATUS_OK && a->step_stage == 5u && !a->neupro_rc ? WENT_WELL : FAILED;
}

/* Runs one part of the examiner.  0: done. */
int z8_xm6_c2_dispatch_neupro_registry(uint32_t reg, uint32_t in, uint32_t out, uint32_t in_w, uint32_t in_h, uint32_t out_w, uint32_t out_h)
{
    const uint32_t first = Z8_XM6_REID_FLAG_INIT_RT | Z8_XM6_REID_FLAG_INIT_DEV, epoch = NFP->epoch;
    uint32_t dsp;
    uint64_t slot;
    int how = NOT_READY;

    if (!reg || !in || !out || NFP->model_epoch != epoch || flying() || !core2_idle() || !(slot = free_slot(&dsp)))
        return -1;
    for (int i = 0; i < 2; i++) {
        Z8Xm6ReidReq *q = (Z8Xm6ReidReq *)(uintptr_t)(slot + AT_REQUEST);
        const int anew = i || NFP->rt_epoch != epoch;

        clear(q, sizeof *q);
        q->magic = Z8_XM6_REID_REQ_MAGIC;
        q->version = Z8_XM6_REID_ABI_VERSION;
        q->opcode = Z8_XM6_REID_OP_RUN_NEUPRO_TASK;
        q->nonce = NFP->seq;
        q->flags = Z8_XM6_REID_FLAG_CHECK_VTABLE | Z8_XM6_REID_FLAG_AUTO_STRIDE | (anew ? first : 0u);
        q->registry_dsp_va = reg;
        q->runtime_obj_va = dsp + AT_RUNTIME;
        q->in_tensor_dsp_va = in;
        q->out_tensor_dsp_va = out;
        q->in_w = (uint16_t)in_w;
        q->in_h = (uint16_t)in_h;
        q->out_w = (uint16_t)out_w;
        q->out_h = (uint16_t)out_h;
        if (anew) {          /* the accelerator has started since: its software makes this object once more */
            clear((void *)(uintptr_t)(slot + AT_RUNTIME), RUNTIME);
            (void)m1_rom_civac((void *)(uintptr_t)(slot + AT_RUNTIME), RUNTIME);
        }
        how = submit(slot, dsp, epoch);
        if (how == WENT_WELL && anew)
            NFP->rt_epoch = epoch;
        if (how != NOT_SET_UP || anew)
            break;
    }
    if (how == WENT_WELL)
        NFP->bad = 0;
    else if (how != NOT_READY && ++NFP->bad >= NFP_BAD)
        NFP->control.safe_bypass = 1u;          /* it does not work on this camera: birds are Nikon's from now on */
    return how == WENT_WELL ? 0 : -2;
}

/* ---- the look of the examiner ---- */

static int crop_picture(void *user, z8_bhc_l0_snap_t *s)
{
    (void)user;
    return z8_fp_bird_snapshot_l0(&s->tap_seq, &s->l0_w, &s->l0_h, &s->cv_fid, &s->cv_w, &s->cv_h);
}

static int crop_strip(void *user, uint32_t seq, int32_t x, int32_t y, int32_t w, int32_t h, uint32_t dst_w, uint32_t dst_h, int32_t strip_y, int32_t strip_h, uint8_t *out_y, uint8_t *out_uv, uint32_t *hold_us)
{
    (void)user;
    return z8_fp_bird_copy_strip_nv12_hd(seq, x, y, w, h, dst_w, dst_h, strip_y, strip_h, out_y, out_uv, hold_us);
}

static void crop_flush(void *user, void *at, uint32_t bytes)
{
    (void)user;
    (void)m1_rom_civac(at, bytes);
}

int z8_c2_hd_crop(volatile z8_bhaf_state_t *st, int32_t x0, int32_t y0, int32_t w, int32_t h, uint32_t in_w, uint32_t in_h, uint8_t *dst, z8_bhc_result_t *res)
{
    const z8_hd_crop_ops_t ops = { .snapshot_l0 = crop_picture, .copy_strip_nv12 = crop_strip, .dcache_civac = crop_flush };
    const z8_bhc_req_t q = { .cv_x0 = x0, .cv_y0 = y0, .cv_w = w, .cv_h = h, .dst_w = in_w, .dst_h = in_h,
                             .strip_h = in_w >= 576u ? Z8_BHC_ALT_STRIP_H : Z8_BHC_DEFAULT_STRIP_H, .max_retries = Z8_BHC_MAX_RETRIES };
    uint8_t *strip = z8_fp_bird_get_strip_scratch();

    (void)st;
    return strip && z8_hd_crop_frame(&ops, &q, strip, Z8_BHC_A1A_WS_BYTES, dst, res) == Z8_BHC_OK;
}

/* ---- the worker ---- */

/* CPU 1.  Made once, when the camera first looks for birds in photo mode, and never ended. */
void nfp_bird_worker(void *context)
{
    (void)context;
    for (;;) {
        const uint32_t ms = z8_bird_af_turn();

        (void)ROM_DELAY(ms ? ms : NFP_IDLE_MS);
        NFP->quiesce = (int32_t)(nfp_ms() - NFP->tap.ms) > NFP_NO_VIEW_MS;          /* standby, playback, a long exposure: the stock logic, until pictures come again */
    }
}
