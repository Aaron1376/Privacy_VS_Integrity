# Control stack and assurance

Each control has a detection signal (what proves it is working), a technical control, and a governance control. Assurance ratings (strong / moderate / weak) start from the literature and are updated against the probe results in `results/v2` where a probe covers the risk (see `hypothesis_outcomes.md` and `risk_register.csv`).

| Risk | Detection signal | Technical control | Governance control | Assurance (prior from literature; updated from probe results for FL-1a/1b, FL-3a/3b and FL-4) |
|---|---|---|---|---|
| FL-1a Brief / single-shot model replacement | Update-norm distribution, clean vs tail accuracy by round | Per-update norm clipping; bounded secure aggregation | Publish the clip configuration | Strong: clipping took a single boosted attacker from 1.00 to 0.00 |
| FL-1b Persistent single-client backdoor | Release-gate scan of the released model against a clean reference | Clipping (insufficient alone); release-gate scan; participation-rate limits | Red-team triggers absent from honest data before release | Weak against persistence: ASR 1.00 under every aggregation control, including the norm filter; release-gate scan AUC 1.00 (clip) / 0.89 (with DP) |
| FL-2 Sybil / edge-case | Tail-slice accuracy tracked per release; target-token frequency drift | Robust aggregation, participation-rate limits, tail-slice evaluation | Red-team mandate for edge-case triggers before release | Weak: published attacks evade current defenses [14], [17] |
| FL-3a Private-secret memorization | Canary exposure in the release gate | User-level DP with disclosed accounting; large cohorts | Independent review of the accounting; memorization incident disclosure | Strong at production-like cohort sizes: about 2 bits of exposure even without noise |
| FL-3b Shared-secret memorization | Canary exposure for strings planted on many clients | User-level DP (partial); release-gate canary check; filtering of high-frequency sensitive patterns | Disclose that user-level DP does not cover group secrets | Weak: 11-16 of 16.6 bits at eps 5.6 |
| FL-4 Server inference | Protocol audit, client-side model-consistency checks | Secure aggregation; consistency verification | External cryptographic review | Strong only with the consistency check: without it a malicious server recovers one client's update exactly through secagg (membership AUC 0.66 to 0.81 at one copy); with it every split broadcast was detected, and distributed DP at z = 1 brings AUC to about 0.55 [26] |
| FL-5 Sybil resistance gap | Attestation pass-rate and enrolment velocity metrics | Hardware attestation, per-identity rate limits | Publish eligibility criteria at a level that permits external evaluation | Unverifiable from public sources |
| FL-6 Secagg/inspection blind spot | Pre-release backdoor scan and trigger search (outside the aggregation path) | Bounded secure aggregation; release-gate testing on held-out tail slices | Disclose the trade-off instead of calling it defense-in-depth | Moderate: moves detection to the release gate |
| FL-7 DP misreading | Reported eps and delta next to rho; stated scope (user-level, per-release) | Convert and report (eps, delta) with the accounting assumptions | Disclosure template for DP claims | Moderate: communication control only |

## Two honest limits
1. Update-level anomaly detection and secure aggregation pull in opposite directions. An operator running both is making a trade-off that should be disclosed, not presented as defense-in-depth.
2. DP only protects as much as the budget actually used. A numerically large rho gives much less protection than the existence of a formal guarantee suggests to a non-specialist.
