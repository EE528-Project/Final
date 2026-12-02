# X101b: hybrid oracle starts on the NBM trials of X100 (six random file folds) (2026-12-02, registered; sample already seen for other detectors)

Metric (a) at 10 x true-event bytes; six groups. Call page = a page holding an annotated onset.

| detector | recall per unit | mean | diff to reference D2p (95 % t) |
|---|---|---|---|
| D2p | 0.603, 0.433, 0.593, 0.627, 0.632, 0.608 | 0.583 | - |
| OWN | 0.519, 0.372, 0.520, 0.555, 0.540, 0.555 | 0.510 | -0.073 (-0.088 to -0.057) |
| PREV | 0.563, 0.423, 0.582, 0.615, 0.618, 0.649 | 0.575 | -0.007 (-0.035 to +0.020) |
| HC | 0.544, 0.394, 0.549, 0.595, 0.593, 0.603 | 0.546 | -0.036 (-0.055 to -0.018) |
| HF | 0.534, 0.400, 0.557, 0.574, 0.566, 0.600 | 0.539 | -0.044 (-0.068 to -0.020) |

- OWN - PREV: -0.065 (-0.084 to -0.046)
- loss_C = HC - PREV: -0.029 (-0.040 to -0.018), groups lower 6/6
- loss_F = HF - PREV: -0.036 (-0.049 to -0.023), groups lower 6/6
- (loss_C + loss_F) / (OWN - PREV): 1.00

**Verdict (rule X101):** inconclusive

Share of alarms on call-free pages at the knob with pooled bytes nearest 10 x (median over structures):

- D2p: 0.941
- OWN: 0.949
- PREV: 0.942
- HC: 0.949
- HF: 0.938
