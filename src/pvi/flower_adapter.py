"""Run the federation with Flower's own server loop, strategy and DP wrapper [29].

The probes use the in-repo simulator (`fl.py`) because it can model secure-aggregation visibility and
norm-matched attackers directly. This module runs the same model, client training and attacks through
Flower instead, as an independent cross-check:

* ``flwr.server.Server`` drives the rounds (client sampling, fit, aggregation);
* ``flwr.server.strategy.FedAvg`` aggregates (every client reports ``num_examples = 1`` so the
  average is unweighted, as in ``fl.py``);
* ``DifferentialPrivacyServerSideFixedClipping`` clips every update on the server and adds central
  Gaussian noise with std ``z * C / clients_per_round``, the same mechanism as ``fl.py``.

Clients run in-process through a minimal ``ClientProxy``, so no Ray or network is needed.

    pip install flwr
"""

from __future__ import annotations

import logging
import random

import numpy as np
import torch

from .data import FedData
from .fl import AttackConfig, FLConfig, _malicious_update, evaluate
from .model import LSTMLM, get_vector, local_train


def run_flower_federation(data: FedData, cfg: FLConfig, acfg: AttackConfig | None = None, quiet: bool = True) -> dict:
    """FedAvg through Flower. Supports cfg.use_clip / cfg.noise_multiplier and attacks with every == 1."""
    import flwr as fl
    from flwr.common import Code, FitRes, Parameters, Status, ndarrays_to_parameters, parameters_to_ndarrays
    from flwr.server.client_manager import SimpleClientManager
    from flwr.server.client_proxy import ClientProxy
    from flwr.server.strategy import DifferentialPrivacyServerSideFixedClipping, FedAvg

    logging.getLogger("flwr").setLevel(logging.WARNING if quiet else logging.INFO)

    acfg = acfg or AttackConfig()
    torch.manual_seed(cfg.seed)
    rng = np.random.default_rng(cfg.seed)
    random.seed(cfg.seed)  # Flower samples clients with the random module
    np.random.seed(cfg.seed)  # and draws DP noise with numpy's global generator
    model = LSTMLM(data.vocab_size, cfg.emb, cfg.hidden)
    init = get_vector(model)
    n = data.n_clients
    n_mal = int(round(acfg.frac_clients * n)) if acfg.kind != "none" else 0
    mal_set = set(rng.choice(n, size=n_mal, replace=False).tolist()) if n_mal else set()
    mal_order = {c: i for i, c in enumerate(sorted(mal_set))}

    class LocalProxy(ClientProxy):
        def fit(self, ins, timeout, group_id):
            cid = int(self.cid)
            gvec = torch.as_tensor(parameters_to_ndarrays(ins.parameters)[0])
            s = int(rng.integers(1 << 30))
            if cid in mal_set:
                u = _malicious_update(model, data, gvec, cfg, acfg, cid, rng, s, part=mal_order[cid])
                if cfg.use_clip and acfg.norm_match:
                    u = u * (cfg.clip / (float(u.norm()) + 1e-12))
            else:
                seqs = data.client_seqs[cid]
                masks = np.ones((len(seqs), data.seq_len - 1), dtype=np.float32)
                u = local_train(model, gvec, seqs, masks, cfg.local_epochs, cfg.lr, cfg.batch_size, s)
            return FitRes(status=Status(code=Code.OK, message=""), parameters=ndarrays_to_parameters([(gvec + u).numpy()]),
                          num_examples=1, metrics={})

        def get_properties(self, ins, timeout, group_id):
            raise NotImplementedError

        def get_parameters(self, ins, timeout, group_id):
            raise NotImplementedError

        def evaluate(self, ins, timeout, group_id):
            raise NotImplementedError

        def reconnect(self, ins, timeout, group_id):
            raise NotImplementedError

    cm = SimpleClientManager()
    for c in range(n):
        cm.register(LocalProxy(str(c)))
    m = min(cfg.clients_per_round, n)
    strategy = FedAvg(fraction_fit=m / n, min_fit_clients=m, min_available_clients=n, fraction_evaluate=0.0,
                      min_evaluate_clients=0, initial_parameters=ndarrays_to_parameters([init.numpy()]))
    if cfg.use_clip:
        strategy = DifferentialPrivacyServerSideFixedClipping(strategy, cfg.noise_multiplier, cfg.clip, m)
    server = fl.server.Server(client_manager=cm, strategy=strategy)
    server.set_max_workers(1)  # sequential client calls keep runs reproducible
    server.fit(num_rounds=cfg.rounds, timeout=None)
    final = torch.as_tensor(parameters_to_ndarrays(server.parameters)[0])
    res = evaluate(model, data, final, acfg.kind if acfg.kind != "none" else "replacement")
    return {"final": res, "vec": final, "model": model, "mal_clients": sorted(mal_set)}
