# Node energy per query: no first stage vs first stages (datasheet estimates, SPI 2-KB NAND, BLE)

Detector bytes: held-out shared-knob point (rho <= 2). Compute measured only for PACT (E10); baseline
firmware and the codec are not counted (X4 pending), so their totals are lower bounds.

## 64-page query, mean of 7 signals (total uJ; radio / read / compute)

| method | bytes % of raw | recall | radio | read | compute | total | vs raw |
|---|---|---|---|---|---|---|---|
| raw | 100.0 | 1.000 | 30199.0 | 722.6 | n/c | 30921.6 | 1.0x |
| lossless | 59.6 | 1.000 | 18003.9 | 722.6 | n/c | 18726.6 | 1.7x |
| running (D2) | 18.2 | 0.873 | 5481.8 | 722.6 | n/c | 6204.5 | 5.0x |
| CA-CFAR (D5) | 17.0 | 0.812 | 5141.7 | 722.6 | n/c | 5864.4 | 5.3x |
| PACT firmware | 17.6 | 0.874 | 5313.3 | 2167.9 | 3606.3 | 11087.5 | 2.8x |
| PACT HW | 17.6 | 0.874 | 5313.3 | 2167.9 | 30.4 | 7511.6 | 4.1x |

## 1-page query, mean of 7 signals (total uJ; radio / read / compute)

| method | bytes % of raw | recall | radio | read | compute | total | vs raw |
|---|---|---|---|---|---|---|---|
| raw | 100.0 | 1.000 | 471.9 | 11.3 | n/c | 483.2 | 1.0x |
| lossless | 59.6 | 1.000 | 281.3 | 11.3 | n/c | 292.6 | 1.7x |
| running (D2) | 18.2 | 0.873 | 85.7 | 22.6 | n/c | 108.2 | 4.5x |
| CA-CFAR (D5) | 17.0 | 0.812 | 80.3 | 11.3 | n/c | 91.6 | 5.3x |
| PACT firmware | 17.6 | 0.874 | 83.0 | 33.9 | 56.3 | 173.2 | 2.8x |
| PACT HW | 17.6 | 0.874 | 83.0 | 33.9 | 0.5 | 117.4 | 4.1x |

## 64-page query, PACT HW energy reduction vs raw / lossless, per signal

| signal | vs raw | vs lossless | PACT bytes % | lossless % |
|---|---|---|---|---|
| ECG | 1.9x | 1.0x | 46.3 | 51.4 |
| NSTDB-ECG | 2.0x | 1.0x | 44.3 | 48.2 |
| Noise+inj | 7.8x | 4.6x | 5.9 | 58.7 |
| EEG+inj | 4.6x | 3.1x | 14.9 | 67.2 |
| Seismic+inj | 9.3x | 4.9x | 3.7 | 51.2 |
| Audio+inj | 8.9x | 5.7x | 4.2 | 63.3 |
| Vib+inj | 9.2x | 7.1x | 3.9 | 77.3 |
