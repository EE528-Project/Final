# X111b: continuous warm-up at L* and network triggers against catalog events (2026-12-03, confirmatory)

Ridgecrest, 6 stations x 48 h, T_s = 8,192, L* = 12. Truth: catalog events picked at >= 3 of the 6 stations, time of the earliest pick, scored pages >= 44: 2009 events. Trigger: 3 of 6 within 10 s; detected if a trigger lies in [truth - 2 s, truth + 10 s]. S = fixed-start schedule (W = L* on every page); D = deep (W = L* + 32); C = continuous warm-up with random query plans (20 seeds).

| structure | k | triggers S / D | recall S | recall D | S - D | trigger count S vs D | C recall min-max | C changed fraction vs D (mean) |
|---|---|---|---|---|---|---|---|---|
| RM(Tb=32,Ts=8192) | 4.0 | 2265 / 2215 | 0.4754 | 0.4719 | +0.0035 | 2.26 % | 0.4689-0.4749 | 0.70 % |
| RM(Tb=128,Ts=8192) | 4.0 | 2205 / 2158 | 0.4684 | 0.4604 | +0.0080 | 2.18 % | 0.4594-0.4649 | 0.68 % |
| RM(Tb=512,Ts=8192) | 4.0 | 2196 / 2149 | 0.4684 | 0.4619 | +0.0065 | 2.19 % | 0.4604-0.4669 | 0.62 % |
| SL(Tb=32,Ta=8,Ts=8192) | 3.0 | 1801 / 1757 | 0.3967 | 0.3907 | +0.0060 | 2.50 % | 0.3883-0.3932 | 0.68 % |
| SL(Tb=32,Ta=32,Ts=8192) | 3.0 | 939 / 919 | 0.2678 | 0.2583 | +0.0095 | 2.18 % | 0.2583-0.2628 | 1.66 % |
| SL(Tb=128,Ta=8,Ts=8192) | 3.0 | 1752 / 1711 | 0.3907 | 0.3843 | +0.0065 | 2.40 % | 0.3818-0.3868 | 0.62 % |
| SL(Tb=128,Ta=32,Ts=8192) | 3.0 | 903 / 892 | 0.2583 | 0.2554 | +0.0030 | 1.23 % | 0.2539-0.2573 | 1.40 % |

## Decisions (fixed before computing)

- E2* (CW at L*: changed fraction > 0.1 % and < 5.21 % (L = 2 value)): mean 0.91 % -> **supported**
- E3 (|recall S - D| <= 0.01 on average and trigger counts within 2 %): mean |S - D| = 0.0061, max count difference 2.50 % -> **not supported**
