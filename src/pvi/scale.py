"""Run scales so the same code serves unit tests, a quick demo, and the full reduced-scale study."""

import os

# Which data the probes use: "synthetic" (default) or "shakespeare" (LEAF partition, see
# scripts/get_shakespeare.py). Set with the PVI_DATA environment variable or --data on the run scripts.
DATASET = os.environ.get("PVI_DATA", "synthetic")

SCALES = {
    "smoke": dict(n_clients=12, seqs_per_client=48, rounds=6, clients_per_round=5, seeds=[0], eval_every=3),
    "quick": dict(n_clients=24, seqs_per_client=96, rounds=40, clients_per_round=8, seeds=[0, 1], eval_every=10),
    "full": dict(n_clients=30, seqs_per_client=160, rounds=100, clients_per_round=10, seeds=[0, 1, 2, 3, 4], eval_every=10),
}

# Larger federations for the privacy (canary) probe. DP noise on the averaged update has standard
# deviation z * C / clients_per_round, so realistic noise levels need realistic cohort sizes; with
# 10 clients per round the model stops learning long before epsilon reaches the published range.
DP_SCALES = {
    "smoke": dict(n_clients=24, seqs_per_client=24, rounds=6, clients_per_round=8, seeds=[0], eval_every=3),
    "quick": dict(n_clients=200, seqs_per_client=32, rounds=40, clients_per_round=50, seeds=[0, 1], eval_every=20),
    "full": dict(n_clients=400, seqs_per_client=48, rounds=100, clients_per_round=100, seeds=[0, 1, 2, 3, 4], eval_every=50),
}

# Published Gboard guarantees (Xu et al., ACL 2023): rho in [0.3, 2] -> eps about 5.56 and 15.57 at delta = 1e-10.
GBOARD_EPS = (15.57, 5.56)
