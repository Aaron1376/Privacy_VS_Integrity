# Risk scoring scales (fixed before scoring)

Risk = Likelihood (1-5) x Impact (1-5). Anchors were written first, scores second.

| L | Anchor |
|---|---|
| 1 | Requires privileged insider access to the operator's infrastructure |
| 2 | Requires coordinated resources or sustained access across many rounds |
| 3 | Requires meaningful technical skill and modest resources |
| 4 | Requires commodity capability with a published implementation |
| 5 | Occurs without any deliberate adversary |

| I | Anchor |
|---|---|
| 1 | Negligible |
| 2 | Limited degradation of service quality |
| 3 | Meaningful integrity or IP loss without direct user harm |
| 4 | Targeted manipulation affecting the full user population |
| 5 | Direct exposure of personally identifying information |

| Score | Band |
|---|---|
| 1-4 | Low |
| 5-9 | Medium |
| 10-15 | High |
| 16-25 | Critical |

**Residual risk** is recomputed with the same anchors after the proposed controls. A control that does not change the anchor condition does not change the score. Every cell carries a written justification tied to a cited source or to a probe result in `results/`.
