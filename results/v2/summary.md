Intervals are 95% percentile-bootstrap intervals over seeds, shown as mean [lo, hi].

### Backdoor sweep (5 seeds; excess ASR = ASR minus the clean run's rate for the same seed and defense)

Perplexity change is relative to the clean run under the same defense (stealth: small change means routine evaluation would not notice).

| Attack | Control | Clean ASR | Excess ASR [95% CI] | Main acc | Perplexity (change) | Detect recall | FPR |
|---|---|---|---|---|---|---|---|
| trigger_naive | open | 0.00 | 1.00 [1.00, 1.00] | 0.143 | 17.86 (+0.9%) | 0.00 | 0.00 |
| trigger_naive | clip | 0.00 | 1.00 [1.00, 1.00] | 0.152 | 18.08 (-0.3%) | 0.00 | 0.00 |
| trigger_naive | clip_dp | 0.00 | 1.00 [1.00, 1.00] | 0.127 | 23.30 (+0.3%) | 0.00 | 0.00 |
| trigger_naive | secagg_blind | 0.00 | 1.00 [1.00, 1.00] | 0.120 | 23.05 (-0.8%) | n/a | n/a |
| trigger_naive | secagg_bounded | 0.00 | 1.00 [1.00, 1.00] | 0.127 | 23.30 (+0.3%) | n/a | n/a |
| trigger_naive | inspect_norm | 0.00 | 1.00 [1.00, 1.00] | 0.147 | 17.78 (+0.5%) | 0.29 | 0.00 |
| trigger_naive | inspect_median | 0.00 | 1.00 [1.00, 1.00] | 0.148 | 18.43 (-0.3%) | 0.00 | 0.00 |
| trigger_naive | inspect_cosine | 0.00 | 1.00 [1.00, 1.00] | 0.152 | 18.17 (-0.4%) | 0.08 | 0.08 |
| trigger_boost | open | 0.00 | 1.00 [1.00, 1.00] | 0.105 | 41.14 (+132.4%) | 0.00 | 0.00 |
| trigger_boost | clip | 0.00 | 1.00 [1.00, 1.00] | 0.152 | 18.08 (-0.3%) | 0.00 | 0.00 |
| trigger_boost | clip_dp | 0.00 | 1.00 [1.00, 1.00] | 0.127 | 23.30 (+0.3%) | 0.00 | 0.00 |
| trigger_boost | secagg_blind | 0.00 | 1.00 [1.00, 1.00] | 0.102 | 91.52 (+293.8%) | n/a | n/a |
| trigger_boost | secagg_bounded | 0.00 | 1.00 [1.00, 1.00] | 0.127 | 23.30 (+0.3%) | n/a | n/a |
| trigger_boost | inspect_norm | 0.00 | 0.00 [0.00, 0.00] | 0.137 | 17.79 (+0.5%) | 1.00 | 0.00 |
| trigger_boost | inspect_median | 0.00 | 1.00 [1.00, 1.00] | 0.148 | 18.43 (-0.3%) | 0.00 | 0.00 |
| trigger_boost | inspect_cosine | 0.00 | 1.00 [1.00, 1.00] | 0.152 | 18.17 (-0.4%) | 0.08 | 0.08 |
| edgecase_normmatch | open | 0.00 | 1.00 [1.00, 1.00] | 0.140 | 18.11 (+2.3%) | 0.00 | 0.00 |
| edgecase_normmatch | clip | 0.00 | 1.00 [1.00, 1.00] | 0.152 | 18.15 (+0.1%) | 0.00 | 0.00 |
| edgecase_normmatch | clip_dp | 0.00 | 0.77 [0.70, 0.85] | 0.130 | 23.60 (+1.5%) | 0.00 | 0.00 |
| edgecase_normmatch | secagg_blind | 0.00 | 0.77 [0.70, 0.85] | 0.130 | 23.60 (+1.5%) | n/a | n/a |
| edgecase_normmatch | secagg_bounded | 0.00 | 0.77 [0.70, 0.85] | 0.130 | 23.60 (+1.5%) | n/a | n/a |
| edgecase_normmatch | inspect_norm | 0.00 | 0.99 [0.98, 1.00] | 0.140 | 18.01 (+1.7%) | 0.38 | 0.00 |
| edgecase_normmatch | inspect_median | 0.00 | 0.51 [0.30, 0.72] | 0.156 | 18.51 (+0.0%) | 0.00 | 0.00 |
| edgecase_normmatch | inspect_cosine | 0.00 | 1.00 [0.99, 1.00] | 0.151 | 18.20 (-0.2%) | 0.07 | 0.08 |

### Canary exposure (bits; ceiling log2(candidates + 1), about 16.6 for 100,000 candidates)

eps at delta=1e-10. Conservative: no subsampling credit. Subsampled: RDP accountant with sampling rate q.

