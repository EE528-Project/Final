# X1b SVDB failure: diagnostic (post hoc, 2026-11-29; does not change the X1b verdict)

Operating point (ii) (design rho <= 2, shared knob), 78 SVDB records, recall per record vs beats per 2,048-sample page.

| beats / page (tertile mean) | PACT | running mean | centred MAD | OS-CFAR |
|---|---|---|---|---|
| low (16.7) | 0.940 | 0.940 | 0.994 | 0.986 |
| mid (20.8) | 0.597 | 0.598 | 0.906 | 0.852 |
| high (26.7) | 0.384 | 0.377 | 0.818 | 0.663 |

Spearman (recall, beats / page): PACT -0.69, running mean -0.71, centred MAD -0.51, OS-CFAR -0.77.

Reading: PACT and the running mean scale the threshold by a mean absolute residual, which dense events inflate
(SVDB is 128 Hz, so a page holds 13-38 beats); the order-statistic scale of centred MAD is less affected. At the
recall-first operating point (i) all detectors reach 0.95-0.98 on SVDB (PACT 0.947, MAD 0.975).
