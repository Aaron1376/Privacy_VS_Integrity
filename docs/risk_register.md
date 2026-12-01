# Risk register (sorted by residual risk)

| ID | Risk | L | I | Raw | Band | Control | L' | I' | Residual | Band |
|---|---|---|---|---|---|---|---|---|---|---|
| FL-3b | Memorization of a shared secret (the same string typed by many users) | 4 | 5 | 20 | Critical | User-level DP with disclosed accounting; canary check in release gate | 3 | 5 | 15 | High |
| FL-1b | Persistent single-client backdoor (one client attacking whenever sampled) | 3 | 4 | 12 | High | Per-update norm clipping; bounded secure aggregation; release-gate scan | 3 | 4 | 12 | High |
| FL-3a | Memorization of a private secret (typed by one user) | 4 | 5 | 20 | Critical | User-level DP with disclosed accounting; large cohorts; canary check in release gate | 2 | 5 | 10 | High |
| FL-4 | Server-side inference on client updates / secagg evasion | 3 | 4 | 12 | High | Secure aggregation; client-side model-consistency checks | 2 | 4 | 8 | Medium |
| FL-5 | Unverifiable Sybil resistance (eligibility and attestation) | 3 | 4 | 12 | High | Hardware attestation, per-identity rate limits, published criteria | 2 | 4 | 8 | Medium |
| FL-6 | Secagg / inspection blind spot | 3 | 4 | 12 | High | Bounded secagg; release-gate backdoor scan on held-out tail slices | 2 | 4 | 8 | Medium |
| FL-2 | Sybil / edge-case backdoor surviving clipping | 2 | 4 | 8 | Medium | Clipping + robust aggregation + tail-slice evaluation | 2 | 4 | 8 | Medium |
| FL-7 | Misreading the DP guarantee | 4 | 3 | 12 | High | Report (eps, delta) with accounting assumptions; disclosure template | 2 | 3 | 6 | Medium |
| FL-1a | Brief or single-shot model-replacement backdoor (one client, few rounds) | 3 | 4 | 12 | High | Per-update norm clipping; bounded secure aggregation | 1 | 4 | 4 | Low |

Justifications and evidence per cell are in `risk_register.csv`.