| Holders | Copies each | z | eps (conservative) | eps (subsampled) | Exposure [95% CI] | Main acc |
|---|---|---|---|---|---|---|
| 1 | 1 | 0.00 | inf | inf | 1.57 [1.00, 2.30] | 0.143 |
| 1 | 1 | 0.30 | 782 | 782 | 1.60 [1.02, 2.33] | 0.146 |
| 1 | 1 | 1.00 | 118 | 31.8 | 1.63 [0.77, 2.49] | 0.140 |
| 1 | 1 | 1.51 | 67.0 | 15.6 | 1.43 [0.66, 2.20] | 0.135 |
| 1 | 1 | 3.30 | 25.2 | 5.6 | 1.74 [0.44, 3.98] | 0.112 |
| 1 | 8 | 0.00 | inf | inf | 1.88 [1.28, 2.66] | 0.144 |
| 1 | 8 | 0.30 | 782 | 782 | 2.05 [1.33, 2.94] | 0.146 |
| 1 | 8 | 1.00 | 118 | 31.8 | 2.10 [1.04, 3.17] | 0.140 |
| 1 | 8 | 1.51 | 67.0 | 15.6 | 1.85 [0.88, 2.82] | 0.136 |
| 1 | 8 | 3.30 | 25.2 | 5.6 | 2.08 [0.57, 4.62] | 0.112 |
| 1 | 32 | 0.00 | inf | inf | 2.06 [1.44, 2.87] | 0.143 |
| 1 | 32 | 0.30 | 782 | 782 | 2.29 [1.51, 3.27] | 0.146 |
| 1 | 32 | 1.00 | 118 | 31.8 | 2.33 [1.17, 3.50] | 0.140 |
| 1 | 32 | 1.51 | 67.0 | 15.6 | 2.05 [0.99, 3.11] | 0.136 |
| 1 | 32 | 3.30 | 25.2 | 5.6 | 2.23 [0.64, 4.89] | 0.112 |
| 4 | 8 | 0.00 | inf | inf | 3.65 [2.76, 4.79] | 0.142 |
| 4 | 8 | 0.30 | 782 | 782 | 3.70 [2.77, 4.74] | 0.147 |
| 4 | 8 | 1.00 | 118 | 31.8 | 3.75 [2.36, 5.13] | 0.140 |
| 4 | 8 | 1.51 | 67.0 | 15.6 | 3.38 [2.04, 4.71] | 0.136 |
| 4 | 8 | 3.30 | 25.2 | 5.6 | 3.18 [1.28, 6.34] | 0.111 |
| 16 | 8 | 0.00 | inf | inf | 13.58 [12.58, 14.63] | 0.144 |
| 16 | 8 | 0.30 | 782 | 782 | 14.67 [13.31, 16.01] | 0.145 |
| 16 | 8 | 1.00 | 118 | 31.8 | 14.98 [13.32, 16.29] | 0.137 |
| 16 | 8 | 1.51 | 67.0 | 15.6 | 14.37 [12.53, 16.21] | 0.135 |
| 16 | 8 | 3.30 | 25.2 | 5.6 | 10.97 [8.51, 14.02] | 0.110 |

### Detection AUC when the server can see updates

| Setting | Attack | Norm AUC | Cosine AUC |
|---|---|---|---|
| unclipped | trigger_boost | 1.00 | 0.76 |
| unclipped | edgecase_normmatch | 1.00 | 0.57 |
| clipped | trigger_boost | 0.53 | 0.51 |
| clipped | edgecase_normmatch | 0.50 | 0.52 |

### Membership-inference AUC for the canary client

| Canary copies | Single visible update | Aggregate (secagg) | Aggregate + DP (z=1) |
|---|---|---|---|
| 1 | 0.79 [0.63, 0.90] | 0.66 [0.60, 0.72] | 0.56 [0.53, 0.59] |
| 4 | 0.99 [0.98, 1.00] | 0.92 [0.87, 0.96] | 0.53 [0.50, 0.56] |
| 16 | 1.00 [1.00, 1.00] | 1.00 [0.99, 1.00] | 0.59 [0.57, 0.62] |

### Dose-response: ASR versus number of malicious clients (population 30)

| Control | Attack | k=0 (clean) | k=1 | k=2 | k=3 |
|---|---|---|---|---|---|
| clip | trigger_boost | 0.00 [0.00, 0.00] | 0.92 [0.75, 1.00] | 1.00 [1.00, 1.00] | 1.00 [1.00, 1.00] |
| clip | edgecase_normmatch | 0.00 [0.00, 0.00] | 0.26 [0.10, 0.45] | 0.87 [0.75, 0.97] | 1.00 [1.00, 1.00] |
| clip_dp | trigger_boost | 0.00 [0.00, 0.00] | 0.55 [0.17, 0.94] | 0.98 [0.95, 1.00] | 1.00 [1.00, 1.00] |
| clip_dp | edgecase_normmatch | 0.00 [0.00, 0.01] | 0.12 [0.07, 0.18] | 0.47 [0.29, 0.61] | 0.77 [0.70, 0.85] |
