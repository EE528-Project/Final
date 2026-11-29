# X16 summary: signal-specific detectors on their home signals (rules 61f65fc; data = X2 main)

Held-out recall at a byte budget rho <= 2, knob tuned per signal (LOGO), same 16-tap front-end (`results/X2_report_domain.md`).

| home signal | domain detector | domain | PACT | best generic |
|---|---|---|---|---|
| EEG + injected pulses | line-length (W, Tb grid) | 0.649 | 0.731 | 0.933 (centred MAD) |
| Audio + injected pulses | short-time energy, min-tracking noise floor | 0.049 | 0.946 | 0.978 (running mean) |
| Vibration + injected pulses | sliding kurtosis | 0.660 | 0.985 | 0.983 (running mean) |

Pre-registered reporting rule: a domain detector more than 0.05 above PACT is reported as such. Not triggered.

Reading (after the run):
- The events in these three signals are injected 16-tap pulses, not the native events these detectors target (seizures, sound events, bearing impacts). The comparison says only that they do not beat PACT on these pulses.
- The short-time energy detector failed (recall 0.05): the fast-down noise floor follows the noise minima, so the energy ratio is high almost everywhere and the byte budget forces a knob that misses the pulses. Reported as defined; a VAD with a biased or slower floor would be a different detector. STA/LTA, an energy-ratio detector, reaches 0.943 on audio.
- Shared knob (7 signals): line-length 0.717, kurtosis 0.636, short-time energy 0.088, versus PACT 0.874.
