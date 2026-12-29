/* SPDX-License-Identifier: GPL-3.0-only */
/* A patch that is followed from picture to picture. */
#include <arm_neon.h>
#include "bird_inside.h"

enum { BITS = 22 };
enum { BORDER = (AREA - PATCH) / 2, STRAY = 10 };          /* samples, 24 to the patch: from the corner of the area to its middle; how far from there it is looked for.  Of the matches farther off, three in four were something else, of the nearer ones two in a hundred. */

/* The weights of one sample, a triangle as wide as a sample is large; hands back the first pixel.  Their number is a multiple of `by`. */
static int taps(double from, double pitch, int i, int size, int by, int *weight, int *n)
{
    double wide = max2(pitch, 1), at = clip(from + (i + .5) * pitch, 0.0, (double)size - 1e-6), sum = 0;
    int low = imax((int)(at - wide + .5), 0);
    int raw = imin(imin((int)(at + wide + .5), size) - low, TAPS);
    double taken[TAPS];

    *n = imax((imax(raw, 1) + by - 1) / by * by, by);
    if (*n > size)
        *n = size / by * by;
    low = iclip(low, 0, size - *n);
    for (int k = 0; k < *n; k++) {
        double w = max2(1 - mag((k + low - at + .5) / wide), 0);

        taken[k] = w;
        sum += w;
    }
    for (int k = 0; k < *n; k++)          /* one pass: the second one worked the weights out again */
        weight[k] = sum > 0 ? (int)(taken[k] / sum * (1 << BITS) + .5) : (k == 0 ? (1 << BITS) : 0);
    return low;
}

static inline int rounded(int v) { return iclip((v + (1 << (BITS - 1))) >> BITS, 0, 255); }

/*
 * Loads and stores in assembly.  Under -mstrict-align the intrinsics come out as single bytes wherever the
 * compiler cannot tell that an address is aligned, and a row of a picture begins anywhere.  These ask for no
 * more than the alignment of their elements: four bytes for four 32-bit weights, none for bytes.
 */
static inline int32x4_t load4(const int *p)
{
    int32x4_t v;

    __asm__("ld1 {%0.4s}, [%1]" : "=w"(v) : "r"(p) : "memory");
    return v;
}

static inline uint8x8_t load8(const unsigned char *p)
{
    uint8x8_t v;

    __asm__("ld1 {%0.8b}, [%1]" : "=w"(v) : "r"(p) : "memory");
    return v;
}

static inline void store8(unsigned char *p, uint8x8_t v)
{
    __asm__("st1 {%0.8b}, [%1]" :: "w"(v), "r"(p) : "memory");
}

/* A row of the plane in n samples; the weights come in fours. */
static void squeeze(const unsigned char *in, int n, int (*weight)[TAPS], const int *from, const int *len, unsigned char *out)
{
    for (int i = 0; i < n; i++) {
        const unsigned char *src = in + from[i];
        const int *wt = weight[i];
        int32x4_t sum = vdupq_n_s32(0);
        int k = 0;

        for (; k + 8 <= len[i]; k += 8) {          /* eight at a time where eight samples are left */
            uint16x8_t px = vmovl_u8(load8(src + k));

            sum = vmlaq_s32(sum, vreinterpretq_s32_u32(vmovl_u16(vget_low_u16(px))), load4(wt + k));
            sum = vmlaq_s32(sum, vreinterpretq_s32_u32(vmovl_high_u16(px)), load4(wt + k + 4));
        }
        for (; k < len[i]; k += 4) {
            unsigned int four;

            __builtin_memcpy(&four, src + k, 4);
            sum = vmlaq_s32(sum, vreinterpretq_s32_u32(vmovl_u16(vget_low_u16(vmovl_u8(vcreate_u8(four))))), load4(wt + k));
        }
        out[i] = rounded(vaddvq_s32(sum));
    }
}

