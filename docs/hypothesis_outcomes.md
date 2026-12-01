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
| P6 | The risk ranking changes once controls are applied (residual vs raw). | See the ranking table below: after splitting FL-1 and FL-3, the brief backdoor (FL-1a) falls from tied second to last, the persistent backdoor (FL-1b) becomes the sole second, and shared-secret memorization (FL-3b) is the sole top risk. | **Supported.** |

## Central claim: secure aggregation and update inspection are in tension [probe_design H3, H5]

| Evidence | Result |
|---|---|
| Detection with visible, unclipped updates | Norm AUC 1.00 for both attacks; cosine AUC 0.76 (trigger) and 0.57 (edge-case). |
| Detection with visible, clipped updates | Norm AUC 0.50-0.53, cosine 0.51-0.52: chance. |
| Inspection as a defense | Norm filtering stopped the boosted trigger attack (0.00) but nothing else; median and cosine rules left the trigger attack at 1.00. |
| Membership inference from one visible update | AUC 0.79 [0.63, 0.90] (1 copy) to 1.00 (16 copies). |
| ... from the secagg aggregate | 0.66 [0.60, 0.72] to 1.00. |
| ... from the aggregate plus DP (z = 1) | 0.53 to 0.59. |
| ... when a malicious server sends inconsistent models (secagg on) | The target's update is recovered exactly (cosine 1.000). AUC 0.81 [0.66, 0.91] at 1 copy (secagg aggregate: 0.66), 1.00 at 4 and 16 copies. |
| ... same, with distributed DP (z = 1) | 0.54-0.55, close to chance at every copy count. |
| ... same, with a client-side model-consistency check | Every split broadcast detected (100% of attempts); the server is left with honest-round AUC. |

**Outcome: supported, with a refinement.** Visibility does create privacy risk, and secagg removes the server's ability to inspect. But once clipping is in place, the inspection signal that secagg removes is close to worthless against a clip-aware attacker. The trade-off is therefore real mainly for *unclipped* or boosted attacks; against clipped attackers, inspection was never going to help, and detection has to move to the release gate.

**Secure aggregation alone does not stop a malicious server.** With inconsistent models the server gets one client's exact update through secagg, which is the single-visible-update case again. Two controls close it in the simulation: distributed DP (noise added by clients, which the server cannot skip) and a consistency check on the broadcast model. Central DP does not, because the attacking server is the one meant to add the noise.

## Raw versus residual ranking (research question 3)

FL-1 and FL-3 were each split in two after the Priority 2 results (see the register): FL-1a/1b separate brief from persistent attackers, FL-3a/3b separate private from shared secrets.

| Rank | By raw score | By residual score |
|---|---|---|
| 1 | FL-3a, FL-3b (20) | FL-3b (15) |
| 2 | FL-1a, FL-1b, FL-4, FL-5, FL-6, FL-7 (12) | FL-1b (12) |
| 3 | FL-2 (8) | FL-3a (10) |
| 4 | | FL-2, FL-4, FL-5, FL-6 (8) |
| 5 | | FL-7 (6) |
| 6 | | FL-1a (4) |

Ranking by raw score treats the two halves of each split as identical and ties six risks at 12. Ranking by residual score separates them: clipping removes the brief backdoor (FL-1a, last) but not the persistent one (FL-1b, second), and large cohorts plus DP protect private secrets (FL-3a) far better than shared ones (FL-3b, first). FL-7 also falls, because a cheap disclosure control removes most of it. Raw scores alone would have spread effort evenly across problems that a cheap control already solves.

## Follow-up results (Priority 2)

Synthetic numbers are from `results/v2` (5 seeds); real-text numbers from `results/v2_shakespeare`.

| Question | Result | Effect on the findings above |
|---|---|---|
| Does the stealth/strength trade-off of update scaling hold? | Without clipping, perplexity rises from +0.9% (boost 1) to +150% (boost 8) while ASR stays 1.00. Under clipping every boost gives ASR 1.00 at no perplexity cost. Norm filtering stops every boost of 2 or more but not boost 1. | Supports P1: boosting buys nothing an unboosted attacker lacks and costs stealth. |
| Does P2 (clipping fails) survive production-realistic attackers? | Clipping stops a single boosted attacker (1.00 open, 0.00 clip) and attackers who act every 10th round (0.08). The trigger backdoor stays at 1.00 for 50 rounds after a persistent coalition stops; the edge-case backdoor decays to about 0.3. | Refines P2: clipping works against brief or rare attacks and fails against persistent ones, and a trigger backdoor that gets in does not wash out. |
| Is a distributed (DBA) Sybil attack harder to stop? | Same ASR as a coalition sharing the full trigger (1.00 under clip, norm and cosine inspection) and no easier to detect (norm AUC 1.00 unclipped, about 0.5 clipped, for both). | FL-2 is confirmed as stated; splitting the trigger is not needed in this surrogate. |
| Can the operator catch a backdoor without seeing updates? | Release-gate scan: AUC 1.00 under clipping (15/15 attacked runs flagged, 1/5 clean runs flagged); AUC 0.89 under bounded secagg with DP (6/15 flagged at the pilot threshold). Target identified in 26 of 30 attacked runs overall. | Supports moving detection to the release gate (FL-6), with less power when DP noise is added. |
| Do the results depend on the in-repo simulator? | Flower's server loop, `FedAvg` and DP wrapper give the same outcomes: trigger and edge-case ASR 0.98-1.00 open and clipped on both engines; edge case under clip+DP 0.77 [0.70, 0.85] (simulator) vs 0.67 [0.51, 0.79] (Flower); accuracy within 0.02 in every condition. | The headline backdoor results are not an artefact of the simulator. |
| Do the trends hold on real text (LEAF Shakespeare)? | Clipping, DP and secagg results match. The tension probe matches. The canary split (private vs shared secret) matches. Coordinate median and norm filtering stop every attack on Shakespeare but not on synthetic text. | The main claims transfer; how well inspection rules work depends on the data (see the note below). |

**Note on inspection rules.** On both datasets a malicious update is about twice the median honest norm (synthetic 3.0 vs 1.6, Shakespeare 2.2 vs 1.1 in a 40-round check), and the norm filter's cut-off is exactly twice the median. Whether it catches unboosted attackers is therefore close to a coin flip on the threshold, and should not be read as a robust difference between the datasets.

## Surrogate limits that bound these conclusions
- Synthetic Markov-chain text and a ~30k-parameter LSTM; effect sizes will not transfer, the direction of each comparison is the claim.
- The backdoor sweep gives the attacker 10% of a 30-client population; the dose-response table shows how results change with 1-3 attackers.
- Subsampled accounting assumes Poisson sampling; the simulator samples fixed-size cohorts, so the eps values are an approximation.
- Secure aggregation is modeled by visibility, not cryptography; the malicious-server inconsistency attack is simulated as a split broadcast, not a network protocol.
- Real text is LEAF Shakespeare only; the Reddit corpus named in the proposal could not be downloaded from the environments used.
