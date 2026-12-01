# Control stack and assurance

Each control has a detection signal (what proves it is working), a technical control, and a governance control. Assurance ratings (strong / moderate / weak) are updated in `REPORT.md` against the probe results.

| Risk | Detection signal | Technical control | Governance control | Assurance (prior, from literature) |
|---|---|---|---|---|
| FL-1 Model replacement | Update-norm distribution, clean vs tail accuracy by round | Per-update norm clipping; bounded secure aggregation | Publish the clip configuration | Strong: cheap and verifiable [15] |
| FL-2 Sybil / edge-case | Tail-slice accuracy tracked per release; target-token frequency drift | Robust aggregation, participation-rate limits, tail-slice evaluation | Red-team mandate for edge-case triggers before release | Weak: published attacks evade current defenses [14], [17] |
| FL-3 Memorization | Canary exposure in the release gate | User-level DP with disclosed accounting | Independent review of the accounting; memorization incident disclosure | Moderate: depends on the deployed budget [10], [24] |
| FL-4 Server inference | Protocol audit, client-side model-consistency checks | Secure aggregation; consistency verification | External cryptographic review | Strong, with a documented malicious-server gap [26] |
| FL-5 Sybil resistance gap | Attestation pass-rate and enrolment velocity metrics | Hardware attestation, per-identity rate limits | Publish eligibility criteria at a level that permits external evaluation | Unverifiable from public sources |
| FL-6 Secagg/inspection blind spot | Pre-release backdoor scan and trigger search (outside the aggregation path) | Bounded secure aggregation; release-gate testing on held-out tail slices | Disclose the trade-off instead of calling it defense-in-depth | Moderate: moves detection to the release gate |
| FL-7 DP misreading | Reported eps and delta next to rho; stated scope (user-level, per-release) | Convert and report (eps, delta) with the accounting assumptions | Disclosure template for DP claims | Moderate: communication control only |

## Two honest limits
1. Update-level anomaly detection and secure aggregation pull in opposite directions. An operator running both is making a trade-off that should be disclosed, not presented as defense-in-depth.
2. DP only protects as much as the budget actually used. A numerically large rho gives much less protection than the existence of a formal guarantee suggests to a non-specialist.
