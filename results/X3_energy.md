# X3 read-path energy (datasheet estimates; read + output + buffer only, radio and compute excluded)

e_sram = 1.25 pJ/B. Break-even output energy where 3-pass re-read equals 1-pass + buffer: 2 e_o = 3 e_sram -> e_o* = 1.88 pJ/B (all chips are 300-1300x above it).

## SPI-2KB (MX35LF/W25N class, ECC on)

| query pages | PACT W=2048 aligned 3-pass | aligned + buffer | misaligned 3-pass | misaligned + buffer | running w=0 | w=1 | w=2 |
|---|---|---|---|---|---|---|---|
| 1 | 33.9 | 11.3 | 67.7 | 22.6 | 11.3 | 22.6 | 33.9 |
| 4 | 135.5 | 45.2 | 169.4 | 56.5 | 45.2 | 56.5 | 67.7 |
| 16 | 542.0 | 180.9 | 575.9 | 192.2 | 180.7 | 192.0 | 203.2 |
| 64 | 2167.9 | 723.6 | 2201.8 | 734.9 | 722.6 | 733.9 | 745.2 |

Window size (Q = 64 pages, aligned): E in uJ (3-pass / buffer), SRAM bytes for buffer

| W | 3-pass | buffer | SRAM B |
|---|---|---|---|
| 512 | 1221 | 724 | 1024 |
| 1024 | 1221 | 724 | 2048 |
| 2048 | 2168 | 724 | 4096 |
| 4096 | 2168 | 724 | 8192 |
| 8192 | 2168 | 724 | 16384 |

## SPI-4KB (hypothetical, 2KB-chip values)

| query pages | PACT W=2048 aligned 3-pass | aligned + buffer | misaligned 3-pass | misaligned + buffer | running w=0 | w=1 | w=2 |
|---|---|---|---|---|---|---|---|
| 1 | 15.4 | 7.6 | 64.0 | 18.9 | 7.6 | 15.2 | 22.8 |
| 4 | 61.5 | 30.4 | 154.6 | 41.7 | 30.4 | 38.0 | 45.5 |
| 16 | 246.0 | 121.7 | 516.7 | 133.0 | 121.5 | 129.1 | 136.6 |
| 64 | 983.9 | 486.8 | 1965.0 | 498.1 | 485.8 | 493.4 | 501.0 |

Window size (Q = 64 pages, aligned): E in uJ (3-pass / buffer), SRAM bytes for buffer

| W | 3-pass | buffer | SRAM B |
|---|---|---|---|
| 512 | 984 | 487 | 1024 |
| 1024 | 984 | 487 | 2048 |
| 2048 | 984 | 487 | 4096 |
| 4096 | 1458 | 487 | 8192 |
| 8192 | 1458 | 487 | 16384 |

## ONFI-2KB x2 plane (MT29F4G08ABADA)

| query pages | PACT W=2048 aligned 3-pass | aligned + buffer | misaligned 3-pass | misaligned + buffer | running w=0 | w=1 | w=2 |
|---|---|---|---|---|---|---|---|
| 1 | 24.4 | 10.9 | 85.9 | 25.9 | 10.9 | 21.8 | 32.6 |
| 4 | 97.6 | 43.6 | 208.5 | 58.6 | 43.5 | 54.4 | 65.3 |
| 16 | 390.3 | 174.3 | 699.0 | 189.3 | 174.1 | 184.9 | 195.8 |
| 64 | 1561.3 | 697.2 | 2661.0 | 712.2 | 696.2 | 707.1 | 718.0 |

Window size (Q = 64 pages, aligned): E in uJ (3-pass / buffer), SRAM bytes for buffer

| W | 3-pass | buffer | SRAM B |
|---|---|---|---|
| 512 | 1561 | 697 | 1024 |
| 1024 | 1561 | 697 | 2048 |
| 2048 | 1561 | 697 | 4096 |
| 4096 | 2089 | 697 | 8192 |
| 8192 | 2089 | 697 | 16384 |

## ONFI-8KB (v2 model values, unverified)

| query pages | PACT W=2048 aligned 3-pass | aligned + buffer | misaligned 3-pass | misaligned + buffer | running w=0 | w=1 | w=2 |
|---|---|---|---|---|---|---|---|
| 1 | 10.7 | 6.3 | 37.9 | 12.7 | 6.3 | 8.5 | 14.8 |
| 4 | 34.7 | 17.1 | 98.8 | 27.5 | 17.0 | 23.4 | 25.6 |
| 16 | 139.0 | 68.4 | 301.4 | 78.9 | 68.2 | 74.5 | 76.7 |
| 64 | 555.9 | 273.7 | 1111.9 | 284.2 | 272.8 | 279.1 | 281.3 |

Window size (Q = 64 pages, aligned): E in uJ (3-pass / buffer), SRAM bytes for buffer

| W | 3-pass | buffer | SRAM B |
|---|---|---|---|
| 512 | 556 | 274 | 1024 |
| 1024 | 556 | 274 | 2048 |
| 2048 | 556 | 274 | 4096 |
| 4096 | 556 | 274 | 8192 |
| 8192 | 818 | 274 | 16384 |

