# X13 seismic archive re-search with a template bank (rules 5261b7b; land stations as proxy)

## CLC (main): truth P picks 1474, templates 8

| method | knob | detections / h | recall all | M<1.5 | 1.5-2.5 | M>=2.5 | before probe | bytes | Iridium airtime |
|---|---|---|---|---|---|---|---|---|---|
| S | 1.1 | 262.3 | 0.650 | 0.600 (n=938) | 0.716 | 0.852 | 0.626 | 100,720 | 403 s |
| S= | 1.1 | 262.3 | 0.650 | 0.600 (n=938) | 0.716 | 0.852 | 0.626 | 100,720 | 403 s |
| F | 1.0 | 316.6 | 0.658 | 0.670 (n=938) | 0.655 | 0.543 | 0.626 | 121,842 | 487 s |
| R | 1.0 | 374.7 | 0.706 | 0.724 (n=938) | 0.699 | 0.543 | 0.824 | 144,154 | 577 s |
| W | nan | 30.7 | 1.000 | 1.000 (n=938) | 1.000 | 1.000 | 1.000 | 21,225,600 | 84,902 s |
| U | nan | 30.7 | 1.000 | 1.000 (n=938) | 1.000 | 1.000 | 1.000 | 10,364,928 | 41,460 s |

Verdict: M<1.5 R - S= = +0.124 (>= 0.30: fail); before probe R - F = +0.198 (>= 0.30: fail); bytes R <= W/10 and <= U/100: fail

## JRC2 (aux 30-80): truth P picks 2564, templates 8

| method | knob | detections / h | recall all | M<1.5 | 1.5-2.5 | M>=2.5 | before probe | bytes | Iridium airtime |
|---|---|---|---|---|---|---|---|---|---|
| S | 1.1 | 440.8 | 0.648 | 0.595 (n=1520) | 0.733 | 0.678 | 0.653 | 169,272 | 677 s |
| S= | 1.1 | 440.8 | 0.648 | 0.595 (n=1520) | 0.733 | 0.678 | 0.653 | 169,272 | 677 s |
| F | 1.0 | 610.1 | 0.562 | 0.584 (n=1520) | 0.567 | 0.316 | 0.653 | 234,530 | 938 s |
| R | 1.0 | 670.7 | 0.590 | 0.617 (n=1520) | 0.589 | 0.329 | 0.834 | 257,810 | 1,031 s |
| W | nan | 53.4 | 1.000 | 1.000 (n=1520) | 1.000 | 1.000 | 1.000 | 36,921,600 | 147,686 s |
| U | nan | 53.4 | 1.000 | 1.000 (n=1520) | 1.000 | 1.000 | 1.000 | 10,364,928 | 41,460 s |

Verdict: M<1.5 R - S= = +0.022 (>= 0.30: fail); before probe R - F = +0.181 (>= 0.30: fail); bytes R <= W/10 and <= U/100: fail

## TEH (aux 80-150): truth P picks 779, templates 8

| method | knob | detections / h | recall all | M<1.5 | 1.5-2.5 | M>=2.5 | before probe | bytes | Iridium airtime |
|---|---|---|---|---|---|---|---|---|---|
| S | 1.25 | 628.6 | 0.674 | 0.485 (n=204) | 0.701 | 0.869 | 0.592 | 241,384 | 966 s |
| S= | 1.1 | 679.2 | 0.688 | 0.510 (n=204) | 0.719 | 0.854 | 0.576 | 260,824 | 1,043 s |
| F | 1.0 | 1170.6 | 0.820 | 0.868 (n=204) | 0.845 | 0.672 | 0.592 | 449,778 | 1,799 s |
| R | 1.0 | 1275.3 | 0.874 | 0.941 (n=204) | 0.904 | 0.679 | 0.928 | 489,986 | 1,960 s |
| W | nan | 16.2 | 1.000 | 1.000 (n=204) | 1.000 | 1.000 | 1.000 | 11,217,600 | 44,870 s |
| U | nan | 16.2 | 1.000 | 1.000 (n=204) | 1.000 | 1.000 | 1.000 | 10,364,928 | 41,460 s |

Verdict: M<1.5 R - S= = +0.431 (>= 0.30: pass); before probe R - F = +0.336 (>= 0.30: pass); bytes R <= W/10 and <= U/100: fail


## Reading (after the run)

- Main station CLC: all three criteria fail (M<1.5 +0.12, before probe +0.20, bytes 144 kB > U/100 = 104 kB). JRC2 (30 km): fail. TEH (92 km, low SNR): small-event and before-probe criteria pass (+0.43, +0.34), bytes fail.
- Every knob landed at the bottom of its grid (STA/LTA 1.1, PACT k 1.0): the rule "probe recall >= 0.95, else max recall" cannot be met in a dense aftershock sequence with a +-1 s pick tolerance, so both detectors run at their most permissive point (260-1,275 detections/h against 16-53 true events/h). Bytes then explode and the comparison is made at a degenerate operating point.
- The template bank helps most where the signal is weak (TEH), consistent with template matching finding small events; near the source (CLC, JRC2) STA/LTA already sees most events.
- CLC has data for about 25 of the 48 h (SCEDC archive gap); picks without data were excluded (none were affected: CLC picks also stop then).
