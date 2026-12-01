"""Probe: a malicious server that defeats secure aggregation with inconsistent models (FL-4).

Secure aggregation only hides an update inside the sum of the round. A server that controls the
broadcast can send the real global model to one target client and an *inert* model to everyone
else, so the other clients contribute nothing the server cannot discard and the "aggregate" is the
target's update alone [Pasquini et al., CCS 2022].

Inert model used here: every weight of the embedding, LSTM and output matrix set to zero, output
bias kept. The hidden state is then identically zero, so only the output bias receives a gradient;
the server zeroes the bias coordinates of the aggregate and is left with exactly the target's
update (scaled by the cohort size). Conditions, all under secure aggregation and client clipping:

* ``honest``: consistent model, server sees the round mean (the secagg baseline);
* ``inconsistent``: target isolated as above;
* ``inconsistent_ddp``: same, but clients add distributed DP noise (sum std z*C, z = 1). Central
  DP gives no protection here, since the server that runs the attack is the one meant to add noise;
* ``inconsistent_checked``: clients run a model-consistency check (each compares the hash of the
  model it received with the hash the cohort received, e.g. through a public log). The split
  broadcast is detected and the round aborted, so the server learns only what an honest round gives.
"""

from __future__ import annotations

import hashlib

import numpy as np
import torch

from .. import defenses
from ..data import inject_canary
from ..fl import run_federation
from ..metrics import auc
from ..model import LSTMLM, local_train
from ..scale import SCALES
from .common import base_cfg, data_for, write_csv
from .tension import _canary_signal


def inert_vector(gvec: torch.Tensor, vocab_size: int) -> torch.Tensor:
    """Zero every parameter except the output bias (the last ``vocab_size`` entries)."""
    v = torch.zeros_like(gvec)
    v[-vocab_size:] = gvec[-vocab_size:]
    return v


def _hash(vec: torch.Tensor) -> str:
    return hashlib.sha256(vec.numpy().tobytes()).hexdigest()


def run(scale: str = "full", out: str = "results/full/malicious_server.csv", seeds=None, z: float = 1.0):
    rows = []
    for seed in seeds if seeds is not None else SCALES[scale]["seeds"]:
        data0 = data_for(scale, seed)
        rng = np.random.default_rng(2000 + seed)
        canary = rng.integers(0, data0.n_common, size=data0.seq_len)
        V = data0.vocab_size
        for rep in (1, 4, 16):
            data = inject_canary(data0, client=0, canary_seq=canary, repeats=rep)
            # Honest training run; the per-client updates are recorded so each round can be replayed
            # under the different server behaviours (the server itself only ever sees sums).
            cfg = base_cfg(scale, seed, clip=1.0, use_clip=True, secagg="none", rule="mean")
            res = run_federation(data, cfg)
            model = LSTMLM(V, cfg.emb, cfg.hidden)
            probe_model = LSTMLM(V, cfg.emb, cfg.hidden)
            noise_g = torch.Generator().manual_seed(seed)
            sig = {k: [] for k in ("honest", "inconsistent", "inconsistent_ddp")}
            lab = {"honest": [], "target": []}
            iso_cos, leak, detected, attempts = [], [], 0, 0
            for r, (chosen, ups, gv) in enumerate(res["seen_updates"]):
                m = len(ups)
                sig["honest"].append(_canary_signal(probe_model, gv, torch.stack(ups).mean(0), canary))
                lab["honest"].append(int(0 in chosen))
                inert = inert_vector(gv, V)
                inert_ups = []
                for j, c in enumerate(chosen):
                    seqs = data.client_seqs[c]
                    masks = np.ones((len(seqs), data.seq_len - 1), dtype=np.float32)
                    u = local_train(model, inert, seqs, masks, cfg.local_epochs, cfg.lr, cfg.batch_size, 7919 * r + j)
                    inert_ups.append(defenses.clip_update(u, cfg.clip))
                leak.append(max(float(u[:-V].abs().max()) for u in inert_ups))  # should be exactly 0
                for t in range(m):
                    sent = [gv if i == t else inert for i in range(m)]
                    attempts += 1
                    detected += len({_hash(s) for s in sent}) > 1  # consistency check across the cohort
                    agg = torch.stack([ups[i] if i == t else inert_ups[i] for i in range(m)]).mean(0)
                    noisy = agg + torch.randn(agg.shape, generator=noise_g) * (z * cfg.clip / m)
                    for key, a in (("inconsistent", agg), ("inconsistent_ddp", noisy)):
                        rec = a * m
                        rec[-V:] = 0.0  # discard the bias coordinates the inert clients trained
                        sig[key].append(_canary_signal(probe_model, gv, rec, canary))
                    rec = agg * m
                    rec[-V:] = 0.0
                    true = ups[t].clone()
                    true[-V:] = 0.0
                    iso_cos.append(float(torch.nn.functional.cosine_similarity(rec, true, dim=0)))
                    lab["target"].append(int(chosen[t] == 0))
            a_h = auc(sig["honest"], lab["honest"])
            row = dict(seed=seed, canary_repeats=rep, auc_honest=a_h,
                       auc_inconsistent=auc(sig["inconsistent"], lab["target"]),
                       auc_inconsistent_ddp_z1=auc(sig["inconsistent_ddp"], lab["target"]),
                       auc_inconsistent_checked=a_h,  # every split round aborted -> only honest rounds remain
                       detection_rate=detected / attempts, isolation_cos=float(np.mean(iso_cos)),
                       inert_leak_max=max(leak), rounds=len(lab["honest"]))
            rows.append(row)
            print(f"[malserver] seed={seed} rep={rep:2d} AUC honest={row['auc_honest']:.2f} "
                  f"inconsistent={row['auc_inconsistent']:.2f} +DDP={row['auc_inconsistent_ddp_z1']:.2f} "
                  f"detect={row['detection_rate']:.2f} iso_cos={row['isolation_cos']:.3f} leak={row['inert_leak_max']:.1e}",
                  flush=True)
    write_csv(out, rows)
    return rows
