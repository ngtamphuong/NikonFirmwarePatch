/* SPDX-License-Identifier: GPL-3.0-only */
/* Boxes and the few functions that the bird code needs.  No libm. */
#ifndef BIRD_MATH_H
#define BIRD_MATH_H

#include "bird.h"

/* A compiler optimisation, not part of what the code does.  OPT_PRESERVE_ALL is clang's preserve_all on AArch64, and nothing
 * with other compilers.  A function marked with it keeps x19 to x28, x9 to x15 and v8 to v31 itself, all 128 bits of v8 to
 * v15, so the callers, which call small helpers in loops, hold more in registers.  The results are the same either way. */
/* NikonFirmwarePatch, 2026-12-29: always nothing here.  Built with it by Apple clang 21 at -Oz, upstream's own tests crash. */
#define OPT_PRESERVE_ALL

static inline OPT_PRESERVE_ALL double max2(double a, double b) { return b > a ? b : a; }
static inline OPT_PRESERVE_ALL double min2(double a, double b) { return b < a ? b : a; }
static inline OPT_PRESERVE_ALL double clip(double a, double low, double high) { return min2(max2(a, low), high); }
static inline OPT_PRESERVE_ALL int imax(int a, int b) { return b > a ? b : a; }
static inline OPT_PRESERVE_ALL int imin(int a, int b) { return b < a ? b : a; }
static inline OPT_PRESERVE_ALL int iclip(int a, int low, int high) { return imin(imax(a, low), high); }
static inline OPT_PRESERVE_ALL double mag(double a) { return __builtin_fabs(a); }
static inline OPT_PRESERVE_ALL double root(double a) { return __builtin_sqrt(a); }          /* one instruction */
static inline OPT_PRESERVE_ALL double hyp(double x, double y) { return root(x * x + y * y); }

/* 1 / n: a division takes as long as thirty other instructions. */
static const double PART[22] = { 0, 1, 1. / 2, 1. / 3, 1. / 4, 1. / 5, 1. / 6, 1. / 7, 1. / 8, 1. / 9, 1. / 10, 1. / 11, 1. / 12, 1. / 13, 1. / 14, 1. / 15, 1. / 16, 1. / 17, 1. / 18, 1. / 19, 1. / 20, 1. / 21 };

/* Natural logarithm of x > 0. */
static inline OPT_PRESERVE_ALL double ln(double x)
{
    union { double d; unsigned long u; } v = { x };
    long e = (long)(v.u >> 52) - 1023;
    double t, q, s = 0;

    v.u = (v.u & 0xFFFFFFFFFFFFFul) | 1023ul << 52;
    if (v.d > 1.4142135623730951) {
        v.d /= 2;
        e++;
    }
    t = (v.d - 1) / (v.d + 1);
    q = t * t;
    for (int k = 21; k > 0; k -= 2)
        s = s * q + PART[k];
    return 2 * t * s + (double)e * 0.6931471805599453;
}

static inline OPT_PRESERVE_ALL double log_2(double x) { return ln(x) / 0.6931471805599453; }

/* e to the power of x; 0 below -700, clamped above 700 (never overflows IEEE-754 exponent). */
static inline OPT_PRESERVE_ALL double ex(double x)
{
    union { unsigned long u; double d; } v;
    double r, s = 1;
    long k;

    if (!(x >= -700.0))
        return 0.0;
    if (x > 700.0)
        return 0x1p1020;
    k = (long)(x / 0.6931471805599453 + (x < 0 ? -0.5 : 0.5));
    r = x - (double)k * 0.6931471805599453;
    for (int i = 13; i > 0; i--)
        s = 1 + s * r * PART[i];
    v.u = (unsigned long)(k + 1023) << 52;
    return s * v.d;
}

/* Logistic sigmoid 1 / (1 + e^-x); 0 at or below -700, 1 at or above +700. */
static inline OPT_PRESERVE_ALL double share(double x)
{
    if (!(x > -700.0))
        return 0.0;
    if (x >= 700.0)
        return 1.0;
    return 1.0 / (1.0 + ex(-x));
}

/* Boxes are fractions of the picture (aspect = fw / fh); lengths are fractions of its width. */
static inline OPT_PRESERVE_ALL struct bird_point mid(struct bird_box b) { return (struct bird_point){ (b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2 }; }
static inline OPT_PRESERVE_ALL double ext(struct bird_box b, double asp) { return max2(b.x1 - b.x0, (b.y1 - b.y0) / asp); }
static inline OPT_PRESERVE_ALL double far(struct bird_point a, struct bird_point b, double asp) { return hyp(a.x - b.x, (a.y - b.y) / asp); }
static inline OPT_PRESERVE_ALL double dist(struct bird_box a, struct bird_box b, double asp) { return far(mid(a), mid(b), asp); }

static inline OPT_PRESERVE_ALL struct bird_box shifted(struct bird_box b, double x, double y)
{
    return (struct bird_box){ b.x0 + x, b.y0 + y, b.x1 + x, b.y1 + y };
}

static inline OPT_PRESERVE_ALL double iou(struct bird_box a, struct bird_box b)
{
    double i = max2(0, min2(a.x1, b.x1) - max2(a.x0, b.x0)) * max2(0, min2(a.y1, b.y1) - max2(a.y0, b.y0));

    return i / ((a.x1 - a.x0) * (a.y1 - a.y0) + (b.x1 - b.x0) * (b.y1 - b.y0) - i + 1e-12);
}

/* The point lies in the box, which is larger by the share g on every side. */
static inline OPT_PRESERVE_ALL int has(struct bird_box b, struct bird_point p, double g)
{
    double w = b.x1 - b.x0, h = b.y1 - b.y0;

    return b.x0 - g * w <= p.x && p.x <= b.x1 + g * w && b.y0 - g * h <= p.y && p.y <= b.y1 + g * h;
}

/* The box, larger by the share g on every side. */
static inline OPT_PRESERVE_ALL struct bird_box wider(struct bird_box b, double g)
{
    double w = b.x1 - b.x0, h = b.y1 - b.y0;

    return (struct bird_box){ b.x0 - g * w, b.y0 - g * h, b.x1 + g * w, b.y1 + g * h };
}

static inline OPT_PRESERVE_ALL int within(struct bird_box b, struct bird_point p) { return b.x0 < p.x && p.x < b.x1 && b.y0 < p.y && p.y < b.y1; }

/* Two hits of one thing. */
static inline OPT_PRESERVE_ALL int same_place(struct bird_box a, struct bird_box b, double asp)
{
    return iou(a, b) > .25 || dist(a, b, asp) < .6 * max2(ext(a, asp), ext(b, asp));
}

/* How much two lengths differ: half the logarithm of their ratio. */
static inline OPT_PRESERVE_ALL double fold(double a, double b) { return .5 * mag(ln(max2(a, 1e-4) / b)); }

#endif
