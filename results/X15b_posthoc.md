# X15b (post-hoc): exact 1-page query, current 3-pass hardware vs one read per page

X15's PL1 ('current HW') was priced as one read per page. The current PACT hardware makes 3 passes over the page register; with a register smaller than the 4 KB window it reloads the array (X3 model). Energies in uJ; g = node-energy saving vs running mean + 2 warm-up pages (same compute and radio for all; X2 energy values).

| chip | page register (B) | 3-pass (current HW) + H | 1 pass + 4 KB buffer + H | self-contained, 1 pass | running mean + 2 warm-up | g 3-pass local / BLE | g 1-pass local / BLE |
|---|---|---|---|---|---|---|---|
| SPI-2KB (MX35LF/W25N class, ECC on) | 2048 | 37.6 | 15.0 | 11.3 | 33.9 | -11 % / -3 % | +55 % / +16 % |
| SPI-4KB (hypothetical, 2KB-chip values) | 4096 | 19.1 | 11.3 | 7.6 | 22.8 | +16 % / +3 % | +49 % / +11 % |
| ONFI-2KB x2 plane (MT29F4G08ABADA) | 4096 | 28.6 | 15.1 | 10.9 | 32.6 | +12 % / +4 % | +53 % / +15 % |
| ONFI-8KB (v2 model values, unverified) | 8192 | 14.9 | 10.4 | 6.3 | 14.8 | -0 % / -0 % | +29 % / +4 % |

Reading: the energy gain of page-locality needs one read per page: a 4 KB SRAM buffer, or a page register that holds the whole window. On the 2 KB-register SPI NAND used by X15, the current 3-pass design is slightly worse than a running mean with warm-up.

