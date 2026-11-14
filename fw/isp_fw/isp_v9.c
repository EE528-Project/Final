/* ==========================================================================
 * isp_v9.c  -  V9 (ROBUST mode) location candidates and selection (P5)
 *              SPEC/02-algorithm.md 3.5. Rules: isp_v9.h
 *
 * Written for the slow P03 core: block means once per scale, the guard
 * medians unrolled (2, 3 or 4 values: sum - min - max), one sort of 16.
 * ========================================================================== */
#include "isp_v9.h"

static inline __attribute__((always_inline)) int32_t mn(int32_t a, int32_t b) { return a < b ? a : b; }
static inline __attribute__((always_inline)) int32_t mx(int32_t a, int32_t b) { return a > b ? a : b; }

static inline __attribute__((always_inline)) int32_t med2(int32_t a, int32_t b)
{
    return (a + b) >> 1;                        /* arithmetic shift = floor (02-alg 2) */
}

static inline __attribute__((always_inline)) int32_t med3(int32_t a, int32_t b, int32_t c)
{
    return a + b + c - mn(mn(a, b), c) - mx(mx(a, b), c);
}

static inline __attribute__((always_inline)) int32_t med4(int32_t a, int32_t b, int32_t c, int32_t d)
{
    int32_t lo = mn(mn(a, b), mn(c, d)), hi = mx(mx(a, b), mx(c, d));
    return (a + b + c + d - lo - hi) >> 1;      /* the two middle values summed, >> 1 */
}

/* loc[i] = med(M[i-2], M[i-1], M[i+1], M[i+2] inside 0..n-1), n = 4, 8 or 16 */
static void guard_med(const int32_t *M, uint32_t n, int32_t *loc)
{
    uint32_t i;
    loc[0] = med2(M[1], M[2]);
    loc[1] = med3(M[0], M[2], M[3]);
    for (i = 2; i + 2 < n; i++)
        loc[i] = med4(M[i - 2], M[i - 1], M[i + 1], M[i + 2]);
    loc[n - 2] = med3(M[n - 4], M[n - 3], M[n - 1]);
    loc[n - 1] = med2(M[n - 3], M[n - 2]);
}

/* median of 16: (8th + 9th smallest) >> 1 */
static int32_t med16(const int32_t *m)
{
    int32_t s[ISP_V9_NBLK];
    uint32_t i, k;
    for (i = 0; i < ISP_V9_NBLK; i++) {         /* insertion sort */
        int32_t v = m[i];
        k = i;
        while (k > 0 && s[k - 1] > v) {
            s[k] = s[k - 1];
            k--;
        }
        s[k] = v;
    }
    return (s[ISP_V9_NBLK / 2 - 1] + s[ISP_V9_NBLK / 2]) >> 1;
}

void v9_locations(const int32_t *B, v9_loc_t *o)
{
    int32_t M1[16], M2[8], M4[4], s2[8];
    uint32_t i;

    for (i = 0; i < 8; i++)
        s2[i] = B[2 * i] + B[2 * i + 1];
    for (i = 0; i < 16; i++)
        M1[i] = B[i] >> ISP_V9_BLK_LOG2;                        /* 128: >> 7 */
    for (i = 0; i < 8; i++)
        M2[i] = s2[i] >> (ISP_V9_BLK_LOG2 + 1);                 /* 256: >> 8 */
    for (i = 0; i < 4; i++)
        M4[i] = (s2[2 * i] + s2[2 * i + 1]) >> (ISP_V9_BLK_LOG2 + 2);   /* 512: >> 9 */
    guard_med(M4, 4, o->l4);
    guard_med(M2, 8, o->l2);
    guard_med(M1, 16, o->l1);
    o->page = med16(M1);
}

void v9_tables(const int32_t *B, int32_t L[ISP_V9_NCAND][ISP_V9_NBLK])
{
    v9_loc_t o;
    uint32_t b;
    v9_locations(B, &o);
    for (b = 0; b < ISP_V9_NBLK; b++) {
        L[0][b] = 0;
        L[1][b] = o.page;
        L[2][b] = o.l4[b >> 2];
        L[3][b] = o.l2[b >> 1];
        L[4][b] = o.l1[b];
    }
}

uint32_t v9_select(const uint32_t *S)
{
    uint32_t c, best = 0;
    for (c = 1; c < ISP_V9_NCAND; c++)
        if (S[c] < S[best])
            best = c;
    return best;
}
