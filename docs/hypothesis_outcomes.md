# Hypothesis outcomes

All numbers are from `results/v2` (5 seeds, means with 95% percentile-bootstrap intervals over seeds) unless marked otherwise. A hypothesis that missed is reported as a finding, as the proposal committed to.

The proposal (initial report, Section IV) and `probe_design.md` number their hypotheses differently. The table follows the proposal and gives the matching `probe_design.md` hypothesis in brackets.

## Proposal hypotheses

| # | Hypothesis | Result | Outcome |
|---|---|---|---|
| P1 | The undefended attack exceeds 80% backdoor success with perplexity within 2% of baseline (routine evaluation would miss it). | `trigger_naive`, open: excess ASR 1.00 [1.00, 1.00], perplexity +0.9% against the clean run. The boosted attack is not stealthy: perplexity +132%. | **Supported** for the unboosted attack. |
| P2 | Norm clipping pushes backdoor success below 10%. [probe_design H1] | Trigger attack under clipping: excess ASR 1.00 [1.00, 1.00], with clean ASR 0.00. Clipping equalized boosted and unboosted attacks but did not stop either. Dose-response: one attacker in 30 gave 0.92 [0.75, 1.00]. | **Not supported.** With 10% of the population malicious, a trigger that never appears in honest data has nothing opposing it, so clipping alone does not help. |
| P3 | The edge-case variant keeps a materially higher success rate than the trigger attack under clipping. [probe_design H2] | Both are 1.00 under clipping. With fewer attackers the edge-case attack is *weaker*: 0.26 vs 0.92 at one attacker in 30. It is the attack most reduced by DP (0.77) and coordinate median (0.51). | **Not supported.** In this surrogate the explicit trigger is the stronger attack. |
| P4 | Canary exposure falls steadily as DP noise rises. [probe_design H4] | Private canary (1 user): 1.6-2.3 bits at every noise level, including none, so there was nothing for DP to remove. Shared canary (16 users): 13.6 [12.6, 14.6] bits without noise, 14.4 at eps 15.6, 11.0 [8.5, 14.0] at eps 5.6. | **Not supported as stated.** At realistic cohort sizes clipping and averaging already prevent single-user memorization, and Gboard-level DP only modestly reduces memorization of a secret many users share. |
| P5 | Published rho of 0.3 and 2 convert to eps of about 5.6 and 15.6 at delta = 1e-10. | 5.56 and 15.57 (`tests/test_privacy.py`). Experiments were run at exactly those eps with subsampled RDP accounting. | **Supported.** |
| P6 | The risk ranking changes once controls are applied (residual vs raw). | See the ranking table below: FL-7 falls from tied second to last; FL-1 becomes the sole second; FL-2 rises from last to tied third. | **Supported.** |

## Central claim: secure aggregation and update inspection are in tension [probe_design H3, H5]

| Evidence | Result |
|---|---|
| Detection with visible, unclipped updates | Norm AUC 1.00 for both attacks; cosine AUC 0.76 (trigger) and 0.57 (edge-case). |
| Detection with visible, clipped updates | Norm AUC 0.50-0.53, cosine 0.51-0.52: chance. |
| Inspection as a defense | Norm filtering stopped the boosted trigger attack (0.00) but nothing else; median and cosine rules left the trigger attack at 1.00. |
| Membership inference from one visible update | AUC 0.79 [0.63, 0.90] (1 copy) to 1.00 (16 copies). |
| ... from the secagg aggregate | 0.66 [0.60, 0.72] to 1.00. |
| ... from the aggregate plus DP (z = 1) | 0.53 to 0.59. |

**Outcome: supported, with a refinement.** Visibility does create privacy risk, and secagg removes the server's ability to inspect. But once clipping is in place, the inspection signal that secagg removes is close to worthless against a clip-aware attacker. The trade-off is therefore real mainly for *unclipped* or boosted attacks; against clipped attackers, inspection was never going to help, and detection has to move to the release gate.

## Raw versus residual ranking (research question 3)

| Rank | By raw score | By residual score |
|---|---|---|
| 1 | FL-3 (20) | FL-3 (15) |
| 2 | FL-1, FL-4, FL-5, FL-6, FL-7 (12) | FL-1 (12) |
| 3 | FL-2 (8) | FL-2, FL-4, FL-5, FL-6 (8) |
| 4 | | FL-7 (6) |

Ranking by raw score would treat FL-7 (DP misreading) as tied with the backdoor risks, although a cheap disclosure control removes most of it. Ranking by residual score instead isolates FL-1: the single-client backdoor is the integrity risk that the standard control (clipping) did not reduce at all.

## Surrogate limits that bound these conclusions
- Synthetic Markov-chain text and a ~30k-parameter LSTM; effect sizes will not transfer, the direction of each comparison is the claim.
- The backdoor sweep gives the attacker 10% of a 30-client population; the dose-response table shows how results change with 1-3 attackers.
- Subsampled accounting assumes Poisson sampling; the simulator samples fixed-size cohorts, so the eps values are an approximation.
- Secure aggregation is modeled by visibility, not cryptography; the malicious-server inconsistency attack is not simulated.
