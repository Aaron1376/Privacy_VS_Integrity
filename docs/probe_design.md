# Probe design

All probes are offline, synthetic, and CPU-only. They test a **surrogate** federation, never a deployed system. Each success metric was fixed before any run.

## Probe 1: backdoor effectiveness versus control strength (`src/pvi/probes/backdoor.py`)
- **Attacks:** `trigger_naive` (no scaling), `trigger_boost` (update x8, model replacement [13]), `edgecase_normmatch` (rare-token context, update held at exactly the clip norm [14]). 10% of the population is malicious.
- **Controls:** open, clip, clip+DP, secagg blind, secagg bounded, and three inspecting rules (norm filter, coordinate median, cosine filter).
- **Metrics:** main next-token accuracy; backdoor success rate (ASR) = share of triggered contexts where the model emits the target token, scored only on contexts whose true next token is not the target. The target is the least frequent common token, so a clean model rarely emits it by chance, and every defense has its own clean (no-attacker) run so excess ASR is computed like-for-like; the other attack's ASR is reported as a floor; detection recall and false-positive rate where the server can see updates.
- **Hypotheses (can fail):** H1 naive boosting is blunted by clipping [15]. H2 the norm-matched edge-case attack survives clipping and DP [14]. H3 inspecting rules lower ASR but are unavailable under secagg.

## Probe 2: canary exposure versus DP noise (`canary.py`)
- A random canary sequence is planted either on one client (1, 8, 32 copies: a private secret, the case user-level DP targets) or on 4 or 16 clients with 8 copies each (a shared secret, which user-level DP bounds only through group privacy). Exposure is the secret-sharer log-rank [24] against 100,000 random candidates (ceiling about 16.6 bits; 1,000 candidates saturated at 9.97).
- Runs on a larger federation (`scale.DP_SCALES`, full: 400 clients, 100 per round, 100 rounds) because DP noise on the average shrinks with cohort size; with 10 clients per round the model stopped learning at z = 1.
- Sweep noise multiplier z in {0, 0.3, 1} plus the two values whose subsampled user-level eps equals the published Gboard range (about 15.6 and 5.6 at delta = 1e-10). Report both the conservative eps (no subsampling credit) and the subsampled eps (RDP accountant, `privacy.subsampled_epsilon`).
- **H4** exposure falls as z rises and rises with repetition count. The measured values are compared to the formal user-level bound; a formal bound is an upper bound on leakage and does not predict a specific canary.

## Probe 3: secagg versus inspection, both directions (`tension.py`)
- **Integrity:** AUC of norm and cosine signals at flagging malicious updates when updates are visible.
- **Privacy:** membership-inference AUC for "this update came from the canary client" using a single visible update versus the average of the round's updates (what secagg leaves).
- **H5** visibility raises detection AUC and also raises membership AUC. Secagg removes both.

## Follow-up probes (`scripts/run_extra.py`)
- **Update scaling** (`backdoor.run_scaling`): trigger attack, boost 1-32, under open, clip and norm filtering; ASR and perplexity change against a clean run.
- **Attacker schedules** (`probes/realism.py`): continuous, stop after round 50 (durability), every 10th round (low participation), and a single boosted attacker in one late round (model replacement [13]); ASR recorded at every evaluation round.
- **Distributed trigger** (`backdoor.run_dba`): DBA [17], where each colluding client plants one of the two trigger tokens, against a coalition sharing the full trigger; 2 and 4 attackers of 30.
- **Release-gate scan** (`release_gate.py`, `probes/gate.py`): compares the released model with a reference model trained on clean held-out text; flags an input token that drives predictions to one output. Works without seeing any update, so it is compatible with secure aggregation. Threshold 0.95 was set on a two-seed pilot; AUC is the threshold-free measure.
- **Malicious server** (`probes/malicious_server.py`, FL-4): each honest round is replayed with a server that sends the real model to one target and an inert model (all weights zero except the output bias) to the rest of the cohort [26]. Under secure aggregation the server zeroes the bias coordinates of the sum and recovers the target's update exactly. Membership AUC is measured for the honest aggregate, the isolated update, the isolated update with distributed DP (clients add noise, total std z*C, z = 1), and with a model-consistency check in which clients compare the hash of the model they received and abort a split round. Central DP is not a control here: the server running the attack is the party meant to add the noise.
- **Flower cross-check** (`probes/flower_check.py`): the open, clip and clip+DP conditions of the backdoor sweep (no attack, trigger, norm-matched edge case) rerun through Flower's server loop, `FedAvg` and `DifferentialPrivacyServerSideFixedClipping` [29], with the same data, model, client code and seeds.
- **Real text**: the backdoor sweep, tension probe and a reduced canary probe on the LEAF Shakespeare partition [30] (`--data shakespeare`).

## Limits that matter
- Synthetic Markov-chain text and a small LSTM. Integrity probes use 30 clients (10 per round) for 100 rounds; the canary probe uses 400 clients (100 per round) for 100 rounds (`full` scale). Effect sizes will not transfer to a production model; the *direction* of each comparison is the claim.
- Real Gboard clips and noise differently, uses DP-FTRL [9], and has defenses not published. Nothing here says a deployed system is vulnerable.
- Gradient inversion is not simulated. The inconsistent-model attack [26] is simulated as a split broadcast inside the simulator, not as a network protocol, and the consistency check assumes clients have some way to compare model hashes (for example a public log).
- Real text is LEAF Shakespeare only. The proposal also named a Reddit comment corpus; its download hosts (Google Drive, pushshift, Hugging Face) were not reachable from the environments used, so it was dropped.
- Seeds: 5 for `full` (2 for `quick`). Intervals are 95% percentile-bootstrap intervals over seeds (`metrics.bootstrap_ci`, 10,000 resamples, fixed resampling seed). With 5 seeds they are still coarse, so the direction of each comparison is the claim.
- Stealth is reported as perplexity relative to the clean run under the same defense.
