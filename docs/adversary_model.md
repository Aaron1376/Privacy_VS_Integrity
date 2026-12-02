# Scope, constraints and adversary model

## System under audit
The **training and update loop** of a cross-device federated learning (FL) pipeline for mobile-keyboard next-word prediction, with Google's Gboard deployment as the documented reference case [2], [5], [10]. Inference on the phone is out of scope; the training path is where the system accepts input from untrusted devices.

## Assets
| Asset | Why it matters | Sensitivity |
|---|---|---|
| A1 Training-data privacy | Cached keystrokes can contain names, addresses, credentials | Highest |
| A2 Global-model integrity | The model shapes text suggestions for the whole fleet | High |
| A3 Model confidentiality | Model ships to every device, so it is effectively public | Low by construction |
| A4 Availability and device resources | Training uses battery, storage, network | Moderate |

## Adversaries
Likelihood anchors in `risk_scales.md` are tied to these tiers.

| Tier | Capability | Typical resources |
|---|---|---|
| **A. Malicious client** | Arbitrary updates from one or a few devices | Rooted phone or modified client; commodity skill |
| **B. Sybil coalition** | Coordinated fraction of the cohort; can split an objective across clients [17] | Emulator farm or compromised devices |
| **C1. Honest-but-curious server** | Follows protocol, inspects what it can see | Operator infrastructure access |
| **C2. Malicious server** | Sends inconsistent models to isolate a target despite secagg [26] (simulated in `probes/malicious_server.py`) | Operator-level control of the protocol |

## Constraints (hard rules for this audit)
1. No real device, no real user data, no contact with any live federation.
2. Only public documentation, peer-reviewed literature, and a self-built **surrogate** federation (synthetic data; LEAF optional).
3. Canaries are synthetic random strings. No personal information anywhere.
4. Findings are claims about an architecture class and the published literature, **not** about any company's binary. The report never states that an operator is vulnerable to a specific attack.

## Assumptions that the probes make explicit
- Honest clients follow the protocol; attackers are a fixed fraction of the *population* and are sampled into rounds at the same rate as everyone else.
- Secure aggregation is modeled by **visibility**, not by cryptography: the server sees only the sum (`blind`) or the sum with an enforced norm bound (`blind_bounded`). Cryptographic correctness is assumed, not tested.
- DP is user-level central DP: clip each update to `C`, add `N(0, (zC)^2)` to the sum. Accounting is reported two ways: the conservative composition rho = T / (2 z^2) with no subsampling credit, and an RDP accountant for the subsampled Gaussian mechanism [34] with the (eps, delta) conversion of [35] and sampling rate q = clients_per_round / population. The simulator samples a fixed-size cohort without replacement, so the Poisson-subsampling bound is an approximation. The guarantee is flagged invalid (`dp_valid`) when a malicious client under blind secagg ignores the clip norm, because the sensitivity assumption no longer holds.
