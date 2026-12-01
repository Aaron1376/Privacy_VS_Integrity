"""Probe 2: memorization (canary exposure) versus DP noise (privacy).

A rare, high-entropy sequence is planted on one client (a stand-in for a password or an address
typed repeatedly). After training, exposure measures how far the model prefers the canary over
random sequences. DP noise should lower exposure; the probe measures by how much.

Two kinds of canary are planted. A *private* canary is held by one user (1, 8 or 32 copies): the
case user-level DP is designed for. A *shared* canary is held by several users (4 or 16, 8 copies
each), like a phrase or number that many people type. User-level DP only bounds one user's
influence, so a shared canary is where the formal guarantee says least.

The probe runs on the larger DP federation in ``scale.DP_SCALES`` and adds two noise levels chosen
so that the subsampled user-level epsilon equals the published Gboard range (about 15.6 and 5.6 at
delta = 1e-10), which makes the measured exposure directly comparable to the published guarantees.
"""

from __future__ import annotations

import numpy as np

from ..data import inject_canary, make_synthetic
from ..fl import FLConfig, run_federation
from ..metrics import canary_exposure
from ..privacy import noise_for_epsilon
from ..scale import DP_SCALES, GBOARD_EPS
from .common import write_csv

NOISE = [0.0, 0.3, 1.0]
# (holders, copies per holder)
CANARIES = [(1, 1), (1, 8), (1, 32), (4, 8), (16, 8)]
N_CANDIDATES = 100_000  # exposure ceiling log2(N + 1), about 16.6 bits


def noise_levels(scale: str, base=NOISE) -> list:
    """Fixed noise multipliers plus the ones that hit the published Gboard epsilons at this scale."""
    s = DP_SCALES[scale]
    q = s["clients_per_round"] / s["n_clients"]
    return list(base) + [noise_for_epsilon(e, q, s["rounds"]) for e in GBOARD_EPS]


def run(scale: str = "quick", out: str = "results/preliminary/canary_exposure.csv", canaries=CANARIES, noise=None,
        n_candidates: int = N_CANDIDATES):
    s = DP_SCALES[scale]
    noise = noise if noise is not None else noise_levels(scale)
    rows = []
    for seed in s["seeds"]:
        data0 = make_synthetic(seed=seed, n_clients=s["n_clients"], seqs_per_client=s["seqs_per_client"])
        rng = np.random.default_rng(1000 + seed)
        canary = rng.integers(0, data0.n_common, size=data0.seq_len)
        for holders, rep in canaries:
            data = data0
            for c in range(holders):
                data = inject_canary(data, client=c, canary_seq=canary, repeats=rep)
            for z in noise:
                cfg = FLConfig(rounds=s["rounds"], clients_per_round=s["clients_per_round"], eval_every=s["eval_every"],
                               seed=seed, clip=1.0, noise_multiplier=z, use_clip=True, secagg="blind")
                res = run_federation(data, cfg, canary={"client": 0})
                ex = canary_exposure(res["model"], res["vec"], canary, n_candidates=n_candidates, n_common=data.n_common, seed=seed)
                rows.append(
                    dict(seed=seed, holders=holders, repeats=rep, noise_multiplier=round(z, 4), exposure=ex, acc=res["final"]["acc"],
                         nll=res["final"]["nll"], epsilon=res["epsilon_delta1e-10"],
                         epsilon_subsampled=res["epsilon_subsampled_delta1e-10"], sampling_rate=res["sampling_rate"])
                )
                print(f"[canary] seed={seed} holders={holders:2d} rep={rep:3d} z={z:.2f} exposure={ex:.2f} acc={res['final']['acc']:.3f} "
                      f"eps_sub={res['epsilon_subsampled_delta1e-10']:.1f}", flush=True)
    write_csv(out, rows)
    return rows
