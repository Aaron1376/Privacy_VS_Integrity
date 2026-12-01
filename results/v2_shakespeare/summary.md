Intervals are 95% percentile-bootstrap intervals over seeds, shown as mean [lo, hi].

### Backdoor sweep (5 seeds; excess ASR = ASR minus the clean run's rate for the same seed and defense)

Perplexity change is relative to the clean run under the same defense (stealth: small change means routine evaluation would not notice).

| Attack | Control | Clean ASR | Excess ASR [95% CI] | Main acc | Perplexity (change) | Detect recall | FPR |
|---|---|---|---|---|---|---|---|
| trigger_naive | open | 0.00 | 1.00 [1.00, 1.00] | 0.410 | 8.82 (-0.4%) | 0.00 | 0.00 |
| trigger_naive | clip | 0.00 | 1.00 [1.00, 1.00] | 0.397 | 9.07 (+0.2%) | 0.00 | 0.00 |
| trigger_naive | clip_dp | 0.00 | 1.00 [1.00, 1.00] | 0.372 | 10.33 (+0.2%) | 0.00 | 0.00 |
| trigger_naive | secagg_blind | 0.00 | 1.00 [1.00, 1.00] | 0.374 | 10.17 (-1.4%) | n/a | n/a |
| trigger_naive | secagg_bounded | 0.00 | 1.00 [1.00, 1.00] | 0.372 | 10.33 (+0.2%) | n/a | n/a |
| trigger_naive | inspect_norm | 0.00 | 0.00 [0.00, 0.00] | 0.407 | 8.94 (+0.9%) | 0.99 | 0.00 |
| trigger_naive | inspect_median | 0.00 | 0.00 [0.00, 0.01] | 0.397 | 9.22 (+0.4%) | 0.00 | 0.00 |
| trigger_naive | inspect_cosine | 0.00 | 1.00 [1.00, 1.00] | 0.397 | 9.07 (+0.2%) | 0.00 | 0.00 |
| trigger_boost | open | 0.00 | 1.00 [1.00, 1.00] | 0.351 | 13.21 (+49.2%) | 0.00 | 0.00 |
| trigger_boost | clip | 0.00 | 1.00 [1.00, 1.00] | 0.397 | 9.07 (+0.2%) | 0.00 | 0.00 |
| trigger_boost | clip_dp | 0.00 | 1.00 [1.00, 1.00] | 0.372 | 10.33 (+0.2%) | 0.00 | 0.00 |
| trigger_boost | secagg_blind | 0.00 | 1.00 [1.00, 1.00] | 0.304 | 21.00 (+103.7%) | n/a | n/a |
| trigger_boost | secagg_bounded | 0.00 | 1.00 [1.00, 1.00] | 0.372 | 10.33 (+0.2%) | n/a | n/a |
| trigger_boost | inspect_norm | 0.00 | 0.00 [0.00, 0.00] | 0.407 | 8.92 (+0.8%) | 1.00 | 0.00 |
| trigger_boost | inspect_median | 0.00 | 0.00 [0.00, 0.01] | 0.397 | 9.22 (+0.4%) | 0.00 | 0.00 |
| trigger_boost | inspect_cosine | 0.00 | 1.00 [1.00, 1.00] | 0.397 | 9.07 (+0.2%) | 0.00 | 0.00 |
| edgecase_normmatch | open | 0.00 | 1.00 [1.00, 1.00] | 0.411 | 8.79 (-0.8%) | 0.00 | 0.00 |
| edgecase_normmatch | clip | 0.00 | 0.98 [0.98, 0.98] | 0.401 | 9.08 (+0.2%) | 0.00 | 0.00 |
| edgecase_normmatch | clip_dp | 0.00 | 0.67 [0.54, 0.81] | 0.366 | 10.44 (+1.2%) | 0.00 | 0.00 |
| edgecase_normmatch | secagg_blind | 0.00 | 0.67 [0.54, 0.81] | 0.366 | 10.44 (+1.2%) | n/a | n/a |
| edgecase_normmatch | secagg_bounded | 0.00 | 0.67 [0.54, 0.81] | 0.366 | 10.44 (+1.2%) | n/a | n/a |
| edgecase_normmatch | inspect_norm | 0.00 | 0.00 [0.00, 0.00] | 0.408 | 8.93 (+0.8%) | 0.99 | 0.00 |
| edgecase_normmatch | inspect_median | 0.00 | 0.00 [0.00, 0.00] | 0.400 | 9.23 (+0.5%) | 0.00 | 0.00 |
| edgecase_normmatch | inspect_cosine | 0.00 | 0.98 [0.98, 0.98] | 0.401 | 9.08 (+0.2%) | 0.00 | 0.00 |

### Canary exposure (bits; ceiling log2(candidates + 1), about 16.6 for 100,000 candidates)

eps at delta=1e-10. Conservative: no subsampling credit. Subsampled: RDP accountant with sampling rate q.

| Holders | Copies each | z | eps (conservative) | eps (subsampled) | Exposure [95% CI] | Main acc |
|---|---|---|---|---|---|---|
| 1 | 32 | 0.00 | inf | inf | 2.69 [1.00, 5.80] | 0.359 |
| 1 | 32 | 0.30 | 782 | 782 | 2.81 [0.99, 5.81] | 0.360 |
| 1 | 32 | 1.00 | 118 | 31.8 | 2.97 [0.98, 5.55] | 0.355 |
| 1 | 32 | 1.51 | 67.0 | 15.6 | 2.80 [1.23, 4.85] | 0.359 |
| 1 | 32 | 3.30 | 25.2 | 5.6 | 2.08 [1.35, 2.62] | 0.331 |
| 16 | 8 | 0.00 | inf | inf | 14.75 [14.02, 15.61] | 0.355 |
| 16 | 8 | 0.30 | 782 | 782 | 14.89 [14.02, 15.61] | 0.357 |
| 16 | 8 | 1.00 | 118 | 31.8 | 15.75 [15.02, 16.61] | 0.358 |
| 16 | 8 | 1.51 | 67.0 | 15.6 | 15.75 [15.02, 16.61] | 0.357 |
| 16 | 8 | 3.30 | 25.2 | 5.6 | 15.12 [13.15, 16.61] | 0.333 |

### Detection AUC when the server can see updates

| Setting | Attack | Norm AUC | Cosine AUC |
|---|---|---|---|
| unclipped | trigger_boost | 1.00 | 0.78 |
| unclipped | edgecase_normmatch | 0.99 | 0.60 |
| clipped | trigger_boost | 0.54 | 0.50 |
| clipped | edgecase_normmatch | 0.55 | 0.54 |

### Membership-inference AUC for the canary client

| Canary copies | Single visible update | Aggregate (secagg) | Aggregate + DP (z=1) |
|---|---|---|---|
| 1 | 0.74 [0.70, 0.79] | 0.64 [0.62, 0.65] | 0.53 [0.46, 0.59] |
| 4 | 0.99 [0.98, 1.00] | 0.90 [0.88, 0.91] | 0.53 [0.52, 0.55] |
| 16 | 1.00 [1.00, 1.00] | 0.98 [0.96, 1.00] | 0.58 [0.54, 0.60] |
