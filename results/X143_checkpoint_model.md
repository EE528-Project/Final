# X143: checkpoint grid at write time vs the fixed-start schedule (model, registered)

Lower bound of the write-time cost: one datapath pass per written page (9.0 uJ; 12 recursions cost more). Storage 48 B/page (1.2 % of 4 KiB).

| deployment | pages/day | checkpoint lower bound J/day | share of 74 J | schedule lookup (mJ) | break-even lookups/day |
|---|---|---|---|---|---|
| C1 (3-comp. 100 Hz) | 12,656 | 0.114 | 0.15 % | 0.35-1.12 | 102-325 |
| C2 (32 kHz) | 1,350,000 | 12.150 | 16.42 % | 0.35-1.12 | 10,848-34,714 |

## Decisions (fixed before computing)

- K1 (C2 lower bound >= 10 % of the budget): 16.4 % -> **supported**
- K2 (C1 <= 1 %): 0.15 % -> **supported**