/* n x n samples of the square of half width `half` px (of 384) around a place; n is a multiple of eight. */
PIXELS static void cut(struct bird_patch *p, const struct bird_plane *v, struct bird_point at, double half, int n, unsigned char *out)
{
    int down[TAPS], from[AREA], len[AREA], held[TAPS];
    int32x4_t sum[AREA / 4];          /* the sums of the samples, four to a vector */
    double fx = v->sx / 384, fy = v->sy / 256;
    float x0 = (float)((at.x * 384 - half) * fx + v->x0), x1 = (float)((at.x * 384 + half) * fx + v->x0), y0 = (float)((at.y * 256 - half) * fy + v->y0), y1 = (float)((at.y * 256 + half) * fy + v->y0);

    for (int i = 0; i < n; i++)
        from[i] = taps(x0, (double)(x1 - x0) / n, i, v->w, 4, p->weight[i], len + i);
    for (int r = 0; r < TAPS; r++)
        held[r] = -1;
    for (int j = 0; j < n; j++) {
        int rows, top = taps(y0, (double)(y1 - y0) / n, j, v->h, 1, down, &rows);

        for (int i = 0; i < n >> 2; i++)
            sum[i] = vdupq_n_s32(0);
        for (int r = 0; r < rows; r++) {
            int at_row = (top + r) % TAPS;
            const unsigned char *in = p->line[at_row];
            const int32x4_t w = vdupq_n_s32(down[r]);

            if (held[at_row] != top + r) {          /* else the last samples had this row too */
                held[at_row] = top + r;
                squeeze(v->y + (long)(top + r) * v->stride, n, p->weight, from, len, p->line[at_row]);
            }
            for (int i = 0; i < n; i += 8) {
                uint16x8_t x = vmovl_u8(load8(in + i));

                sum[i >> 2] = vmlaq_s32(sum[i >> 2], vreinterpretq_s32_u32(vmovl_u16(vget_low_u16(x))), w);
                sum[(i >> 2) + 1] = vmlaq_s32(sum[(i >> 2) + 1], vreinterpretq_s32_u32(vmovl_high_u16(x)), w);
            }
        }
        for (int i = 0; i < n; i += 8) {          /* rounded and cut to a byte, eight at a time */
            int32x4_t first = vshrq_n_s32(vaddq_s32(sum[i >> 2], vdupq_n_s32(1 << (BITS - 1))), BITS);
            int32x4_t second = vshrq_n_s32(vaddq_s32(sum[(i >> 2) + 1], vdupq_n_s32(1 << (BITS - 1))), BITS);

            store8(out, vqmovun_s16(vcombine_s16(vqmovn_s32(first), vqmovn_s32(second))));
            out += 8;
        }
    }
}

static struct bird_point inside(struct bird_point p) { return (struct bird_point){ clip(p.x, 0, 1), clip(p.y, 0, 1) }; }

/* Keeps the patch around a place of this picture; `size` is that of the head, a fraction of the width. */
void bird_patch_cut(struct bird_patch *p, const struct bird_plane *v, struct bird_point at, double size)
{
    p->half = clip(size * 384 / 2, 3, 60);
    cut(p, v, inside(at), p->half, PATCH, p->t);
}

/* Where the patch is in this picture, and how well it fits: searched close around its place and around the place where its last step leads. */
PIXELS double bird_patch_find(struct bird_patch *p, const struct bird_plane *v, struct bird_point at, struct bird_point way, struct bird_point *to)
{
    const long n = PATCH * PATCH;
    long st = 0, vt = 0;
    double best = -9;

    for (int i = 0; i < n; i++) {
        st += p->t[i];
        vt += p->t[i] * p->t[i];
    }
    vt = n * vt - st * st;
    vt = vt < n * n ? n * n : vt;          /* a grey of scatter at least */
    for (int still = max2(mag(way.x), mag(way.y)) <= 1e-4; still < 2; still++) {
        struct bird_point mid_of = inside(still ? at : (struct bird_point){ at.x + way.x, at.y + way.y });
        int one[AREA], two[AREA];

        cut(p, v, mid_of, p->half * AREA / PATCH, AREA, p->area);
        for (int x = 0; x < AREA; x++)
            one[x] = two[x] = 0;
        for (int y = -PATCH; y <= AREA - PATCH; y++) {
            long s = 0, q = 0;

            for (int x = 0; x < AREA; x++) {
                int a = y + PATCH - 1 >= 0 && y > -PATCH ? p->area[(y + PATCH - 1) * AREA + x] : 0, b = y > 0 ? p->area[(y - 1) * AREA + x] : 0;

                one[x] += a - b;
                two[x] += a * a - b * b;
            }
            for (int x = 0; x < PATCH - 1; x++) {
                s += one[x];
                q += two[x];
            }
            for (int x = 0; y >= 0 && x <= AREA - PATCH; x++) {
                const unsigned char *in = p->area + y * AREA;
                uint32x4_t sum = vdupq_n_u32(0);
                double r;
                long c, d;

                s += one[x + PATCH - 1] - (x ? one[x - 1] : 0);
                q += two[x + PATCH - 1] - (x ? two[x - 1] : 0);
                if ((x - BORDER) * (x - BORDER) + (y - BORDER) * (y - BORDER) > STRAY * STRAY)
                    continue;
                for (int j = 0; j < PATCH; j++) {
                    uint8x8x3_t a = vld1_u8_x3(p->t + j * PATCH), b = vld1_u8_x3(in + j * AREA + x);

                    sum = vpadalq_u16(sum, vmull_u8(a.val[0], b.val[0]));
                    sum = vpadalq_u16(sum, vmull_u8(a.val[1], b.val[1]));
                    sum = vpadalq_u16(sum, vmull_u8(a.val[2], b.val[2]));
                }
                c = n * vaddvq_u32(sum) - s * st;
                d = n * q - s * s;
                r = (double)c / root((double)(d < n * n ? n * n : d) * (double)vt);
                if (r > best) {
                    best = r;
                    *to = (struct bird_point){ mid_of.x + (x - BORDER) * p->half * 2 / PATCH / 384, mid_of.y + (y - BORDER) * p->half * 2 / PATCH / 256 };
                }
            }
        }
    }
    return best;
}
