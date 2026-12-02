# Attack-path narratives (Actor -> Entry point -> Technique -> Asset -> Impact)

ATLAS IDs below were checked against the official ATLAS data (v5.6.0). NIST references are to the AI 100-2e2025 taxonomy [27] at category level.

## FL-1 Single-client backdoor
Split into two paths after the attacker-schedule probe showed that clipping decides one and not the other.

### FL-1a Brief or single-shot model replacement
**Malicious client -> local training in one or a few sampled rounds -> backdoor training with update scaling so its update dominates the average -> global model integrity -> hidden targeted behavior shipped fleet-wide.**
The classic model-replacement attack [13], [16]: the attacker boosts its update by about the cohort size so one round implants the backdoor.
ATLAS: AML.T0020 Poison Training Data; AML.T0018.000 Poison AI Model; AML.T0043.004 Insert Backdoor Trigger. NIST: poisoning (backdoor).
Probe: `realism.py` schedules `single_shot`, `every10`; `backdoor.run_scaling`.

### FL-1b Persistent single-client backdoor
**Malicious client -> local training whenever sampled, update kept within the clip norm -> repeated backdoor training on a trigger absent from honest data -> global model integrity -> durable targeted behavior shipped fleet-wide.**
No boosting is needed: the trigger never occurs in honest data, so nothing opposes the attacker's contribution, and the backdoor persists after the attacker stops.
ATLAS: AML.T0020; AML.T0018.000; AML.T0043.004. NIST: poisoning (backdoor).
Probe: `backdoor.py` conditions `trigger_naive`, `trigger_boost`; `backdoor.run_dose`; `realism.py` schedules `continuous`, `stop50`.

## FL-2 Sybil coalition and edge-case backdoor evading clipping
**Sybil coalition -> distributed local training with updates held at the clip norm, targeting the tail of the input distribution -> global model integrity -> persistent targeted behavior that survives the standard defense [14], [17], [18].**
ATLAS: AML.T0020; AML.T0018.000; AML.T0043.004.
Probe: `backdoor.py` condition `edgecase_normmatch`.

## FL-3 Unintended memorization and post-release extraction
**Any user (no adversary at training time) -> rare sequence typed repeatedly -> memorization by the global model -> training-data privacy -> sequence recovered by any holder of the shipped model [24].**
ATLAS: AML.T0024.000 Infer Training Data Membership (closest technique; extraction from a public model is its consequence). NIST: privacy (memorization / extraction).
Split by who holds the secret, because user-level DP treats the two cases differently:
- **FL-3a Private secret:** the sequence is typed by one user (a password, a personal address). User-level DP and large cohorts bound that user's influence.
- **FL-3b Shared secret:** the same sequence is typed by many users (a shared code, a widely circulated number). User-level DP bounds each user, not the group, so the guarantee says little.

Probe: `canary.py` (holders 1 versus 4 and 16).

## FL-4 Server-side inference and secure-aggregation evasion
**Honest-but-curious or malicious server -> observes updates, or serves inconsistent models to isolate one client -> gradient-based membership or property inference [22], [23], [25], [26] -> training-data privacy -> user-level disclosure.**
ATLAS: AML.T0024.000 Infer Training Data Membership. NIST: privacy (membership inference).
Probes: `tension.py` (honest-but-curious: membership AUC, single update vs aggregate) and `malicious_server.py` (malicious server: the inconsistent-model attack [26] against secure aggregation, with distributed DP and a client-side model-consistency check as controls).

## FL-5 Unverifiable Sybil resistance (governance gap)
**Sybil coalition -> device enrollment -> eligibility checks whose strength is not publicly specified [5] -> cohort composition -> attacker share of every round larger than assumed.**
Evidence is an absence: the public record does not let an outsider evaluate attestation strength. Scored as a finding, not as a demonstrated attack.
ATLAS: AML.T0059 Erode Dataset Integrity (closest fit for corrupting the training population).

## FL-6 Secagg/inspection blind spot (the central tension)
**Malicious client -> update submission -> secure aggregation hides it from the server -> no update-level anomaly detection possible -> backdoor reaches the release gate unseen.**
This is the structural trade-off the project measures: probe 3 quantifies the detection power that visibility would give, and probe 1 compares it with bounded secagg.
ATLAS: AML.T0020; AML.T0018.000.

## FL-7 Misreading the DP guarantee
**Operator or reader -> published rho-zCDP value -> treated as "private" without converting to (eps, delta) -> overconfidence in protection [10].**
rho 0.3 -> eps about 5.56 and rho 2 -> eps about 15.57 at delta = 1e-10 (verified in `tests/test_privacy.py`). These are formal user-level bounds, not statements about any particular canary.
No ATLAS technique (this is a governance and communication risk).
