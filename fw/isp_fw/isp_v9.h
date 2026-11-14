/* ==========================================================================
 * isp_v9.h  -  V9 (ROBUST mode) location candidates and selection (P5)
 *              SPEC/02-algorithm.md 3.5 (Q13)
 *
 * Shared by SW_ISP and HW_ISP, like tau_from_sum (one implementation, so the
 * two paths cannot differ). Integer only: shifts, adds, compares (no division,
 * no mulh: the P03 core has no divider and a wrong mulh, see check_image.py).
 *
 * Per page, from the 16 block sums B[b] (b = 0..15, 128 samples each):
 *   M_r[i]   = (B[r*i] + ... + B[r*i + r - 1]) >> (7 + log2 r)    r = 4, 2, 1
 *   loc_r[i] = med( M_r[i + d] for d = -2, -1, +1, +2 inside the page )
 *   P        = med( M_1[0..15] )
 *   L[0][b] = 0, L[1][b] = P, L[2][b] = loc_4[b >> 2], L[3][b] = loc_2[b >> 1],
 *   L[4][b] = loc_1[b]
 *   med(v)   = middle value for an odd count, (two middle values) >> 1 for an even one
 * Selection: the smallest c with S[c] = min(S), S[c] = sum over the page of |y - L[c][b]|.
 * ========================================================================== */
#ifndef ISP_V9_H_
#define ISP_V9_H_

#ifdef ISP_HOST_TEST
#include <stdint.h>
#else
#include "types.h"
#endif
#include "isp_defs.h"

/* the locations of one page, compact: L_1 = page, L_2 = l4[b >> 2],
 * L_3 = l2[b >> 1], L_4 = l1[b] (L_0 = 0) */
typedef struct {
    int32_t page;
    int32_t l4[4];             /* 512-sample blocks */
    int32_t l2[8];             /* 256 */
    int32_t l1[16];            /* 128 */
} v9_loc_t;

/* B[ISP_V9_NBLK] (block sums of a page) -> the candidate locations */
void v9_locations(const int32_t *B, v9_loc_t *o);

/* L_c[b] from the compact form */
static inline int32_t v9_loc(const v9_loc_t *o, uint32_t c, uint32_t b)
{
    switch (c) {
    case 1:  return o->page;
    case 2:  return o->l4[b >> 2];
    case 3:  return o->l2[b >> 1];
    case 4:  return o->l1[b];
    default: return 0;
    }
}

/* full table L[c][b] (tests; the firmware uses the compact form) */
void v9_tables(const int32_t *B, int32_t L[ISP_V9_NCAND][ISP_V9_NBLK]);

/* index of the smallest S[c]; the lowest index wins a tie */
uint32_t v9_select(const uint32_t *S);

#endif
