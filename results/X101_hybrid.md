# X101: hybrid oracle starts on the X98 sample (2026-12-02, registered; sample already seen for other detectors)

Metric (a) at 10 x true-event bytes; six units. Call page = a page holding an annotated onset.

| detector | recall per unit | mean | diff to reference D2p (95 % t) |
|---|---|---|---|
| D2p | 0.244, 0.273, 0.507, 0.344, 0.393, 0.587 | 0.391 | - |
| OWN | 0.096, 0.147, 0.322, 0.140, 0.190, 0.306 | 0.200 | -0.191 (-0.248 to -0.135) |
| PREV | 0.191, 0.281, 0.526, 0.335, 0.325, 0.599 | 0.376 | -0.015 (-0.053 to +0.023) |
| HC | 0.120, 0.153, 0.293, 0.132, 0.206, 0.364 | 0.211 | -0.180 (-0.229 to -0.131) |
| HF | 0.195, 0.274, 0.531, 0.348, 0.309, 0.543 | 0.367 | -0.025 (-0.067 to +0.018) |

- OWN - PREV: -0.176 (-0.250 to -0.102)
- loss_C = HC - PREV: -0.165 (-0.236 to -0.094), units lower 6/6
- loss_F = HF - PREV: -0.010 (-0.036 to +0.017), units lower 3/6
- (loss_C + loss_F) / (OWN - PREV): 0.99

**Verdict (rule X101):** inconclusive

Share of alarms on call-free pages at the knob with pooled bytes nearest 10 x (median over structures):

- D2p: 0.963
- OWN: 0.987
- PREV: 0.971
- HC: 0.988
- HF: 0.970
