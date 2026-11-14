/* ==========================================================================
 * test_isp_sw.c  -  P5 T5.2 pre-check on the PC (SPEC/parts/P5):
 *   build fw/isp_fw/isp_sw.c with the host gcc, run it on vectors/<SET>/samples.bin
 *   and compare with the Golden expected files (I8 3):
 *     expected_<MODE>_<P>_0_<N>.csv        page,pos,peak  (report order)
 *     expected_<MODE>_<P>_0_<N>_pages.csv  page,sum,tau,n_events,drop
 *   for every setting in I8 2 (+ the FIXED tau = 0 and ROBUST K = 1 drop vectors).
 *   ROBUST (V9, 02-algorithm 3.5): the pages file also has the chosen candidate
 *   (cand), which is compared too.
 *
 *   make -C fw/isp_fw/test_host            (needs: cd host && python -m isp.gen
 *                                                      && python -m isp.golden --all)
 * The page loop below is the same as the firmware SW_ISP loop in main.c:
 * history zero at request start, one page in the buffer, sw_carry between pages.
 * ========================================================================== */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "isp_sw.h"
#include "isp_v9.h"

#define NSAMP (ISP_FLASH_PAGES * ISP_PAGE_SAMPLES)

static int16_t samples[NSAMP];
static int16_t coef[ISP_NTAPS];
static int16_t xbuf[SW_BUF_LEN];
static int32_t ybuf[ISP_PAGE_SAMPLES];

typedef struct { int page; uint32_t pos; int32_t peak; } row_t;

static int load_samples(const char *dir, const char *set)
{
    char fn[512];
    FILE *f;
    snprintf(fn, sizeof fn, "%s/%s/samples.bin", dir, set);
    f = fopen(fn, "rb");
    if (!f) { fprintf(stderr, "cannot open %s\n", fn); return -1; }
    if (fread(samples, sizeof(int16_t), NSAMP, f) != NSAMP) { fclose(f); return -1; }
    fclose(f);                                    /* host is little-endian like I7 */
    snprintf(fn, sizeof fn, "%s/%s/coef.txt", dir, set);
    f = fopen(fn, "r");
    if (!f) { fprintf(stderr, "cannot open %s\n", fn); return -1; }
    for (int i = 0; i < ISP_NTAPS; i++) {
        int v;
        if (fscanf(f, "%d", &v) != 1) { fclose(f); return -1; }
        coef[i] = (int16_t)v;
    }
    fclose(f);
    return 0;
}

static int read_tau_fixed(const char *dir, const char *set)
{
    char fn[512], buf[4096];
    snprintf(fn, sizeof fn, "%s/%s/meta.json", dir, set);
    FILE *f = fopen(fn, "r");
    if (!f) return -1;
    size_t n = fread(buf, 1, sizeof buf - 1, f);
    fclose(f);
    buf[n] = 0;
    char *p = strstr(buf, "\"tau_fixed\"");
    if (!p) return -1;
    p = strchr(p, ':');
    return p ? atoi(p + 1) : -1;
}

/* run one request like the firmware; returns 0 when everything matches */
static int run(const char *dir, const char *set, int mode, int P, int npages, int verbose)
{
    char stem[128], fn[512], line[256];
    snprintf(stem, sizeof stem, "expected_%s_%c%d_0_%d",
             mode == ISP_MODE_ADAPTIVE ? "ADAPTIVE" : mode == ISP_MODE_ROBUST ? "ROBUST" : "FIXED",
             mode == ISP_MODE_FIXED ? 'T' : 'K', P, npages);

    /* expected events */
    static row_t exp[16384];
    int nexp = 0;
    snprintf(fn, sizeof fn, "%s/%s/%s.csv", dir, set, stem);
    FILE *f = fopen(fn, "r");
    if (!f) { printf("SKIP %s (no file)\n", stem); return 0; }
    if (!fgets(line, sizeof line, f)) { fclose(f); return 1; }
    while (fgets(line, sizeof line, f)) {
        long a, b, c;
        if (sscanf(line, "%ld,%ld,%ld", &a, &b, &c) == 3) {
            exp[nexp].page = (int)a; exp[nexp].pos = (uint32_t)b; exp[nexp].peak = (int32_t)c;
            nexp++;
        }
    }
    fclose(f);
    /* expected per page */
    long esum[64], etau[64], enev[64], edrop[64], ecand[64];
    int np = 0;
    snprintf(fn, sizeof fn, "%s/%s/%s_pages.csv", dir, set, stem);
    f = fopen(fn, "r");
    if (!f || !fgets(line, sizeof line, f)) { printf("FAIL %s: no pages file\n", stem); return 1; }
    while (fgets(line, sizeof line, f) && np < 64) {
        long pg;
        ecand[np] = 0;                            /* ROBUST files: 6th column = cand */
        if (sscanf(line, "%ld,%ld,%ld,%ld,%ld,%ld", &pg, &esum[np], &etau[np], &enev[np],
                   &edrop[np], &ecand[np]) >= 5)
            np++;
    }
    fclose(f);

    /* firmware-style page loop */
    sw_ctx_t c;
    int16_t *x = xbuf + SW_XPAD;
    int errors = 0, ei = 0;
    uint32_t drop_total = 0;
    sw_begin(&c, coef, mode, (uint16_t)(mode == ISP_MODE_FIXED ? 0 : P),
             mode == ISP_MODE_FIXED ? P : 0, ybuf, xbuf);
    for (int j = 0; j < npages; j++) {
        memcpy(x, samples + (size_t)j * ISP_PAGE_SAMPLES, ISP_PAGE_BYTES);   /* "flash read" */
        sw_detect_page(x, (uint32_t)j, &c, j == npages - 1);
        sw_carry(x);
        if (c.sum != (uint32_t)esum[j] || c.tau_used != (uint32_t)etau[j] ||
            c.nev != (uint32_t)enev[j] || c.drop != (uint32_t)edrop[j] ||
            c.cand != (uint32_t)ecand[j]) {
            if (errors++ < 5)
                printf("  page %d: sum %u/%ld tau %u/%ld nev %u/%ld drop %u/%ld cand %u/%ld\n", j,
                       c.sum, esum[j], c.tau_used, etau[j], c.nev, enev[j], c.drop, edrop[j],
                       c.cand, ecand[j]);
        }
        for (uint32_t e = 0; e < c.nev; e++, ei++) {
            if (ei >= nexp || exp[ei].page != j || exp[ei].pos != c.ev[e].pos ||
                exp[ei].peak != c.ev[e].peak) {
                if (errors++ < 5)
                    printf("  event %d: got (%d,%u,%d)\n", ei, j, c.ev[e].pos, c.ev[e].peak);
            }
        }
        drop_total += c.drop;
    }
    if (ei != nexp) { errors++; printf("  event count %d, expected %d\n", ei, nexp); }
    printf("%s %s/%s : %d events, drop %u\n", errors ? "FAIL" : "PASS", set, stem, ei, drop_total);
    (void)verbose;
    return errors != 0;
}

int main(int argc, char **argv)
{
    const char *dir = argc > 1 ? argv[1] : "../../../vectors";
    static const int Ks[] = {642, 802, 963, 1123, 1283, 1444, 1604};
    static const int Ns[] = {64, 8, 4, 1};
    static const char *sets[] = {"STAT", "NONSTAT"};
    int fails = 0, runs = 0;

    for (int s = 0; s < 2; s++) {
        if (load_samples(dir, sets[s])) { printf("FATAL: vectors for %s\n", sets[s]); return 2; }
        int tauf = read_tau_fixed(dir, sets[s]);
        for (int n = 0; n < 4; n++) {
            for (int k = 0; k < 7; k++, runs++)
                fails += run(dir, sets[s], ISP_MODE_ADAPTIVE, Ks[k], Ns[n], 0);
            fails += run(dir, sets[s], ISP_MODE_FIXED, tauf, Ns[n], 0); runs++;
        }
        fails += run(dir, sets[s], ISP_MODE_FIXED, 0, 1, 0); runs++;
        fails += run(dir, sets[s], ISP_MODE_FIXED, 0, 4, 0); runs++;
        for (int n = 0; n < 4; n++)                 /* ROBUST (V9, 02-algorithm 3.5) */
            for (int k = 0; k < 7; k++, runs++)
                fails += run(dir, sets[s], ISP_MODE_ROBUST, Ks[k], Ns[n], 0);
        fails += run(dir, sets[s], ISP_MODE_ROBUST, 1, 1, 0); runs++;   /* drop path */
        fails += run(dir, sets[s], ISP_MODE_ROBUST, 1, 4, 0); runs++;
    }
    /* v9_tables / v9_select spot checks (02-algorithm 3.5 rules, by hand; the same
     * numbers as host/tests/test_golden.py test_robust_rules_by_hand):
     * B = 128 * {16 means}; page median, guard medians at the edges and inside */
    {
        static const int32_t m[ISP_V9_NBLK] = {10, -20, 30, 40, -50, 60, 70, 80,
                                               -90, 100, 110, 120, 130, -140, 150, 160};
        int32_t B[ISP_V9_NBLK], L[ISP_V9_NCAND][ISP_V9_NBLK];
        for (int b = 0; b < ISP_V9_NBLK; b++) B[b] = m[b] * 128;
        v9_tables(B, L);
        /* page: sorted 8th, 9th = 60, 70 -> 65. c4 b=0: neighbours {-20, 30} -> 5;
         * b=1: {10, 30, 40} -> 30; b=5: {40, -50, 70, 80} -> (40 + 70) >> 1 = 55.
         * c2 (512): means {(10-20+30+40)/4=15, (−50+60+70+80)/4=40, (−90+100+110+120)/4=60,
         *                  (130-140+150+160)/4=75}; block 0: {40, 60} -> 50 */
        static const uint32_t S1[ISP_V9_NCAND] = {5, 3, 3, 9, 4};
        if (L[1][0] != 65 || L[4][0] != 5 || L[4][1] != 30 || L[4][5] != 55 ||
            L[2][0] != 50 || L[0][7] != 0 || v9_select(S1) != 1) {
            printf("FAIL v9 spot checks: page %d c4 %d %d %d c2 %d\n",
                   L[1][0], L[4][0], L[4][1], L[4][5], L[2][0]);
            fails++;
        }
    }
    /* tau_from_sum spot checks against 02-algorithm 3.3 */
    if (tau_from_sum(417476, 1283) != 1017 || tau_from_sum(0, 1283) != 0 ||
        tau_from_sum((1u << 27) - 1, 0xFFFF) != ((0xFFFFu * (((1u << 27) - 1) >> 11)) >> 8) ||
        tau_from_sum(2048u * 65534u, 0xFFFF) != (uint32_t)((0xFFFFull * 65534u) >> 8)) {
        printf("FAIL tau_from_sum spot checks\n");
        fails++;
    }
    printf("TOTAL: %d runs, %d FAIL\n", runs, fails);
    return fails != 0;
}
